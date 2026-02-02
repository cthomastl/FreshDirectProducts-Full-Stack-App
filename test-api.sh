#!/bin/bash

# FreshDirect API - Test Script
# Tests all API endpoints locally or on deployed service

# Configuration
BASE_URL="${1:-http://localhost:8080}"

echo "🧪 FreshDirect API - Endpoint Testing"
echo "====================================="
echo "Testing against: $BASE_URL"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

# Test counter
PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local method=$1
    local path=$2
    local expected_code=$3
    local data=$4
    local description=$5
    
    echo -e "${BLUE}Testing:${NC} $method $path"
    echo "         $description"
    
    if [ -n "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X $method \
            -H "Content-Type: application/json" \
            -d "$data" \
            "$BASE_URL$path")
    else
        response=$(curl -s -w "\n%{http_code}" -X $method "$BASE_URL$path")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')
    
    if [ "$http_code" -eq "$expected_code" ]; then
        echo -e "${GREEN}✓ PASSED${NC} (HTTP $http_code)"
        echo "   Response: $(echo $body | head -c 100)..."
        ((PASSED++))
    else
        echo -e "${RED}✗ FAILED${NC} (Expected HTTP $expected_code, got $http_code)"
        echo "   Response: $body"
        ((FAILED++))
    fi
    echo ""
}

echo "Starting API tests..."
echo ""

# Test 1: Health Check
test_endpoint "GET" "/api/health" 200 "" "Health check endpoint"

# Test 2: Get all products
test_endpoint "GET" "/api/products" 200 "" "Get all products"

# Test 3: Get products by category
test_endpoint "GET" "/api/products?category=Dairy" 200 "" "Filter products by category"

# Test 4: Get specific product
test_endpoint "GET" "/api/products/prod-001" 200 "" "Get product by ID"

# Test 5: Get non-existent product
test_endpoint "GET" "/api/products/invalid-id" 404 "" "Get non-existent product (should fail)"

# Test 6: Get delivery slots
test_endpoint "GET" "/api/delivery-slots" 200 "" "Get available delivery slots"

# Test 7: Get statistics
test_endpoint "GET" "/api/stats" 200 "" "Get platform statistics"

# Test 8: Create order (valid)
ORDER_DATA='{
  "customer_name": "Test Customer",
  "customer_email": "test@example.com",
  "customer_phone": "555-0123",
  "items": [
    {"product_id": "prod-001", "quantity": 2},
    {"product_id": "prod-003", "quantity": 1}
  ],
  "delivery_slot": "morning",
  "delivery_address": "123 Test St, Houston, TX 77002",
  "delivery_instructions": "Test order - please ignore"
}'
test_endpoint "POST" "/api/orders" 201 "$ORDER_DATA" "Create valid order"

# Test 9: Create order (missing required fields)
INVALID_ORDER='{
  "customer_name": "Test",
  "items": []
}'
test_endpoint "POST" "/api/orders" 400 "$INVALID_ORDER" "Create invalid order (should fail)"

# Test 10: Homepage
test_endpoint "GET" "/" 200 "" "Homepage rendering"

# Test 11: Non-existent endpoint
test_endpoint "GET" "/api/nonexistent" 404 "" "Non-existent endpoint (should fail)"

echo "====================================="
echo "Test Results:"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo "Total:  $((PASSED + FAILED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some tests failed${NC}"
    exit 1
fi
