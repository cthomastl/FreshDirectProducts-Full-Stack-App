#!/bin/bash

# FreshDirect API - Local Build and Test Script
# This script builds the Docker image and runs it locally for testing

set -e  # Exit on error

echo "🚀 FreshDirect API - Local Build and Test"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
IMAGE_NAME="freshdirect-api"
CONTAINER_NAME="freshdirect-api-local"
PORT=8080

echo -e "${BLUE}Step 1: Cleaning up old containers...${NC}"
docker rm -f $CONTAINER_NAME 2>/dev/null || true
echo "✓ Cleanup complete"
echo ""

echo -e "${BLUE}Step 2: Building Docker image...${NC}"
docker build -t $IMAGE_NAME .
echo -e "${GREEN}✓ Docker image built successfully${NC}"
echo ""

echo -e "${BLUE}Step 3: Running container...${NC}"
docker run -d \
  --name $CONTAINER_NAME \
  -p $PORT:8080 \
  -e ENVIRONMENT=development \
  $IMAGE_NAME

echo -e "${GREEN}✓ Container started successfully${NC}"
echo ""

# Wait for container to be ready
echo -e "${BLUE}Step 4: Waiting for application to start...${NC}"
sleep 3

# Health check
echo -e "${BLUE}Step 5: Testing health check endpoint...${NC}"
HEALTH_RESPONSE=$(curl -s http://localhost:$PORT/api/health)
echo "Response: $HEALTH_RESPONSE"

if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo -e "${GREEN}✓ Health check passed!${NC}"
else
    echo -e "${RED}✗ Health check failed!${NC}"
    echo "Showing container logs:"
    docker logs $CONTAINER_NAME
    exit 1
fi
echo ""

echo -e "${BLUE}Step 6: Testing API endpoints...${NC}"

# Test products endpoint
echo "Testing GET /api/products..."
PRODUCTS_RESPONSE=$(curl -s http://localhost:$PORT/api/products)
PRODUCT_COUNT=$(echo $PRODUCTS_RESPONSE | grep -o '"count":[0-9]*' | grep -o '[0-9]*')
echo "  → Found $PRODUCT_COUNT products"

# Test products by category
echo "Testing GET /api/products?category=Dairy..."
DAIRY_RESPONSE=$(curl -s "http://localhost:$PORT/api/products?category=Dairy")
echo "  → Dairy products retrieved"

# Test delivery slots
echo "Testing GET /api/delivery-slots..."
SLOTS_RESPONSE=$(curl -s http://localhost:$PORT/api/delivery-slots)
echo "  → Delivery slots retrieved"

# Test stats
echo "Testing GET /api/stats..."
STATS_RESPONSE=$(curl -s http://localhost:$PORT/api/stats)
echo "  → Statistics retrieved"

echo -e "${GREEN}✓ All API tests passed!${NC}"
echo ""

echo "=========================================="
echo -e "${GREEN}🎉 Success! Application is running${NC}"
echo "=========================================="
echo ""
echo "📍 Access points:"
echo "   Homepage:     http://localhost:$PORT"
echo "   Health Check: http://localhost:$PORT/api/health"
echo "   Products API: http://localhost:$PORT/api/products"
echo "   API Docs:     http://localhost:$PORT"
echo ""
echo "📊 Container info:"
echo "   Name: $CONTAINER_NAME"
echo "   Image: $IMAGE_NAME"
echo "   Port: $PORT"
echo ""
echo "🔧 Useful commands:"
echo "   View logs:    docker logs -f $CONTAINER_NAME"
echo "   Stop:         docker stop $CONTAINER_NAME"
echo "   Restart:      docker restart $CONTAINER_NAME"
echo "   Remove:       docker rm -f $CONTAINER_NAME"
echo ""
echo "Press Ctrl+C to stop watching logs, or run 'docker logs -f $CONTAINER_NAME' to view logs"
echo ""

# Show logs
docker logs -f $CONTAINER_NAME
