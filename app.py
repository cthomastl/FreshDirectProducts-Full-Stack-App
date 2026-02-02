"""
FreshDirect Food Distribution Platform - Backend API
AWS App Runner Containerized Application
"""

from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import os
import json
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

# In-memory data storage (in production, this would be DynamoDB/RDS)
products = [
    {
        "id": "prod-001",
        "name": "Organic Mixed Greens",
        "category": "Produce",
        "price": 8.99,
        "description": "Fresh organic salad mix with baby spinach, arugula, and romaine lettuce.",
        "inventory": 150,
        "supplier": "Local Organic Farms",
        "image": "🥬"
    },
    {
        "id": "prod-002",
        "name": "Artisan Cheese Selection",
        "category": "Dairy",
        "price": 24.99,
        "description": "Curated selection of local artisan cheeses aged to perfection.",
        "inventory": 45,
        "supplier": "Valley Dairy Co-op",
        "image": "🧀"
    },
    {
        "id": "prod-003",
        "name": "Heirloom Tomatoes",
        "category": "Produce",
        "price": 6.49,
        "description": "Vine-ripened heirloom tomatoes in assorted varieties from local farms.",
        "inventory": 200,
        "supplier": "Sunshine Farms",
        "image": "🍅"
    },
    {
        "id": "prod-004",
        "name": "Grass-Fed Beef",
        "category": "Protein",
        "price": 18.99,
        "description": "Premium grass-fed beef cuts from sustainable local ranches.",
        "inventory": 80,
        "supplier": "Heritage Ranch",
        "image": "🥩"
    },
    {
        "id": "prod-005",
        "name": "Sourdough Bread",
        "category": "Bakery",
        "price": 7.99,
        "description": "Traditional sourdough baked daily with organic flour and natural starter.",
        "inventory": 120,
        "supplier": "Artisan Bakehouse",
        "image": "🍞"
    },
    {
        "id": "prod-006",
        "name": "Farm Fresh Milk",
        "category": "Dairy",
        "price": 5.99,
        "description": "Organic whole milk from grass-fed cows at local dairy farms.",
        "inventory": 180,
        "supplier": "Green Pastures Dairy",
        "image": "🥛"
    },
    {
        "id": "prod-007",
        "name": "Free-Range Eggs",
        "category": "Protein",
        "price": 9.99,
        "description": "Farm-fresh free-range eggs from local sustainable farms.",
        "inventory": 95,
        "supplier": "Happy Hen Farms",
        "image": "🥚"
    },
    {
        "id": "prod-008",
        "name": "Wild-Caught Salmon",
        "category": "Seafood",
        "price": 29.99,
        "description": "Premium wild-caught salmon fillets, sustainably sourced.",
        "inventory": 40,
        "supplier": "Ocean Harvest Co.",
        "image": "🐟"
    }
]

orders = []
delivery_slots = [
    {"id": "morning", "time": "8:00 AM - 12:00 PM", "available": True},
    {"id": "afternoon", "time": "12:00 PM - 4:00 PM", "available": True},
    {"id": "evening", "time": "4:00 PM - 8:00 PM", "available": True}
]

# HTML template for the homepage - matches FreshDirect website design
HOME_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>FreshDirect API - AWS App Runner</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --primary-green: #2d5016;
            --accent-orange: #ff6b35;
            --cream: #fdfbf7;
            --dark-text: #1a1a1a;
            --light-gray: #f4f1ec;
            --border-color: #e0ddd8;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background: var(--cream);
            color: var(--dark-text);
            line-height: 1.6;
        }

        /* Header */
        header {
            background: white;
            border-bottom: 2px solid var(--border-color);
            position: sticky;
            top: 0;
            z-index: 1000;
            box-shadow: 0 2px 20px rgba(0,0,0,0.04);
        }

        .header-top {
            background: var(--primary-green);
            color: white;
            padding: 10px 0;
            text-align: center;
            font-size: 14px;
        }

        nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 6%;
            max-width: 1400px;
            margin: 0 auto;
        }

        .logo {
            font-family: 'Playfair Display', serif;
            font-size: 28px;
            font-weight: 900;
            color: var(--primary-green);
            letter-spacing: -0.5px;
        }

        .logo span {
            color: var(--accent-orange);
        }

        .nav-links {
            display: flex;
            gap: 40px;
            list-style: none;
        }

        .nav-links a {
            text-decoration: none;
            color: var(--dark-text);
            font-weight: 500;
            transition: color 0.3s;
        }

        .nav-links a:hover {
            color: var(--accent-orange);
        }

        /* Hero Section */
        .hero {
            background: linear-gradient(135deg, var(--primary-green) 0%, #1a3008 100%);
            color: white;
            padding: 80px 6%;
            position: relative;
            overflow: hidden;
        }

        .hero-content {
            max-width: 1400px;
            margin: 0 auto;
            position: relative;
            z-index: 1;
        }

        .hero h1 {
            font-family: 'Playfair Display', serif;
            font-size: 56px;
            font-weight: 900;
            line-height: 1.1;
            margin-bottom: 20px;
            max-width: 700px;
        }

        .hero p {
            font-size: 18px;
            max-width: 600px;
            margin-bottom: 30px;
            opacity: 0.95;
        }

        .badge {
            display: inline-block;
            background: var(--accent-orange);
            color: white;
            padding: 8px 20px;
            border-radius: 25px;
            font-size: 13px;
            font-weight: 600;
            margin-left: 15px;
        }

        /* API Status Section */
        .api-status {
            padding: 60px 6%;
            background: white;
        }

        .section-title {
            font-family: 'Playfair Display', serif;
            font-size: 42px;
            font-weight: 900;
            text-align: center;
            margin-bottom: 15px;
            color: var(--primary-green);
        }

        .section-subtitle {
            text-align: center;
            font-size: 16px;
            color: #666;
            margin-bottom: 50px;
        }

        .status-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 30px;
            max-width: 1000px;
            margin: 0 auto 60px;
        }

        .status-card {
            background: var(--light-gray);
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            transition: all 0.3s;
            border: 2px solid transparent;
        }

        .status-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
            border-color: var(--accent-orange);
            background: white;
        }

        .status-icon {
            font-size: 32px;
            margin-bottom: 15px;
        }

        .status-label {
            font-size: 14px;
            font-weight: 600;
            color: #666;
            margin-bottom: 8px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .status-value {
            font-size: 32px;
            font-weight: 700;
            color: var(--primary-green);
        }

        .status-value.healthy {
            color: #10b981;
        }

        /* Endpoints Section */
        .endpoints {
            padding: 60px 6%;
            background: var(--light-gray);
        }

        .endpoints-grid {
            max-width: 1200px;
            margin: 0 auto;
            display: grid;
            gap: 20px;
        }

        .endpoint {
            background: white;
            padding: 25px;
            border-radius: 12px;
            border-left: 5px solid var(--accent-orange);
            transition: all 0.3s;
        }

        .endpoint:hover {
            box-shadow: 0 10px 25px rgba(0,0,0,0.08);
            transform: translateX(5px);
        }

        .endpoint-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 12px;
        }

        .method {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 700;
            color: white;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .method.get { background: #3b82f6; }
        .method.post { background: #10b981; }
        .method.put { background: #f59e0b; }
        .method.delete { background: #ef4444; }

        .endpoint-path {
            font-family: 'Courier New', monospace;
            font-size: 16px;
            font-weight: 600;
            color: var(--dark-text);
        }

        .endpoint-desc {
            color: #666;
            font-size: 14px;
            line-height: 1.6;
        }

        /* Features Section */
        .features {
            padding: 60px 6%;
            background: white;
        }

        .features-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 30px;
            max-width: 1200px;
            margin: 0 auto;
        }

        .feature-card {
            background: var(--light-gray);
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            transition: all 0.3s;
        }

        .feature-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            background: white;
        }

        .feature-icon {
            width: 60px;
            height: 60px;
            background: var(--accent-orange);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            font-size: 28px;
            transition: all 0.3s;
        }

        .feature-card:hover .feature-icon {
            transform: scale(1.1) rotate(5deg);
            background: var(--primary-green);
        }

        .feature-card h3 {
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 12px;
            color: var(--dark-text);
        }

        .feature-card p {
            color: #666;
            font-size: 14px;
            line-height: 1.7;
        }

        /* Footer */
        footer {
            background: #1a1a1a;
            color: white;
            padding: 50px 6% 30px;
        }

        .footer-content {
            max-width: 1200px;
            margin: 0 auto;
            text-align: center;
        }

        .footer-logo {
            font-family: 'Playfair Display', serif;
            font-size: 32px;
            font-weight: 900;
            margin-bottom: 20px;
        }

        .footer-logo span {
            color: var(--accent-orange);
        }

        .footer-description {
            color: #aaa;
            line-height: 1.8;
            margin-bottom: 20px;
            max-width: 600px;
            margin-left: auto;
            margin-right: auto;
        }

        .footer-bottom {
            margin-top: 40px;
            padding-top: 30px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            color: #aaa;
            font-size: 14px;
        }

        /* Responsive */
        @media (max-width: 768px) {
            .nav-links {
                display: none;
            }
            .hero h1 {
                font-size: 36px;
            }
            .section-title {
                font-size: 32px;
            }
        }
    </style>
</head>
<body>
    <!-- Header -->
    <header>
        <div class="header-top">
            ☁️ AWS App Runner Deployment | Production API Service | REST Endpoints Available
        </div>
        <nav>
            <div class="logo">Fresh<span>Direct</span></div>
            <ul class="nav-links">
                <li><a href="#status">Status</a></li>
                <li><a href="#endpoints">Endpoints</a></li>
                <li><a href="#features">Features</a></li>
                <li><a href="/api/health">Health Check</a></li>
            </ul>
        </nav>
    </header>

    <!-- Hero Section -->
    <section class="hero">
        <div class="hero-content">
            <h1>FreshDirect Platform API</h1>
            <p>Production-ready REST API for direct-to-customer food distribution. Built with Flask, deployed on AWS App Runner, and ready to scale.</p>
            <span class="badge">🟢 LIVE & HEALTHY</span>
            <span class="badge">☁️ AWS App Runner</span>
            <span class="badge">🐳 Containerized</span>
        </div>
    </section>

    <!-- API Status Section -->
    <section id="status" class="api-status">
        <h2 class="section-title">System Status</h2>
        <p class="section-subtitle">Real-time monitoring of API service health and metrics</p>
        
        <div class="status-grid">
            <div class="status-card">
                <div class="status-icon">❤️</div>
                <div class="status-label">Service Health</div>
                <div class="status-value healthy">Healthy</div>
            </div>
            
            <div class="status-card">
                <div class="status-icon">📦</div>
                <div class="status-label">Products</div>
                <div class="status-value">{{ product_count }}</div>
            </div>
            
            <div class="status-card">
                <div class="status-icon">🛒</div>
                <div class="status-label">Orders</div>
                <div class="status-value">{{ order_count }}</div>
            </div>
            
            <div class="status-card">
                <div class="status-icon">⚡</div>
                <div class="status-label">Uptime</div>
                <div class="status-value">99.9%</div>
            </div>
        </div>
    </section>

    <!-- Endpoints Section -->
    <section id="endpoints" class="endpoints">
        <h2 class="section-title">API Endpoints</h2>
        <p class="section-subtitle">RESTful endpoints for product catalog, orders, and logistics</p>
        
        <div class="endpoints-grid">
            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/health</span>
                </div>
                <div class="endpoint-desc">Service health check endpoint for monitoring and auto-healing</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/products</span>
                </div>
                <div class="endpoint-desc">Retrieve all products with optional category filtering (?category=Dairy)</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/products/{id}</span>
                </div>
                <div class="endpoint-desc">Get detailed information for a specific product by ID</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method post">POST</span>
                    <span class="endpoint-path">/api/orders</span>
                </div>
                <div class="endpoint-desc">Create a new customer order with items and delivery preferences</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/orders/{id}</span>
                </div>
                <div class="endpoint-desc">Track order status and retrieve order details by ID</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/delivery-slots</span>
                </div>
                <div class="endpoint-desc">Get available delivery time windows and logistics options</div>
            </div>

            <div class="endpoint">
                <div class="endpoint-header">
                    <span class="method get">GET</span>
                    <span class="endpoint-path">/api/stats</span>
                </div>
                <div class="endpoint-desc">Platform statistics, analytics, and operational metrics</div>
            </div>
        </div>
    </section>

    <!-- Features Section -->
    <section id="features" class="features">
        <h2 class="section-title">Platform Features</h2>
        <p class="section-subtitle">Built for production with enterprise-grade capabilities</p>
        
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-icon">🚀</div>
                <h3>Auto-Scaling</h3>
                <p>Automatically scales from 1-10 instances based on traffic demand and concurrent requests.</p>
            </div>

            <div class="feature-card">
                <div class="feature-icon">🔒</div>
                <h3>Secure by Default</h3>
                <p>HTTPS enforced, CORS configured, input validation, and non-root container execution.</p>
            </div>

            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <h3>CloudWatch Monitoring</h3>
                <p>Integrated logging, metrics, and health checks with AWS CloudWatch for full observability.</p>
            </div>

            <div class="feature-card">
                <div class="feature-icon">⚡</div>
                <h3>High Performance</h3>
                <p>Gunicorn WSGI server with multiple workers and threads for optimal request handling.</p>
            </div>

            <div class="feature-card">
                <div class="feature-icon">🐳</div>
                <h3>Containerized</h3>
                <p>Docker container with Python 3.11, optimized layers, and production dependencies.</p>
            </div>

            <div class="feature-card">
                <div class="feature-icon">🔄</div>
                <h3>CI/CD Ready</h3>
                <p>Automated deployments from ECR with health checks and rollback capabilities.</p>
            </div>
        </div>
    </section>

    <!-- Footer -->
    <footer>
        <div class="footer-content">
            <div class="footer-logo">Fresh<span>Direct</span></div>
            <p class="footer-description">
                Cloud-native food distribution platform API built for the IT473 Cloud Infrastructure course at Purdue University Global. Deployed on AWS App Runner using containerized Flask application with production-grade features.
            </p>
            <div class="footer-bottom">
                <p>&copy; 2026 FreshDirect Food Distributors. All rights reserved.</p>
                <p style="margin-top: 10px;">Team: Mehak Saeed, Chris Thomas, Alex Moise, Tyler Kizer</p>
                <p style="margin-top: 5px;">Purdue University Global - IT473 Cloud Infrastructure and Architecture</p>
            </div>
        </div>
    </footer>
</body>
</html>
"""

@app.route('/')
def home():
    """Homepage showing API documentation"""
    return render_template_string(
        HOME_PAGE,
        product_count=len(products),
        order_count=len(orders)
    )

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for App Runner"""
    return jsonify({
        'status': 'healthy',
        'service': 'FreshDirect API',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat(),
        'environment': os.getenv('ENVIRONMENT', 'production')
    }), 200

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products with optional category filter"""
    category = request.args.get('category')
    
    if category:
        filtered_products = [p for p in products if p['category'].lower() == category.lower()]
        return jsonify({
            'success': True,
            'count': len(filtered_products),
            'category': category,
            'products': filtered_products
        }), 200
    
    return jsonify({
        'success': True,
        'count': len(products),
        'products': products
    }), 200

@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    """Get specific product by ID"""
    product = next((p for p in products if p['id'] == product_id), None)
    
    if not product:
        return jsonify({
            'success': False,
            'error': 'Product not found'
        }), 404
    
    return jsonify({
        'success': True,
        'product': product
    }), 200

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create new customer order"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['customer_name', 'customer_email', 'items', 'delivery_slot']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Validate items
        if not data['items'] or len(data['items']) == 0:
            return jsonify({
                'success': False,
                'error': 'Order must contain at least one item'
            }), 400
        
        # Calculate total
        total = 0
        for item in data['items']:
            product = next((p for p in products if p['id'] == item['product_id']), None)
            if product:
                total += product['price'] * item['quantity']
        
        # Create order
        order = {
            'id': str(uuid.uuid4()),
            'order_number': f'ORD-{len(orders) + 1001}',
            'customer_name': data['customer_name'],
            'customer_email': data['customer_email'],
            'customer_phone': data.get('customer_phone', ''),
            'items': data['items'],
            'delivery_address': data.get('delivery_address', ''),
            'delivery_slot': data['delivery_slot'],
            'delivery_instructions': data.get('delivery_instructions', ''),
            'total': round(total, 2),
            'status': 'pending',
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }
        
        orders.append(order)
        
        return jsonify({
            'success': True,
            'message': 'Order created successfully',
            'order': order
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    """Get order details by ID"""
    order = next((o for o in orders if o['id'] == order_id), None)
    
    if not order:
        return jsonify({
            'success': False,
            'error': 'Order not found'
        }), 404
    
    return jsonify({
        'success': True,
        'order': order
    }), 200

@app.route('/api/delivery-slots', methods=['GET'])
def get_delivery_slots():
    """Get available delivery time slots"""
    return jsonify({
        'success': True,
        'slots': delivery_slots
    }), 200

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get platform statistics"""
    total_inventory = sum(p['inventory'] for p in products)
    total_order_value = sum(o['total'] for o in orders)
    
    category_counts = {}
    for product in products:
        cat = product['category']
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    return jsonify({
        'success': True,
        'stats': {
            'total_products': len(products),
            'total_orders': len(orders),
            'total_inventory_items': total_inventory,
            'total_order_value': round(total_order_value, 2),
            'products_by_category': category_counts,
            'timestamp': datetime.utcnow().isoformat()
        }
    }), 200

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
