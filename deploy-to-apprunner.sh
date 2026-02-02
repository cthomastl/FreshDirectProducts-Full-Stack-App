#!/bin/bash

# FreshDirect API - AWS App Runner Deployment Script
# This script deploys the application to AWS App Runner using ECR

set -e  # Exit on error

echo "☁️  FreshDirect API - AWS App Runner Deployment"
echo "=============================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Configuration - UPDATE THESE VALUES
AWS_REGION="${AWS_REGION:-us-east-1}"
AWS_ACCOUNT_ID="${AWS_ACCOUNT_ID:-YOUR_ACCOUNT_ID}"
ECR_REPO_NAME="freshdirect-api"
SERVICE_NAME="freshdirect-api"
IMAGE_TAG="${IMAGE_TAG:-latest}"

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}Error: AWS CLI not found. Please install it first.${NC}"
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo -e "${RED}Error: Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

echo -e "${YELLOW}Configuration:${NC}"
echo "  AWS Region:    $AWS_REGION"
echo "  Account ID:    $AWS_ACCOUNT_ID"
echo "  ECR Repo:      $ECR_REPO_NAME"
echo "  Service Name:  $SERVICE_NAME"
echo "  Image Tag:     $IMAGE_TAG"
echo ""

# Confirm deployment
read -p "Do you want to proceed with deployment? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Deployment cancelled."
    exit 0
fi

echo ""
echo -e "${BLUE}Step 1: Creating ECR repository (if not exists)...${NC}"
aws ecr describe-repositories --repository-names $ECR_REPO_NAME --region $AWS_REGION 2>/dev/null || \
    aws ecr create-repository \
        --repository-name $ECR_REPO_NAME \
        --region $AWS_REGION \
        --image-scanning-configuration scanOnPush=true
echo -e "${GREEN}✓ ECR repository ready${NC}"
echo ""

echo -e "${BLUE}Step 2: Logging into ECR...${NC}"
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
echo -e "${GREEN}✓ Logged into ECR${NC}"
echo ""

echo -e "${BLUE}Step 3: Building Docker image...${NC}"
docker build -t $ECR_REPO_NAME:$IMAGE_TAG .
echo -e "${GREEN}✓ Docker image built${NC}"
echo ""

echo -e "${BLUE}Step 4: Tagging image for ECR...${NC}"
ECR_URI="$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_NAME:$IMAGE_TAG"
docker tag $ECR_REPO_NAME:$IMAGE_TAG $ECR_URI
echo -e "${GREEN}✓ Image tagged: $ECR_URI${NC}"
echo ""

echo -e "${BLUE}Step 5: Pushing image to ECR...${NC}"
docker push $ECR_URI
echo -e "${GREEN}✓ Image pushed to ECR${NC}"
echo ""

echo -e "${BLUE}Step 6: Checking if App Runner service exists...${NC}"
SERVICE_ARN=$(aws apprunner list-services --region $AWS_REGION --query "ServiceSummaryList[?ServiceName=='$SERVICE_NAME'].ServiceArn" --output text)

if [ -z "$SERVICE_ARN" ]; then
    echo "Service does not exist. Creating new service..."
    echo ""
    
    echo -e "${BLUE}Step 7: Creating IAM role for App Runner...${NC}"
    
    # Create access role for ECR
    cat > /tmp/apprunner-trust-policy.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "build.apprunner.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF
    
    ROLE_NAME="AppRunnerECRAccessRole"
    aws iam create-role \
        --role-name $ROLE_NAME \
        --assume-role-policy-document file:///tmp/apprunner-trust-policy.json \
        2>/dev/null || echo "Role already exists"
    
    aws iam attach-role-policy \
        --role-name $ROLE_NAME \
        --policy-arn arn:aws:iam::aws:policy/service-role/AWSAppRunnerServicePolicyForECRAccess \
        2>/dev/null || echo "Policy already attached"
    
    ROLE_ARN="arn:aws:iam::$AWS_ACCOUNT_ID:role/$ROLE_NAME"
    echo -e "${GREEN}✓ IAM role configured${NC}"
    echo ""
    
    echo -e "${BLUE}Step 8: Creating App Runner service...${NC}"
    SERVICE_ARN=$(aws apprunner create-service \
        --service-name $SERVICE_NAME \
        --region $AWS_REGION \
        --source-configuration "{
            \"ImageRepository\": {
                \"ImageIdentifier\": \"$ECR_URI\",
                \"ImageRepositoryType\": \"ECR\",
                \"ImageConfiguration\": {
                    \"Port\": \"8080\",
                    \"RuntimeEnvironmentVariables\": {
                        \"ENVIRONMENT\": \"production\"
                    }
                }
            },
            \"AutoDeploymentsEnabled\": true,
            \"AuthenticationConfiguration\": {
                \"AccessRoleArn\": \"$ROLE_ARN\"
            }
        }" \
        --instance-configuration "{
            \"Cpu\": \"1 vCPU\",
            \"Memory\": \"2 GB\"
        }" \
        --health-check-configuration "{
            \"Protocol\": \"HTTP\",
            \"Path\": \"/api/health\",
            \"Interval\": 30,
            \"Timeout\": 5,
            \"HealthyThreshold\": 1,
            \"UnhealthyThreshold\": 3
        }" \
        --query 'Service.ServiceArn' \
        --output text)
    
    echo -e "${GREEN}✓ App Runner service created${NC}"
    echo "   Service ARN: $SERVICE_ARN"
else
    echo "Service exists. Updating with new image..."
    echo "   Service ARN: $SERVICE_ARN"
    echo ""
    
    echo -e "${BLUE}Step 7: Updating App Runner service...${NC}"
    aws apprunner update-service \
        --service-arn $SERVICE_ARN \
        --region $AWS_REGION \
        --source-configuration "{
            \"ImageRepository\": {
                \"ImageIdentifier\": \"$ECR_URI\",
                \"ImageRepositoryType\": \"ECR\",
                \"ImageConfiguration\": {
                    \"Port\": \"8080\"
                }
            }
        }" > /dev/null
    
    echo -e "${GREEN}✓ App Runner service updated${NC}"
fi

echo ""
echo -e "${BLUE}Step 8: Waiting for deployment to complete...${NC}"
echo "This may take 3-5 minutes..."
echo ""

# Wait for service to be running
while true; do
    STATUS=$(aws apprunner describe-service \
        --service-arn $SERVICE_ARN \
        --region $AWS_REGION \
        --query 'Service.Status' \
        --output text)
    
    if [ "$STATUS" == "RUNNING" ]; then
        echo -e "${GREEN}✓ Service is running!${NC}"
        break
    elif [ "$STATUS" == "CREATE_FAILED" ] || [ "$STATUS" == "UPDATE_FAILED" ]; then
        echo -e "${RED}✗ Deployment failed with status: $STATUS${NC}"
        exit 1
    else
        echo "   Status: $STATUS (waiting...)"
        sleep 15
    fi
done

echo ""
echo -e "${BLUE}Step 9: Getting service URL...${NC}"
SERVICE_URL=$(aws apprunner describe-service \
    --service-arn $SERVICE_ARN \
    --region $AWS_REGION \
    --query 'Service.ServiceUrl' \
    --output text)

echo -e "${GREEN}✓ Service URL: https://$SERVICE_URL${NC}"
echo ""

echo -e "${BLUE}Step 10: Testing deployed service...${NC}"
sleep 10  # Give it a moment to be fully ready

HEALTH_CHECK=$(curl -s https://$SERVICE_URL/api/health)
if echo "$HEALTH_CHECK" | grep -q "healthy"; then
    echo -e "${GREEN}✓ Health check passed!${NC}"
    echo "   Response: $HEALTH_CHECK"
else
    echo -e "${YELLOW}⚠ Health check may still be initializing${NC}"
fi

echo ""
echo "=============================================="
echo -e "${GREEN}🎉 Deployment Complete!${NC}"
echo "=============================================="
echo ""
echo "📍 Service Information:"
echo "   Service Name:  $SERVICE_NAME"
echo "   Service ARN:   $SERVICE_ARN"
echo "   Service URL:   https://$SERVICE_URL"
echo "   Region:        $AWS_REGION"
echo ""
echo "🔗 Access Points:"
echo "   Homepage:      https://$SERVICE_URL"
echo "   Health Check:  https://$SERVICE_URL/api/health"
echo "   Products API:  https://$SERVICE_URL/api/products"
echo "   Orders API:    https://$SERVICE_URL/api/orders"
echo ""
echo "📊 Monitoring:"
echo "   App Runner Console: https://console.aws.amazon.com/apprunner/home?region=$AWS_REGION#/services/$SERVICE_NAME"
echo "   CloudWatch Logs:    https://console.aws.amazon.com/cloudwatch/home?region=$AWS_REGION#logsV2:log-groups"
echo ""
echo "🔧 Useful Commands:"
echo "   View logs:     aws logs tail /aws/apprunner/$SERVICE_NAME/application --follow --region $AWS_REGION"
echo "   Pause service: aws apprunner pause-service --service-arn $SERVICE_ARN --region $AWS_REGION"
echo "   Resume:        aws apprunner resume-service --service-arn $SERVICE_ARN --region $AWS_REGION"
echo "   Delete:        aws apprunner delete-service --service-arn $SERVICE_ARN --region $AWS_REGION"
echo ""
echo "✨ Next Steps:"
echo "   1. Test the API endpoints"
echo "   2. Configure custom domain (optional)"
echo "   3. Set up CloudWatch alarms"
echo "   4. Configure auto-scaling"
echo "   5. Take screenshots for your assignment!"
echo ""
