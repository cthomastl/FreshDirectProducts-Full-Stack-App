# FreshDirect API - AWS App Runner Application

Production-ready containerized Flask API for the FreshDirect food distribution platform.

## 🚀 Features

- **RESTful API** for product catalog and order management
- **Containerized** with Docker for AWS App Runner deployment
- **Production-ready** with Gunicorn WSGI server
- **Health checks** for monitoring and auto-healing
- **CORS enabled** for frontend integration
- **Scalable** architecture ready for high traffic

---

## 📋 API Endpoints

### Health Check
```
GET /api/health
```
Returns service health status

### Products
```
GET /api/products
GET /api/products?category=Dairy
GET /api/products/{id}
```
Retrieve product catalog with optional filtering

### Orders
```
POST /api/orders
GET /api/orders/{id}
```
Create and retrieve customer orders

### Delivery
```
GET /api/delivery-slots
```
Get available delivery time windows

### Statistics
```
GET /api/stats
```
Platform metrics and analytics

---

## 🐳 Local Development

### Prerequisites
- Docker installed
- Python 3.11+ (for local testing without Docker)

### Run Locally with Docker

1. **Build the Docker image:**
```bash
docker build -t freshdirect-api .
```

2. **Run the container:**
```bash
docker run -p 8080:8080 freshdirect-api
```

3. **Test the application:**
```bash
curl http://localhost:8080/api/health
```

4. **View in browser:**
```
http://localhost:8080
```

### Run Locally with Python (Development)

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the application:**
```bash
python app.py
```

3. **Access at:**
```
http://localhost:8080
```

---

## ☁️ AWS App Runner Deployment

### Method 1: Deploy from Source (GitHub)

1. **Push code to GitHub repository**

2. **Create App Runner service:**
```bash
aws apprunner create-service \
  --service-name freshdirect-api \
  --source-configuration '{
    "CodeRepository": {
      "RepositoryUrl": "https://github.com/YOUR-USERNAME/freshdirect-api",
      "SourceCodeVersion": {
        "Type": "BRANCH",
        "Value": "main"
      },
      "CodeConfiguration": {
        "ConfigurationSource": "REPOSITORY",
        "CodeConfigurationValues": {
          "Runtime": "PYTHON_3",
          "BuildCommand": "pip install -r requirements.txt",
          "StartCommand": "gunicorn --bind 0.0.0.0:8080 app:app",
          "Port": "8080"
        }
      }
    },
    "AutoDeploymentsEnabled": true
  }' \
  --instance-configuration '{
    "Cpu": "1 vCPU",
    "Memory": "2 GB"
  }'
```

### Method 2: Deploy from ECR (Container Image)

1. **Build and tag Docker image:**
```bash
docker build -t freshdirect-api .
```

2. **Create ECR repository:**
```bash
aws ecr create-repository --repository-name freshdirect-api --region us-east-1
```

3. **Authenticate Docker to ECR:**
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR-ACCOUNT-ID.dkr.ecr.us-east-1.amazonaws.com
```

4. **Tag and push image:**
```bash
docker tag freshdirect-api:latest YOUR-ACCOUNT-ID.dkr.ecr.us-east-1.amazonaws.com/freshdirect-api:latest
docker push YOUR-ACCOUNT-ID.dkr.ecr.us-east-1.amazonaws.com/freshdirect-api:latest
```

5. **Create App Runner service from ECR:**
```bash
aws apprunner create-service \
  --service-name freshdirect-api \
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "YOUR-ACCOUNT-ID.dkr.ecr.us-east-1.amazonaws.com/freshdirect-api:latest",
      "ImageRepositoryType": "ECR",
      "ImageConfiguration": {
        "Port": "8080"
      }
    },
    "AutoDeploymentsEnabled": true
  }' \
  --instance-configuration '{
    "Cpu": "1 vCPU",
    "Memory": "2 GB"
  }'
```

### Method 3: AWS Console (GUI)

1. **Go to AWS App Runner Console**
   - https://console.aws.amazon.com/apprunner

2. **Click "Create service"**

3. **Choose source:**
   - **Container registry:** Select ECR and choose your image
   - **Source code repository:** Connect GitHub repo

4. **Configure service:**
   - Service name: `freshdirect-api`
   - Port: `8080`
   - CPU: 1 vCPU
   - Memory: 2 GB

5. **Configure health check:**
   - Path: `/api/health`
   - Interval: 30 seconds
   - Timeout: 5 seconds
   - Healthy threshold: 1
   - Unhealthy threshold: 3

6. **Configure auto scaling:**
   - Min instances: 1
   - Max instances: 10
   - Max concurrency: 100

7. **Review and create**

---

## 🔧 Configuration

### Environment Variables

You can configure the application using environment variables:

```bash
PORT=8080                    # Server port (default: 8080)
ENVIRONMENT=production       # Environment name
```

Set in App Runner:
```bash
aws apprunner update-service \
  --service-arn YOUR-SERVICE-ARN \
  --source-configuration '{
    "ImageRepository": {
      "ImageConfiguration": {
        "RuntimeEnvironmentVariables": {
          "ENVIRONMENT": "production"
        }
      }
    }
  }'
```

---

## 📊 Monitoring

### Health Check
App Runner automatically monitors `/api/health` endpoint

### CloudWatch Logs
View application logs:
```bash
aws logs tail /aws/apprunner/freshdirect-api/application --follow
```

### Metrics
Monitor in CloudWatch:
- Request count
- Response time
- Error rate
- CPU/Memory utilization
- Active instances

---

## 🧪 Testing the API

### Test Health Check
```bash
curl https://YOUR-APP-RUNNER-URL.awsapprunner.com/api/health
```

### Get All Products
```bash
curl https://YOUR-APP-RUNNER-URL.awsapprunner.com/api/products
```

### Get Products by Category
```bash
curl https://YOUR-APP-RUNNER-URL.awsapprunner.com/api/products?category=Dairy
```

### Create an Order
```bash
curl -X POST https://YOUR-APP-RUNNER-URL.awsapprunner.com/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "555-0123",
    "items": [
      {"product_id": "prod-001", "quantity": 2},
      {"product_id": "prod-003", "quantity": 1}
    ],
    "delivery_slot": "morning",
    "delivery_address": "123 Main St, Houston, TX 77002",
    "delivery_instructions": "Leave at front door"
  }'
```

### Get Order Status
```bash
curl https://YOUR-APP-RUNNER-URL.awsapprunner.com/api/orders/ORDER-ID
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│         AWS App Runner Service              │
├─────────────────────────────────────────────┤
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │     Load Balancer (Managed)          │  │
│  └──────────────────────────────────────┘  │
│                    │                        │
│  ┌─────────────────▼──────────────────┐    │
│  │   Container Instances (Auto-scale) │    │
│  │                                     │    │
│  │  ┌──────────────────────────────┐  │    │
│  │  │  Gunicorn WSGI Server        │  │    │
│  │  │  ├─ Worker 1 (Flask App)     │  │    │
│  │  │  └─ Worker 2 (Flask App)     │  │    │
│  │  └──────────────────────────────┘  │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  ┌──────────────────────────────────────┐  │
│  │   Health Check Monitor               │  │
│  │   (/api/health every 30s)            │  │
│  └──────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │   CloudWatch Logs   │
    │   CloudWatch Metrics│
    └─────────────────────┘
```

---

## 📈 Scaling Configuration

App Runner automatically scales based on:
- **Concurrent requests** per instance
- **CPU utilization**
- **Memory usage**

Default configuration:
- Min instances: 1
- Max instances: 10
- Max concurrency per instance: 100

Adjust as needed:
```bash
aws apprunner update-service \
  --service-arn YOUR-SERVICE-ARN \
  --auto-scaling-configuration-arn YOUR-AUTO-SCALING-CONFIG-ARN
```

---

## 🔒 Security Best Practices

✅ **Non-root user** in container
✅ **Health checks** enabled
✅ **HTTPS enforced** by App Runner
✅ **CORS configured** for frontend integration
✅ **Input validation** on all endpoints
✅ **Error handling** with proper status codes

### Additional Security Recommendations:
- Add authentication (Cognito/JWT)
- Implement rate limiting
- Add request validation
- Use AWS WAF for DDoS protection
- Enable VPC connector for private resources

---

## 💰 Cost Estimation

**AWS App Runner Pricing (us-east-1):**
- Provisioned container: $0.007/hour (~$5.04/month)
- Active container: $0.064/vCPU-hour + $0.007/GB-hour
- Build time: $0.005/build minute

**Example monthly cost (low traffic):**
- 1 instance running 24/7: ~$50-70/month
- With auto-scaling (2-5 instances average): ~$100-200/month

---

## 🚦 Next Steps

### For Production:
1. **Add database integration** (DynamoDB/Aurora)
2. **Implement authentication** (Cognito)
3. **Add caching layer** (ElastiCache)
4. **Set up CI/CD pipeline** (GitHub Actions → ECR → App Runner)
5. **Configure custom domain** (Route 53 + ACM certificate)
6. **Enable VPC connector** for RDS/ERP integration
7. **Add comprehensive logging** (structured JSON logs)
8. **Implement metrics** (custom CloudWatch metrics)

### For Your Assignment:
1. **Deploy to App Runner**
2. **Take screenshots** of:
   - App Runner service dashboard
   - Service URL and status
   - CloudWatch logs
   - Health check status
   - API responses
3. **Document in Unit 4 Part 2**

---

## 👥 Team

- **Mehak Saeed** - Co-Founder & CEO
- **Chris Thomas** - Co-Founder & COO
- **Alex Moise** - Co-Founder & CTO
- **Tyler Kizer** - Co-Founder & CFO

**Course:** IT473 Cloud Infrastructure and Architecture  
**University:** Purdue University Global  
**Project:** FreshDirect Food Distributors E-Commerce Platform

---

## 📝 License

Educational project for Purdue University Global IT473 course.

---

## 🆘 Troubleshooting

### Container won't start
- Check logs: `aws logs tail /aws/apprunner/freshdirect-api/application`
- Verify Dockerfile builds locally: `docker build -t test .`
- Ensure port 8080 is exposed

### Health check failing
- Test locally: `curl http://localhost:8080/api/health`
- Verify health check path in App Runner config
- Check application logs for errors

### High latency
- Increase instance size (CPU/Memory)
- Add more instances (auto-scaling)
- Implement caching (Redis/ElastiCache)

### Connection refused
- Verify security group allows traffic
- Check VPC connector configuration (if using private resources)
- Ensure App Runner service is running

---

## 📞 Support

For issues or questions:
1. Check CloudWatch Logs
2. Review App Runner service events
3. Test API endpoints locally
4. Verify Docker container runs locally
5. Check AWS service health dashboard

---

**Last Updated:** January 2026  
**Version:** 1.0.0
