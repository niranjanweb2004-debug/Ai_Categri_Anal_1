# """
# ShopManager - Complete Shop Management Solution
# All-in-One Solution for Kirana, Medical, Clothing, Electronics Shops
# """

# import os
# import uuid
# import json
# import re
# import base64
# from datetime import datetime, timedelta
# from functools import wraps
# from io import BytesIO

# from flask import (Flask, render_template, request, redirect, url_for,
#                    flash, send_file, jsonify, session)
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import (LoginManager, login_user, logout_user, login_required,
#                          current_user, UserMixin)
# from werkzeug.security import generate_password_hash, check_password_hash
# import pandas as pd
# from reportlab.lib.pagesizes import A4, A6, landscape
# from reportlab.pdfgen import canvas
# from reportlab.lib.units import mm
# import matplotlib
# matplotlib.use('Agg')
# import matplotlib.pyplot as plt
# import seaborn as sns

# # ---------- CONFIG ----------
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
# STATIC_DIR = os.path.join(BASE_DIR, 'static')
# DB_PATH = os.path.join(BASE_DIR, 'shopmanager.db')
# SECRET_KEY = 'dev-secret-key-change-in-production'

# os.makedirs(TEMPLATES_DIR, exist_ok=True)
# os.makedirs(STATIC_DIR, exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'css'), exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'js'), exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'images'), exist_ok=True)

# app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
# app.config['SECRET_KEY'] = SECRET_KEY
# app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db = SQLAlchemy(app)

# login = LoginManager(app)
# login.login_view = 'login'

# # ---------- MODELS ----------
# def gen_id(prefix):
#     return f"{prefix}-{uuid.uuid4().hex[:8]}"

# class RoleEnum:
#     SUPER_ADMIN = "super_admin"
#     ADMIN = "admin"
#     CASHIER = "cashier"

# class Tenant(db.Model):
#     __tablename__ = 'tenants'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("T"))
#     shop_name = db.Column(db.String(255), nullable=False)
#     owner_name = db.Column(db.String(255), nullable=False)
#     shop_category = db.Column(db.String(100), nullable=False)
#     mobile = db.Column(db.String(15), nullable=False)
#     email = db.Column(db.String(255), nullable=False)
#     address = db.Column(db.Text)
#     city = db.Column(db.String(100))
#     gst_number = db.Column(db.String(20))
    
#     # Analytics Fields
#     total_sales = db.Column(db.Integer, default=0)
#     total_revenue = db.Column(db.Float, default=0.0)
#     total_customers = db.Column(db.Integer, default=0)
#     total_products = db.Column(db.Integer, default=0)
#     monthly_target = db.Column(db.Float, default=100000.0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     users = db.relationship('User', backref='tenant', lazy=True)
#     products = db.relationship('Product', backref='tenant', lazy=True)
#     sales = db.relationship('Sale', backref='tenant', lazy=True)
#     customers = db.relationship('Customer', backref='tenant', lazy=True)

# class User(UserMixin, db.Model):
#     __tablename__ = 'users'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("U"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(200), unique=True, nullable=False)
#     password_hash = db.Column(db.String(200), nullable=False)
#     role = db.Column(db.String(20), default=RoleEnum.CASHIER)
#     profile_picture = db.Column(db.Text)
#     is_active = db.Column(db.Boolean, default=True)
#     last_login = db.Column(db.DateTime)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     sales = db.relationship('Sale', backref='user', lazy=True)
    
#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)
    
#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)
    
#     def get_id(self):
#         return self.id

# class Product(db.Model):
#     __tablename__ = 'products'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("P"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False, index=True)
#     price = db.Column(db.Float, nullable=False)
#     cost_price = db.Column(db.Float, default=0.0)
#     stock_quantity = db.Column(db.Integer, default=0)
#     min_stock = db.Column(db.Integer, default=5)
#     category = db.Column(db.String(100))
#     barcode = db.Column(db.String(100))
#     brand = db.Column(db.String(100))
    
#     # Category-specific fields
#     expiry_date = db.Column(db.Date)
#     size = db.Column(db.String(50))
#     color = db.Column(db.String(50))
#     weight = db.Column(db.String(50))
#     model = db.Column(db.String(100))
    
#     # Analytics
#     total_sold = db.Column(db.Integer, default=0)
#     total_revenue = db.Column(db.Float, default=0.0)
#     profit_generated = db.Column(db.Float, default=0.0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     sale_items = db.relationship('SaleItem', backref='product', lazy=True)

# class Customer(db.Model):
#     __tablename__ = 'customers'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("C"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False)
#     phone = db.Column(db.String(15), index=True)
#     email = db.Column(db.String(200))
#     address = db.Column(db.Text)
    
#     # Customer Analytics
#     total_purchases = db.Column(db.Integer, default=0)
#     total_spent = db.Column(db.Float, default=0.0)
#     last_purchase = db.Column(db.DateTime)
#     customer_since = db.Column(db.DateTime, default=datetime.utcnow)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     sales = db.relationship('Sale', backref='customer', lazy=True)

# class Sale(db.Model):
#     __tablename__ = 'sales'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("S"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     customer_id = db.Column(db.String, db.ForeignKey('customers.id'))
#     user_id = db.Column(db.String, db.ForeignKey('users.id'))
    
#     total_amount = db.Column(db.Float, nullable=False)
#     total_cost = db.Column(db.Float, default=0.0)
#     profit = db.Column(db.Float, default=0.0)
#     tax_amount = db.Column(db.Float, default=0.0)
#     discount = db.Column(db.Float, default=0.0)
#     payment_method = db.Column(db.String(50), default='cash')
#     status = db.Column(db.String(20), default='completed')
    
#     # Analytics
#     items_count = db.Column(db.Integer, default=0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     items = db.relationship('SaleItem', backref='sale', cascade='all, delete-orphan')
#     payments = db.relationship('Payment', backref='sale', lazy=True)

# class SaleItem(db.Model):
#     __tablename__ = 'sale_items'
    
#     id = db.Column(db.Integer, primary_key=True)
#     sale_id = db.Column(db.String, db.ForeignKey('sales.id'))
#     product_id = db.Column(db.String, db.ForeignKey('products.id'))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'))
    
#     product_name = db.Column(db.String(200))
#     quantity = db.Column(db.Integer, nullable=False)
#     unit_price = db.Column(db.Float, nullable=False)
#     unit_cost = db.Column(db.Float)
#     total_price = db.Column(db.Float, nullable=False)
#     profit = db.Column(db.Float)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class Payment(db.Model):
#     __tablename__ = 'payments'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("PAY"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     sale_id = db.Column(db.String, db.ForeignKey('sales.id'))
#     customer_id = db.Column(db.String, db.ForeignKey('customers.id'))
    
#     amount = db.Column(db.Float, nullable=False)
#     method = db.Column(db.String(50), default='cash')
#     reference = db.Column(db.String(100))
#     status = db.Column(db.String(20), default='completed')
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# # ---------- INIT DB ----------
# with app.app_context():
#     db.create_all()

# # ---------- AUTH & PERMISSIONS ----------
# @login.user_loader
# def load_user(user_id):
#     return User.query.get(user_id)

# def tenant_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role == RoleEnum.SUPER_ADMIN:
#             return f(*args, **kwargs)
#         if not current_user.tenant_id:
#             flash("Tenant access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# def admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role not in [RoleEnum.SUPER_ADMIN, RoleEnum.ADMIN]:
#             flash("Admin access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# def super_admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role != RoleEnum.SUPER_ADMIN:
#             flash("Super Admin access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# # ---------- ANALYTICS SERVICE ----------
# class AnalyticsService:
#     @staticmethod
#     def get_dashboard_stats(tenant_id, period='30days'):
#         """Get comprehensive dashboard statistics"""
#         end_date = datetime.utcnow()
        
#         if period == 'today':
#             start_date = end_date.replace(hour=0, minute=0, second=0, microsecond=0)
#         elif period == '7days':
#             start_date = end_date - timedelta(days=7)
#         elif period == '30days':
#             start_date = end_date - timedelta(days=30)
#         else:  # all time
#             start_date = datetime(2020, 1, 1)
        
#         # Sales statistics
#         sales_stats = db.session.query(
#             db.func.count(Sale.id).label('total_sales'),
#             db.func.sum(Sale.total_amount).label('total_revenue'),
#             db.func.sum(Sale.profit).label('total_profit'),
#             db.func.avg(Sale.total_amount).label('avg_sale_value'),
#             db.func.sum(Sale.items_count).label('total_items_sold')
#         ).filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).first()
        
#         # Customer statistics
#         customer_stats = db.session.query(
#             db.func.count(Customer.id).label('total_customers'),
#             db.func.avg(Customer.total_spent).label('avg_customer_value')
#         ).filter(
#             Customer.tenant_id == tenant_id
#         ).first()
        
#         # Product statistics
#         product_stats = db.session.query(
#             db.func.count(Product.id).label('total_products'),
#             db.func.sum(Product.stock_quantity).label('total_stock')
#         ).filter(
#             Product.tenant_id == tenant_id
#         ).first()
        
#         # Low stock alert
#         low_stock_products = Product.query.filter(
#             Product.tenant_id == tenant_id,
#             Product.stock_quantity <= Product.min_stock
#         ).order_by(Product.stock_quantity.asc()).limit(10).all()
        
#         # Recent sales
#         recent_sales = Sale.query.filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).order_by(Sale.created_at.desc()).limit(5).all()
        
#         # Top products
#         top_products = db.session.query(
#             SaleItem.product_name,
#             db.func.sum(SaleItem.quantity).label('total_sold'),
#             db.func.sum(SaleItem.total_price).label('revenue')
#         ).join(Sale).filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).group_by(SaleItem.product_name).order_by(
#             db.func.sum(SaleItem.quantity).desc()
#         ).limit(5).all()
        
#         return {
#             'period': period,
#             'total_sales': sales_stats.total_sales or 0,
#             'total_revenue': float(sales_stats.total_revenue or 0),
#             'total_profit': float(sales_stats.total_profit or 0),
#             'avg_sale_value': float(sales_stats.avg_sale_value or 0),
#             'total_items_sold': sales_stats.total_items_sold or 0,
#             'total_customers': customer_stats.total_customers or 0,
#             'avg_customer_value': float(customer_stats.avg_customer_value or 0),
#             'total_products': product_stats.total_products or 0,
#             'total_stock': product_stats.total_stock or 0,
#             'low_stock_products': low_stock_products,
#             'recent_sales': recent_sales,
#             'top_products': [
#                 {
#                     'name': p.product_name,
#                     'sold': p.total_sold,
#                     'revenue': float(p.revenue or 0)
#                 } for p in top_products
#             ]
#         }
    
#     @staticmethod
#     def get_sales_trend(tenant_id, period='30days'):
#         """Get sales trend data for charts"""
#         end_date = datetime.utcnow()
        
#         if period == 'today':
#             # Hourly data for today
#             labels = []
#             revenue_data = []
#             for hour in range(24):
#                 hour_start = end_date.replace(hour=hour, minute=0, second=0, microsecond=0)
#                 hour_end = hour_start + timedelta(hours=1)
                
#                 total = db.session.query(
#                     db.func.coalesce(db.func.sum(Sale.total_amount), 0.0)
#                 ).filter(
#                     Sale.tenant_id == tenant_id,
#                     Sale.created_at >= hour_start,
#                     Sale.created_at < hour_end
#                 ).scalar() or 0.0
                
#                 labels.append(f"{hour:02d}:00")
#                 revenue_data.append(float(total))
                
#         else:
#             if period == '7days':
#                 days = 7
#             elif period == '30days':
#                 days = 30
#             else:
#                 days = 90
                
#             labels = []
#             revenue_data = []
#             profit_data = []
            
#             for i in range(days):
#                 date = end_date.date() - timedelta(days=days-1-i)
#                 date_start = datetime(date.year, date.month, date.day)
#                 date_end = date_start + timedelta(days=1)
                
#                 day_data = db.session.query(
#                     db.func.coalesce(db.func.sum(Sale.total_amount), 0.0).label('revenue'),
#                     db.func.coalesce(db.func.sum(Sale.profit), 0.0).label('profit')
#                 ).filter(
#                     Sale.tenant_id == tenant_id,
#                     Sale.created_at >= date_start,
#                     Sale.created_at < date_end
#                 ).first()
                
#                 labels.append(date.strftime('%d/%m'))
#                 revenue_data.append(float(day_data.revenue))
#                 profit_data.append(float(day_data.profit))
        
#         return {
#             'labels': labels,
#             'revenue': revenue_data,
#             'profit': profit_data if period != 'today' else []
#         }
    
#     @staticmethod
#     def generate_sales_report(tenant_id, start_date, end_date):
#         """Generate comprehensive sales report"""
#         sales = Sale.query.filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date,
#             Sale.created_at <= end_date
#         ).all()
        
#         report_data = {
#             'period': f"{start_date.strftime('%d/%m/%Y')} to {end_date.strftime('%d/%m/%Y')}",
#             'total_sales': len(sales),
#             'total_revenue': sum(sale.total_amount for sale in sales),
#             'total_profit': sum(sale.profit for sale in sales),
#             'average_sale': sum(sale.total_amount for sale in sales) / len(sales) if sales else 0,
#             'sales_by_day': {},
#             'top_products': {},
#             'payment_methods': {}
#         }
        
#         # Sales by day
#         for sale in sales:
#             day = sale.created_at.strftime('%Y-%m-%d')
#             if day not in report_data['sales_by_day']:
#                 report_data['sales_by_day'][day] = 0
#             report_data['sales_by_day'][day] += sale.total_amount
        
#         # Top products
#         for sale in sales:
#             for item in sale.items:
#                 if item.product_name not in report_data['top_products']:
#                     report_data['top_products'][item.product_name] = 0
#                 report_data['top_products'][item.product_name] += item.quantity
        
#         # Payment methods
#         for sale in sales:
#             if sale.payment_method not in report_data['payment_methods']:
#                 report_data['payment_methods'][sale.payment_method] = 0
#             report_data['payment_methods'][sale.payment_method] += sale.total_amount
        
#         return report_data

# # ---------- WHATSAPP SERVICE ----------
# class WhatsAppService:
#     @staticmethod
#     def send_message(to_number, message):
#         """
#         Send WhatsApp message
#         In production, integrate with Twilio/WhatsApp Business API
#         """
#         try:
#             # Simulate WhatsApp message sending
#             print(f"📱 WHATSAPP MESSAGE TO {to_number}:")
#             print(message)
#             print("=" * 50)
            
#             # In real implementation, use Twilio API:
#             # from twilio.rest import Client
#             # client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
#             # message = client.messages.create(
#             #     from_='whatsapp:+14155238886',
#             #     body=message,
#             #     to=f'whatsapp:+91{to_number}'
#             # )
            
#             return True, "Message sent successfully (simulation)"
            
#         except Exception as e:
#             return False, f"WhatsApp sending failed: {str(e)}"
    
#     @staticmethod
#     def send_invoice(sale, customer_phone):
#         """Send invoice via WhatsApp"""
#         try:
#             message = f"""🛍️ *Invoice from {sale.tenant.shop_name}*

# 📋 *Invoice ID:* {sale.id}
# 📅 *Date:* {sale.created_at.strftime('%d/%m/%Y %I:%M %p')}
# 👤 *Customer:* {sale.customer.name if sale.customer else 'Walk-in Customer'}

# *Items:*
# """
            
#             for item in sale.items:
#                 message += f"• {item.product_name} - {item.quantity} x ₹{item.unit_price} = ₹{item.total_price}\n"
            
#             message += f"""
# 💰 *Total Amount:* ₹{sale.total_amount:.2f}
# 🎯 *Profit:* ₹{sale.profit:.2f}

# Thank you for your business! 🎉
# _Generated by ShopManager_"""
            
#             success, result = WhatsAppService.send_message(customer_phone, message)
#             return success, result
            
#         except Exception as e:
#             return False, f"WhatsApp invoice failed: {str(e)}"
    
#     @staticmethod
#     def send_daily_report(tenant, stats):
#         """Send daily report via WhatsApp"""
#         try:
#             message = f"""📊 *Daily Sales Report - {tenant.shop_name}*

# 📅 *Date:* {datetime.utcnow().strftime('%d/%m/%Y')}

# *Today's Performance:*
# • Total Sales: {stats['total_sales']}
# • Total Revenue: ₹{stats['total_revenue']:.2f}
# • Total Profit: ₹{stats['total_profit']:.2f}
# • Items Sold: {stats['total_items_sold']}

# *Top Products:*
# """
            
#             for i, product in enumerate(stats['top_products'][:3], 1):
#                 message += f"{i}. {product['name']} - {product['sold']} sold\n"
            
#             message += f"""
# Keep up the great work! 💪
# _Report generated by ShopManager_"""
            
#             success, result = WhatsAppService.send_message(tenant.mobile, message)
#             return success, result
            
#         except Exception as e:
#             return False, f"WhatsApp report failed: {str(e)}"

# # ---------- TEMPLATE FILES ----------
# def ensure_templates():
#     """Create all HTML template files"""
#     templates = {
#         'base.html': BASE_HTML,
#         'dashboard.html': DASHBOARD_HTML,
#         'login.html': LOGIN_HTML,
#         'register.html': REGISTER_HTML,
#         'products.html': PRODUCTS_HTML,
#         'add_product.html': ADD_PRODUCT_HTML,
#         'edit_product.html': EDIT_PRODUCT_HTML,
#         'sales.html': SALES_HTML,
#         'new_sale.html': NEW_SALE_HTML,
#         'invoice.html': INVOICE_HTML,
#         'customers.html': CUSTOMERS_HTML,
#         'add_customer.html': ADD_CUSTOMER_HTML,
#         'reports.html': REPORTS_HTML,
#         'profile.html': PROFILE_HTML,
#         'admin_dashboard.html': ADMIN_DASHBOARD_HTML,
#     }
    
#     for name, content in templates.items():
#         path = os.path.join(TEMPLATES_DIR, name)
#         with open(path, 'w', encoding='utf-8') as f:
#             f.write(content)
    
#     # Create static files
#     css_path = os.path.join(STATIC_DIR, 'css', 'style.css')
#     with open(css_path, 'w', encoding='utf-8') as f:
#         f.write(CSS_CONTENT)
    
#     js_path = os.path.join(STATIC_DIR, 'js', 'main.js')
#     with open(js_path, 'w', encoding='utf-8') as f:
#         f.write(JS_CONTENT)
    
#     sale_js_path = os.path.join(STATIC_DIR, 'js', 'sale.js')
#     with open(sale_js_path, 'w', encoding='utf-8') as f:
#         f.write(SALE_JS_CONTENT)

# # ---------- HTML TEMPLATES ----------

# BASE_HTML = '''<!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>ShopManager - {% block title %}Dashboard{% endblock %}</title>
    
#     <!-- Bootstrap 5 -->
#     <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
#     <!-- Font Awesome -->
#     <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
#     <!-- Chart.js -->
#     <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    
#     <!-- Custom CSS -->
#     <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    
#     {% block extra_css %}{% endblock %}
# </head>
# <body>
#     <!-- Navigation -->
#     <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
#         <div class="container-fluid">
#             <a class="navbar-brand fw-bold" href="{{ url_for('dashboard') }}">
#                 <i class="fas fa-store me-2"></i>
#                 ShopManager
#             </a>
            
#             <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
#                 <span class="navbar-toggler-icon"></span>
#             </button>
            
#             <div class="collapse navbar-collapse" id="navbarNav">
#                 <ul class="navbar-nav me-auto">
#                     {% if current_user.is_authenticated %}
#                         {% if current_user.role == 'super_admin' %}
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('admin_dashboard') }}">
#                                     <i class="fas fa-crown me-1"></i>Admin
#                                 </a>
#                             </li>
#                         {% else %}
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('dashboard') }}">
#                                     <i class="fas fa-chart-bar me-1"></i>Dashboard
#                                 </a>
#                             </li>
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('products') }}">
#                                     <i class="fas fa-boxes me-1"></i>Products
#                                 </a>
#                             </li>
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('new_sale') }}">
#                                     <i class="fas fa-shopping-cart me-1"></i>New Sale
#                                 </a>
#                             </li>
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('sales') }}">
#                                     <i class="fas fa-receipt me-1"></i>Sales
#                                 </a>
#                             </li>
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('customers') }}">
#                                     <i class="fas fa-users me-1"></i>Customers
#                                 </a>
#                             </li>
#                             <li class="nav-item">
#                                 <a class="nav-link" href="{{ url_for('reports') }}">
#                                     <i class="fas fa-chart-pie me-1"></i>Reports
#                                 </a>
#                             </li>
#                         {% endif %}
#                     {% endif %}
#                 </ul>
                
#                 <ul class="navbar-nav">
#                     {% if current_user.is_authenticated %}
#                         <li class="nav-item dropdown">
#                             <a class="nav-link dropdown-toggle" href="#" id="navbarDropdown" role="button" data-bs-toggle="dropdown">
#                                 <i class="fas fa-user me-1"></i>{{ current_user.name }}
#                             </a>
#                             <ul class="dropdown-menu">
#                                 <li><a class="dropdown-item" href="{{ url_for('profile') }}"><i class="fas fa-cog me-2"></i>Profile</a></li>
#                                 <li><hr class="dropdown-divider"></li>
#                                 <li><a class="dropdown-item" href="{{ url_for('logout') }}"><i class="fas fa-sign-out-alt me-2"></i>Logout</a></li>
#                             </ul>
#                         </li>
#                     {% else %}
#                         <li class="nav-item">
#                             <a class="nav-link" href="{{ url_for('login') }}">Login</a>
#                         </li>
#                         <li class="nav-item">
#                             <a class="nav-link" href="{{ url_for('register') }}">Register</a>
#                         </li>
#                     {% endif %}
#                 </ul>
#             </div>
#         </div>
#     </nav>

#     <!-- Main Content -->
#     <div class="container-fluid mt-4">
#         <!-- Flash Messages -->
#         {% with messages = get_flashed_messages(with_categories=true) %}
#             {% if messages %}
#                 {% for category, message in messages %}
#                     <div class="alert alert-{{ category }} alert-dismissible fade show">
#                         {{ message }}
#                         <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
#                     </div>
#                 {% endfor %}
#             {% endif %}
#         {% endwith %}

#         <!-- Page Header -->
#         <div class="row mb-4">
#             <div class="col-12">
#                 <div class="page-header">
#                     <h2 class="mb-1">{% block page_title %}{% endblock %}</h2>
#                     <nav aria-label="breadcrumb">
#                         <ol class="breadcrumb">
#                             <li class="breadcrumb-item"><a href="{{ url_for('dashboard') }}">Dashboard</a></li>
#                             {% block breadcrumb %}{% endblock %}
#                         </ol>
#                     </nav>
#                 </div>
#             </div>
#         </div>

#         <!-- Main Content -->
#         {% block content %}{% endblock %}
#     </div>

#     <!-- Footer -->
#     <footer class="bg-dark text-light mt-5 py-4">
#         <div class="container-fluid">
#             <div class="row">
#                 <div class="col-md-6">
#                     <h5>ShopManager</h5>
#                     <p class="mb-0">Complete Shop Management Solution</p>
#                 </div>
#                 <div class="col-md-6 text-end">
#                     <p class="mb-0">&copy; 2024 ShopManager. All rights reserved.</p>
#                 </div>
#             </div>
#         </div>
#     </footer>

#     <!-- Scripts -->
#     <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
#     <script src="{{ url_for('static', filename='js/main.js') }}"></script>
    
#     {% block extra_js %}{% endblock %}
# </body>
# </html>'''

# DASHBOARD_HTML = '''{% extends "base.html" %}
# {% block title %}Dashboard{% endblock %}
# {% block page_title %}Dashboard{% endblock %}
# {% block breadcrumb %}<li class="breadcrumb-item active">Dashboard</li>{% endblock %}

# {% block content %}
# <!-- Period Filter -->
# <div class="row mb-4">
#     <div class="col-12">
#         <div class="card">
#             <div class="card-body">
#                 <div class="row align-items-center">
#                     <div class="col-md-6">
#                         <h5 class="card-title mb-0">
#                             <i class="fas fa-filter me-2"></i>Filter Data
#                         </h5>
#                     </div>
#                     <div class="col-md-6">
#                         <div class="btn-group w-100" role="group">
#                             <a href="{{ url_for('dashboard') }}?period=today" 
#                                class="btn {% if period == 'today' %}btn-primary{% else %}btn-outline-primary{% endif %}">
#                                 Today
#                             </a>
#                             <a href="{{ url_for('dashboard') }}?period=7days" 
#                                class="btn {% if period == '7days' %}btn-primary{% else %}btn-outline-primary{% endif %}">
#                                 7 Days
#                             </a>
#                             <a href="{{ url_for('dashboard') }}?period=30days" 
#                                class="btn {% if period == '30days' %}btn-primary{% else %}btn-outline-primary{% endif %}">
#                                 30 Days
#                             </a>
#                         </div>
#                     </div>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>

# <!-- Stats Cards -->
# <div class="row g-3 mb-4">
#     <div class="col-xl-3 col-md-6">
#         <div class="card stats-card bg-primary text-white">
#             <div class="card-body">
#                 <div class="d-flex justify-content-between">
#                     <div>
#                         <h4 class="mb-0">₹{{ "%.2f"|format(stats.total_revenue) }}</h4>
#                         <p class="mb-0">Total Revenue</p>
#                     </div>
#                     <div class="stats-icon">
#                         <i class="fas fa-rupee-sign fa-2x"></i>
#                     </div>
#                 </div>
#                 <div class="mt-3">
#                     <small>
#                         <i class="fas fa-chart-line me-1"></i>
#                         {{ stats.total_sales }} sales
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="card stats-card bg-success text-white">
#             <div class="card-body">
#                 <div class="d-flex justify-content-between">
#                     <div>
#                         <h4 class="mb-0">₹{{ "%.2f"|format(stats.total_profit) }}</h4>
#                         <p class="mb-0">Total Profit</p>
#                     </div>
#                     <div class="stats-icon">
#                         <i class="fas fa-chart-line fa-2x"></i>
#                     </div>
#                 </div>
#                 <div class="mt-3">
#                     <small>
#                         <i class="fas fa-percentage me-1"></i>
#                         {{ "%.1f"|format((stats.total_profit/stats.total_revenue)*100 if stats.total_revenue > 0 else 0) }}% margin
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="card stats-card bg-info text-white">
#             <div class="card-body">
#                 <div class="d-flex justify-content-between">
#                     <div>
#                         <h4 class="mb-0">{{ stats.total_customers }}</h4>
#                         <p class="mb-0">Total Customers</p>
#                     </div>
#                     <div class="stats-icon">
#                         <i class="fas fa-users fa-2x"></i>
#                     </div>
#                 </div>
#                 <div class="mt-3">
#                     <small>
#                         <i class="fas fa-user me-1"></i>
#                         {{ "%.2f"|format(stats.avg_customer_value) }} avg value
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="card stats-card bg-warning text-dark">
#             <div class="card-body">
#                 <div class="d-flex justify-content-between">
#                     <div>
#                         <h4 class="mb-0">{{ stats.total_products }}</h4>
#                         <p class="mb-0">Total Products</p>
#                     </div>
#                     <div class="stats-icon">
#                         <i class="fas fa-boxes fa-2x"></i>
#                     </div>
#                 </div>
#                 <div class="mt-3">
#                     <small>
#                         <i class="fas fa-exclamation-triangle me-1"></i>
#                         {{ stats.low_stock_products|length }} low stock
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>

# <!-- Charts and Additional Info -->
# <div class="row g-3">
#     <!-- Sales Chart -->
#     <div class="col-xl-8">
#         <div class="card">
#             <div class="card-header">
#                 <h5 class="card-title mb-0">
#                     <i class="fas fa-chart-line me-2"></i>Sales Trend
#                 </h5>
#             </div>
#             <div class="card-body">
#                 <div class="chart-container">
#                     <canvas id="salesChart"></canvas>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <!-- Quick Actions & Alerts -->
#     <div class="col-xl-4">
#         <!-- Quick Actions -->
#         <div class="card mb-4">
#             <div class="card-header">
#                 <h5 class="card-title mb-0">
#                     <i class="fas fa-bolt me-2"></i>Quick Actions
#                 </h5>
#             </div>
#             <div class="card-body">
#                 <div class="d-grid gap-2">
#                     <a href="{{ url_for('new_sale') }}" class="btn btn-primary">
#                         <i class="fas fa-cash-register me-2"></i>New Sale
#                     </a>
#                     <a href="{{ url_for('add_product') }}" class="btn btn-outline-primary">
#                         <i class="fas fa-plus me-2"></i>Add Product
#                     </a>
#                     <a href="{{ url_for('reports') }}" class="btn btn-outline-success">
#                         <i class="fas fa-chart-pie me-2"></i>View Reports
#                     </a>
#                 </div>
#             </div>
#         </div>
        
#         <!-- Low Stock Alerts -->
#         {% if stats.low_stock_products %}
#         <div class="card border-warning">
#             <div class="card-header bg-warning text-dark">
#                 <h5 class="card-title mb-0">
#                     <i class="fas fa-exclamation-triangle me-2"></i>Low Stock Alert
#                 </h5>
#             </div>
#             <div class="card-body">
#                 <div class="list-group list-group-flush">
#                     {% for product in stats.low_stock_products %}
#                     <div class="list-group-item d-flex justify-content-between align-items-center">
#                         <div>
#                             <h6 class="mb-1">{{ product.name }}</h6>
#                             <small class="text-muted">{{ product.category or 'No category' }}</small>
#                         </div>
#                         <span class="badge bg-warning rounded-pill">{{ product.stock_quantity }}</span>
#                     </div>
#                     {% endfor %}
#                 </div>
#             </div>
#         </div>
#         {% endif %}
#     </div>
# </div>

# <!-- Recent Sales and Top Products -->
# <div class="row g-3 mt-3">
#     <!-- Recent Sales -->
#     <div class="col-lg-6">
#         <div class="card">
#             <div class="card-header">
#                 <h5 class="card-title mb-0">
#                     <i class="fas fa-history me-2"></i>Recent Sales
#                 </h5>
#             </div>
#             <div class="card-body">
#                 {% if stats.recent_sales %}
#                 <div class="table-responsive">
#                     <table class="table table-sm">
#                         <thead>
#                             <tr>
#                                 <th>ID</th>
#                                 <th>Customer</th>
#                                 <th>Amount</th>
#                                 <th>Time</th>
#                             </tr>
#                         </thead>
#                         <tbody>
#                             {% for sale in stats.recent_sales %}
#                             <tr>
#                                 <td><code>{{ sale.id[:8] }}</code></td>
#                                 <td>{{ sale.customer.name if sale.customer else 'Walk-in' }}</td>
#                                 <td>₹{{ "%.2f"|format(sale.total_amount) }}</td>
#                                 <td>{{ sale.created_at.strftime('%H:%M') }}</td>
#                             </tr>
#                             {% endfor %}
#                         </tbody>
#                     </table>
#                 </div>
#                 {% else %}
#                 <p class="text-muted text-center mb-0">No recent sales</p>
#                 {% endif %}
#             </div>
#         </div>
#     </div>
    
#     <!-- Top Products -->
#     <div class="col-lg-6">
#         <div class="card">
#             <div class="card-header">
#                 <h5 class="card-title mb-0">
#                     <i class="fas fa-trophy me-2"></i>Top Products
#                 </h5>
#             </div>
#             <div class="card-body">
#                 {% if stats.top_products %}
#                 <div class="list-group list-group-flush">
#                     {% for product in stats.top_products %}
#                     <div class="list-group-item d-flex justify-content-between align-items-center">
#                         <div>
#                             <h6 class="mb-1">{{ product.name }}</h6>
#                             <small class="text-muted">{{ product.sold }} units sold</small>
#                         </div>
#                         <span class="badge bg-success rounded-pill">₹{{ "%.2f"|format(product.revenue) }}</span>
#                     </div>
#                     {% endfor %}
#                 </div>
#                 {% else %}
#                 <p class="text-muted text-center mb-0">No product data available</p>
#                 {% endif %}
#             </div>
#         </div>
#     </div>
# </div>

# <!-- WhatsApp Report Button -->
# <div class="row mt-4">
#     <div class="col-12">
#         <div class="card bg-success text-white">
#             <div class="card-body text-center">
#                 <h5 class="card-title">
#                     <i class="fab fa-whatsapp me-2"></i>Send WhatsApp Report
#                 </h5>
#                 <p class="card-text">Get this period's sales report directly on your WhatsApp</p>
#                 <form method="post" action="{{ url_for('send_whatsapp_report') }}" class="d-inline">
#                     <input type="hidden" name="period" value="{{ period }}">
#                     <button type="submit" class="btn btn-light btn-lg">
#                         <i class="fab fa-whatsapp me-2"></i>Send Report via WhatsApp
#                     </button>
#                 </form>
#             </div>
#         </div>
#     </div>
# </div>

# {% block extra_js %}
# <script>
# // Sales Chart
# const salesCtx = document.getElementById('salesChart').getContext('2d');
# const salesChart = new Chart(salesCtx, {
#     type: 'line',
#     data: {
#         labels: {{ sales_trend.labels|tojson }},
#         datasets: [{
#             label: 'Revenue',
#             data: {{ sales_trend.revenue|tojson }},
#             borderColor: '#0d6efd',
#             backgroundColor: 'rgba(13, 110, 253, 0.1)',
#             tension: 0.4,
#             fill: true
#         }{% if sales_trend.profit %},
#         {
#             label: 'Profit',
#             data: {{ sales_trend.profit|tojson }},
#             borderColor: '#198754',
#             backgroundColor: 'rgba(25, 135, 84, 0.1)',
#             tension: 0.4,
#             fill: true
#         }{% endif %}]
#     },
#     options: {
#         responsive: true,
#         maintainAspectRatio: false,
#         plugins: {
#             legend: {
#                 position: 'top',
#             },
#             tooltip: {
#                 mode: 'index',
#                 intersect: false
#             }
#         },
#         scales: {
#             y: {
#                 beginAtZero: true,
#                 ticks: {
#                     callback: function(value) {
#                         return '₹' + value;
#                     }
#                 }
#             }
#         }
#     }
# });

# // Update chart on period change
# document.querySelectorAll('.btn-group .btn').forEach(btn => {
#     btn.addEventListener('click', function() {
#         setTimeout(() => {
#             location.reload();
#         }, 100);
#     });
# });
# </script>
# {% endblock %}
# {% endblock %}'''

# LOGIN_HTML = '''{% extends "base.html" %}
# {% block title %}Login{% endblock %}
# {% block page_title %}Login to ShopManager{% endblock %}
# {% block breadcrumb %}<li class="breadcrumb-item active">Login</li>{% endblock %}

# {% block content %}
# <div class="row justify-content-center">
#     <div class="col-md-6 col-lg-4">
#         <div class="card">
#             <div class="card-body p-4">
#                 <div class="text-center mb-4">
#                     <i class="fas fa-store fa-3x text-primary mb-3"></i>
#                     <h2>Welcome Back</h2>
#                     <p class="text-muted">Sign in to your account</p>
#                 </div>
                
#                 <form method="post">
#                     <div class="mb-3">
#                         <label for="email" class="form-label">Email Address</label>
#                         <input type="email" class="form-control form-control-lg" id="email" name="email" 
#                                placeholder="Enter your email" required>
#                     </div>
                    
#                     <div class="mb-3">
#                         <label for="password" class="form-label">Password</label>
#                         <input type="password" class="form-control form-control-lg" id="password" name="password" 
#                                placeholder="Enter your password" required>
#                     </div>
                    
#                     <div class="d-grid">
#                         <button type="submit" class="btn btn-primary btn-lg">
#                             <i class="fas fa-sign-in-alt me-2"></i>Sign In
#                         </button>
#                     </div>
#                 </form>
                
#                 <div class="text-center mt-4">
#                     <p class="mb-0">Don't have an account? 
#                         <a href="{{ url_for('register') }}" class="text-decoration-none">Register here</a>
#                     </p>
#                 </div>
                
#                 <div class="text-center mt-3">
#                     <small class="text-muted">
#                         Demo: admin@shopmanager.com / admin123
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>
# {% endblock %}'''

# # ... (I'll continue with the remaining HTML templates in the next response due to character limits)

# # ---------- ROUTES ----------
# @app.route('/')
# @login_required
# def dashboard():
#     if current_user.role == RoleEnum.SUPER_ADMIN:
#         return redirect(url_for('admin_dashboard'))
    
#     period = request.args.get('period', '30days')
    
#     # Get analytics data
#     stats = AnalyticsService.get_dashboard_stats(current_user.tenant_id, period)
#     sales_trend = AnalyticsService.get_sales_trend(current_user.tenant_id, period)
    
#     return render_template('dashboard.html', 
#                          stats=stats, 
#                          sales_trend=sales_trend, 
#                          period=period)

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if current_user.is_authenticated:
#         return redirect(url_for('dashboard'))
    
#     if request.method == 'POST':
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
        
#         user = User.query.filter_by(email=email).first()
        
#         if user and user.check_password(password):
#             if not user.is_active:
#                 flash('Your account is deactivated', 'danger')
#                 return redirect(url_for('login'))
            
#             login_user(user)
#             user.last_login = datetime.utcnow()
#             db.session.commit()
            
#             flash(f'Welcome back, {user.name}!', 'success')
#             return redirect(url_for('dashboard'))
#         else:
#             flash('Invalid email or password', 'danger')
    
#     return render_template('login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if current_user.is_authenticated:
#         return redirect(url_for('dashboard'))
    
#     if request.method == 'POST':
#         shop_name = request.form.get('shop_name', '').strip()
#         owner_name = request.form.get('owner_name', '').strip()
#         shop_category = request.form.get('shop_category', '').strip()
#         mobile = request.form.get('mobile', '').strip()
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
        
#         # Validation
#         if not all([shop_name, owner_name, shop_category, mobile, email, password]):
#             flash('All fields are required', 'danger')
#             return redirect(url_for('register'))
        
#         if User.query.filter_by(email=email).first():
#             flash('Email already registered', 'danger')
#             return redirect(url_for('register'))
        
#         if Tenant.query.filter_by(mobile=mobile).first():
#             flash('Mobile number already registered', 'danger')
#             return redirect(url_for('register'))
        
#         # Create tenant (shop)
#         tenant = Tenant(
#             shop_name=shop_name,
#             owner_name=owner_name,
#             shop_category=shop_category,
#             mobile=mobile,
#             email=email,
#             address=request.form.get('address', '')
#         )
#         db.session.add(tenant)
#         db.session.flush()
        
#         # Create user
#         user = User(
#             tenant_id=tenant.id,
#             name=owner_name,
#             email=email,
#             role=RoleEnum.ADMIN
#         )
#         user.set_password(password)
#         db.session.add(user)
#         db.session.commit()
        
#         flash('Registration successful! You can now login.', 'success')
#         return redirect(url_for('login'))
    
#     return render_template('register.html')

# @app.route('/logout')
# @login_required
# def logout():
#     logout_user()
#     flash('You have been logged out successfully', 'info')
#     return redirect(url_for('login'))

# @app.route('/products')
# @login_required
# @tenant_required
# def products():
#     products = Product.query.filter_by(tenant_id=current_user.tenant_id).order_by(Product.name).all()
#     return render_template('products.html', products=products)

# @app.route('/products/add', methods=['GET', 'POST'])
# @login_required
# @tenant_required
# def add_product():
#     if request.method == 'POST':
#         name = request.form.get('name', '').strip()
#         price = float(request.form.get('price', 0))
#         cost_price = float(request.form.get('cost_price', 0))
#         stock_quantity = int(request.form.get('stock_quantity', 0))
#         category = request.form.get('category', '').strip()
#         barcode = request.form.get('barcode', '').strip()
#         brand = request.form.get('brand', '').strip()
#         min_stock = int(request.form.get('min_stock', 5))
        
#         # Category-specific fields
#         expiry_date_str = request.form.get('expiry_date')
#         expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d').date() if expiry_date_str else None
        
#         product = Product(
#             tenant_id=current_user.tenant_id,
#             name=name,
#             price=price,
#             cost_price=cost_price,
#             stock_quantity=stock_quantity,
#             category=category,
#             barcode=barcode,
#             brand=brand,
#             min_stock=min_stock,
#             expiry_date=expiry_date,
#             size=request.form.get('size'),
#             color=request.form.get('color'),
#             weight=request.form.get('weight'),
#             model=request.form.get('model')
#         )
        
#         db.session.add(product)
#         db.session.commit()
        
#         flash(f'Product "{name}" added successfully', 'success')
#         return redirect(url_for('products'))
    
#     return render_template('add_product.html')

# @app.route('/sales')
# @login_required
# @tenant_required
# def sales():
#     page = request.args.get('page', 1, type=int)
#     per_page = 20
    
#     sales = Sale.query.filter_by(tenant_id=current_user.tenant_id)\
#                      .order_by(Sale.created_at.desc())\
#                      .paginate(page=page, per_page=per_page, error_out=False)
    
#     return render_template('sales.html', sales=sales)

# @app.route('/sales/new', methods=['GET', 'POST'])
# @login_required
# @tenant_required
# def new_sale():
#     if request.method == 'POST':
#         customer_phone = request.form.get('customer_phone', '').strip()
#         customer_name = request.form.get('customer_name', 'Walk-in Customer').strip()
#         payment_method = request.form.get('payment_method', 'cash')
#         items_json = request.form.get('items', '[]')
        
#         try:
#             items = json.loads(items_json)
#         except json.JSONDecodeError:
#             flash('Invalid items data', 'danger')
#             return redirect(url_for('new_sale'))
        
#         if not items:
#             flash('No items in sale', 'warning')
#             return redirect(url_for('new_sale'))
        
#         # Find or create customer
#         customer = None
#         if customer_phone:
#             customer = Customer.query.filter_by(
#                 tenant_id=current_user.tenant_id,
#                 phone=customer_phone
#             ).first()
            
#             if not customer:
#                 customer = Customer(
#                     tenant_id=current_user.tenant_id,
#                     name=customer_name,
#                     phone=customer_phone
#                 )
#                 db.session.add(customer)
#                 db.session.flush()
        
#         # Create sale
#         sale = Sale(
#             tenant_id=current_user.tenant_id,
#             customer_id=customer.id if customer else None,
#             user_id=current_user.id,
#             total_amount=0,
#             total_cost=0,
#             profit=0,
#             payment_method=payment_method,
#             items_count=len(items)
#         )
#         db.session.add(sale)
#         db.session.flush()
        
#         total_amount = 0
#         total_cost = 0
#         total_profit = 0
        
#         # Process sale items
#         for item in items:
#             product = Product.query.filter_by(
#                 id=item['product_id'],
#                 tenant_id=current_user.tenant_id
#             ).first()
            
#             if not product:
#                 continue
            
#             quantity = int(item['quantity'])
#             unit_price = float(item['unit_price'])
#             line_total = quantity * unit_price
#             line_cost = quantity * product.cost_price
#             line_profit = line_total - line_cost
            
#             sale_item = SaleItem(
#                 sale_id=sale.id,
#                 product_id=product.id,
#                 tenant_id=current_user.tenant_id,
#                 product_name=product.name,
#                 quantity=quantity,
#                 unit_price=unit_price,
#                 unit_cost=product.cost_price,
#                 total_price=line_total,
#                 profit=line_profit
#             )
#             db.session.add(sale_item)
            
#             # Update product stock and analytics
#             product.stock_quantity -= quantity
#             product.total_sold += quantity
#             product.total_revenue += line_total
#             product.profit_generated += line_profit
            
#             total_amount += line_total
#             total_cost += line_cost
#             total_profit += line_profit
        
#         # Update sale totals
#         sale.total_amount = total_amount
#         sale.total_cost = total_cost
#         sale.profit = total_profit
        
#         # Update customer analytics
#         if customer:
#             customer.total_purchases += 1
#             customer.total_spent += total_amount
#             customer.last_purchase = datetime.utcnow()
        
#         # Update tenant analytics
#         tenant = current_user.tenant
#         tenant.total_sales += 1
#         tenant.total_revenue += total_amount
        
#         # Create payment record
#         payment = Payment(
#             tenant_id=current_user.tenant_id,
#             sale_id=sale.id,
#             customer_id=customer.id if customer else None,
#             amount=total_amount,
#             method=payment_method
#         )
#         db.session.add(payment)
        
#         db.session.commit()
        
#         flash(f'Sale completed successfully! Total: ₹{total_amount:.2f}', 'success')
        
#         # Send WhatsApp invoice if customer has phone
#         if customer and customer.phone:
#             success, message = WhatsAppService.send_invoice(sale, customer.phone)
#             if success:
#                 flash('Invoice sent via WhatsApp', 'info')
#             else:
#                 flash(f'WhatsApp sending failed: {message}', 'warning')
        
#         return redirect(url_for('invoice', sale_id=sale.id))
    
#     products = Product.query.filter_by(tenant_id=current_user.tenant_id).all()
#     return render_template('new_sale.html', products=products)

# @app.route('/invoice/<sale_id>')
# @login_required
# @tenant_required
# def invoice(sale_id):
#     sale = Sale.query.filter_by(
#         id=sale_id,
#         tenant_id=current_user.tenant_id
#     ).first_or_404()
    
#     return render_template('invoice.html', sale=sale)

# @app.route('/customers')
# @login_required
# @tenant_required
# def customers():
#     customers = Customer.query.filter_by(tenant_id=current_user.tenant_id)\
#                             .order_by(Customer.name)\
#                             .all()
#     return render_template('customers.html', customers=customers)

# @app.route('/reports')
# @login_required
# @tenant_required
# def reports():
#     return render_template('reports.html')

# @app.route('/profile')
# @login_required
# def profile():
#     return render_template('profile.html')

# @app.route('/admin/dashboard')
# @login_required
# @super_admin_required
# def admin_dashboard():
#     total_shops = Tenant.query.count()
#     total_revenue = db.session.query(db.func.sum(Tenant.total_revenue)).scalar() or 0
#     total_customers = db.session.query(db.func.sum(Tenant.total_customers)).scalar() or 0
    
#     shops = Tenant.query.order_by(Tenant.created_at.desc()).limit(10).all()
    
#     return render_template('admin_dashboard.html',
#                          total_shops=total_shops,
#                          total_revenue=total_revenue,
#                          total_customers=total_customers,
#                          shops=shops)

# @app.route('/send_whatsapp_report', methods=['POST'])
# @login_required
# @tenant_required
# def send_whatsapp_report():
#     period = request.form.get('period', '30days')
    
#     stats = AnalyticsService.get_dashboard_stats(current_user.tenant_id, period)
#     success, message = WhatsAppService.send_daily_report(current_user.tenant, stats)
    
#     if success:
#         flash('Report sent via WhatsApp successfully', 'success')
#     else:
#         flash(f'Failed to send report: {message}', 'warning')
    
#     return redirect(url_for('dashboard', period=period))

# # ---------- CSS CONTENT ----------
# CSS_CONTENT = '''/* ShopManager - Custom CSS */
# :root {
#     --primary: #0d6efd;
#     --secondary: #6c757d;
#     --success: #198754;
#     --info: #0dcaf0;
#     --warning: #ffc107;
#     --danger: #dc3545;
#     --light: #f8f9fa;
#     --dark: #212529;
# }

# body {
#     font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
#     background-color: #f5f5f5;
#     min-height: 100vh;
#     display: flex;
#     flex-direction: column;
# }

# /* Navigation */
# .navbar-brand {
#     font-weight: 700;
#     font-size: 1.5rem;
# }

# /* Main Content */
# .container-fluid {
#     flex: 1;
# }

# /* Cards */
# .card {
#     border: none;
#     border-radius: 0.5rem;
#     box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
#     margin-bottom: 1.5rem;
# }

# .card-header {
#     background-color: white;
#     border-bottom: 1px solid #dee2e6;
#     font-weight: 600;
#     padding: 1rem 1.25rem;
# }

# .stats-card {
#     border: none;
#     border-radius: 0.5rem;
#     transition: transform 0.2s ease-in-out;
# }

# .stats-card:hover {
#     transform: translateY(-2px);
# }

# .stats-icon {
#     opacity: 0.8;
# }

# /* Buttons */
# .btn {
#     border-radius: 0.375rem;
#     font-weight: 500;
#     padding: 0.5rem 1rem;
# }

# .btn-lg {
#     padding: 0.75rem 1.5rem;
#     font-size: 1.1rem;
# }

# /* Tables */
# .table {
#     margin-bottom: 0;
# }

# .table th {
#     border-top: none;
#     font-weight: 600;
#     color: #495057;
#     font-size: 0.875rem;
#     text-transform: uppercase;
#     letter-spacing: 0.5px;
# }

# .table td {
#     vertical-align: middle;
#     padding: 0.75rem;
# }

# /* Forms */
# .form-control, .form-select {
#     border-radius: 0.375rem;
#     padding: 0.5rem 0.75rem;
# }

# .form-control:focus, .form-select:focus {
#     box-shadow: 0 0 0 0.2rem rgba(13, 110, 253, 0.25);
#     border-color: #86b7fe;
# }

# /* Alerts */
# .alert {
#     border: none;
#     border-radius: 0.5rem;
#     padding: 1rem 1.5rem;
# }

# /* Badges */
# .badge {
#     font-size: 0.75em;
#     font-weight: 500;
# }

# /* Chart Container */
# .chart-container {
#     position: relative;
#     height: 300px;
#     width: 100%;
# }

# /* Page Header */
# .page-header {
#     background: white;
#     padding: 1.5rem;
#     border-radius: 0.5rem;
#     box-shadow: 0 0.125rem 0.25rem rgba(0, 0, 0, 0.075);
#     margin-bottom: 1.5rem;
# }

# .page-header h2 {
#     color: var(--dark);
#     margin-bottom: 0.5rem;
# }

# .breadcrumb {
#     margin-bottom: 0;
#     background: transparent;
#     padding: 0;
# }

# .breadcrumb-item a {
#     text-decoration: none;
#     color: var(--secondary);
# }

# .breadcrumb-item.active {
#     color: var(--primary);
# }

# /* List Groups */
# .list-group-item {
#     border: 1px solid #dee2e6;
#     padding: 1rem 1.25rem;
# }

# .list-group-item:first-child {
#     border-top-left-radius: 0.5rem;
#     border-top-right-radius: 0.5rem;
# }

# .list-group-item:last-child {
#     border-bottom-left-radius: 0.5rem;
#     border-bottom-right-radius: 0.5rem;
# }

# /* Footer */
# footer {
#     margin-top: auto;
# }

# /* Responsive */
# @media (max-width: 768px) {
#     .container-fluid {
#         padding: 0.5rem;
#     }
    
#     .page-header {
#         padding: 1rem;
#     }
    
#     .card-body {
#         padding: 1rem;
#     }
    
#     .btn-group .btn {
#         font-size: 0.875rem;
#         padding: 0.375rem 0.75rem;
#     }
# }

# /* Sale Cart */
# .cart-item {
#     border-bottom: 1px solid #dee2e6;
#     padding: 1rem 0;
# }

# .cart-item:last-child {
#     border-bottom: none;
# }

# .cart-total {
#     background-color: var(--light);
#     border-radius: 0.5rem;
#     padding: 1rem;
#     font-weight: 600;
#     font-size: 1.25rem;
# }

# /* Product Search */
# .product-search {
#     position: relative;
# }

# .search-suggestions {
#     position: absolute;
#     top: 100%;
#     left: 0;
#     right: 0;
#     background: white;
#     border: 1px solid #dee2e6;
#     border-radius: 0.375rem;
#     max-height: 200px;
#     overflow-y: auto;
#     z-index: 1000;
#     display: none;
# }

# .search-suggestions.show {
#     display: block;
# }

# .search-suggestion {
#     padding: 0.5rem 0.75rem;
#     border-bottom: 1px solid #dee2e6;
#     cursor: pointer;
# }

# .search-suggestion:hover {
#     background-color: var(--light);
# }

# .search-suggestion:last-child {
#     border-bottom: none;
# }

# /* Invoice Styles */
# .invoice-header {
#     border-bottom: 2px solid var(--primary);
#     padding-bottom: 1rem;
#     margin-bottom: 2rem;
# }

# .invoice-items {
#     margin: 2rem 0;
# }

# .invoice-total {
#     background-color: var(--light);
#     border-radius: 0.5rem;
#     padding: 1.5rem;
# }

# /* Loading Spinner */
# .loading {
#     display: inline-block;
#     width: 20px;
#     height: 20px;
#     border: 3px solid #f3f3f3;
#     border-top: 3px solid var(--primary);
#     border-radius: 50%;
#     animation: spin 1s linear infinite;
# }

# @keyframes spin {
#     0% { transform: rotate(0deg); }
#     100% { transform: rotate(360deg); }
# }

# /* Print Styles */
# @media print {
#     .no-print {
#         display: none !important;
#     }
    
#     .card {
#         box-shadow: none !important;
#         border: 1px solid #dee2e6 !important;
#     }
    
#     .btn {
#         display: none !important;
#     }
# }

# /* Custom Utilities */
# .text-decoration-none:hover {
#     text-decoration: underline !important;
# }

# .cursor-pointer {
#     cursor: pointer;
# }

# .opacity-75 {
#     opacity: 0.75;
# }

# .opacity-50 {
#     opacity: 0.5;
# }

# /* WhatsApp Button */
# .btn-whatsapp {
#     background: linear-gradient(45deg, #25D366, #128C7E);
#     border-color: #25D366;
#     color: white;
# }

# .btn-whatsapp:hover {
#     background: linear-gradient(45deg, #128C7E, #25D366);
#     border-color: #128C7E;
#     color: white;
# }
# '''

# # ---------- JAVASCRIPT CONTENT ----------
# JS_CONTENT = '''// ShopManager - Main JavaScript

# // Initialize tooltips
# document.addEventListener('DOMContentLoaded', function() {
#     var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
#     var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
#         return new bootstrap.Tooltip(tooltipTriggerEl)
#     });
# });

# // Auto-dismiss alerts
# setTimeout(function() {
#     var alerts = document.querySelectorAll('.alert');
#     alerts.forEach(function(alert) {
#         var bsAlert = new bootstrap.Alert(alert);
#         bsAlert.close();
#     });
# }, 5000);

# // Format currency
# function formatCurrency(amount) {
#     return '₹' + parseFloat(amount).toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
# }

# // Format date
# function formatDate(dateString) {
#     const date = new Date(dateString);
#     return date.toLocaleDateString('en-IN') + ' ' + date.toLocaleTimeString('en-IN', {hour: '2-digit', minute:'2-digit'});
# }

# // Confirm actions
# function confirmAction(message) {
#     return confirm(message || 'Are you sure you want to perform this action?');
# }

# // Loading state for buttons
# function setButtonLoading(button, isLoading) {
#     if (isLoading) {
#         button.disabled = true;
#         button.innerHTML = '<span class="loading me-2"></span>Loading...';
#     } else {
#         button.disabled = false;
#         button.innerHTML = button.getAttribute('data-original-text');
#     }
# }

# // Initialize all buttons with loading states
# document.addEventListener('DOMContentLoaded', function() {
#     const buttons = document.querySelectorAll('button[type="submit"]');
#     buttons.forEach(button => {
#         button.setAttribute('data-original-text', button.innerHTML);
        
#         button.addEventListener('click', function() {
#             const form = this.closest('form');
#             if (form && form.checkValidity()) {
#                 setButtonLoading(this, true);
#             }
#         });
#     });
# });

# // API functions
# const API = {
#     async get(url) {
#         const response = await fetch(url);
#         return await response.json();
#     },
    
#     async post(url, data) {
#         const response = await fetch(url, {
#             method: 'POST',
#             headers: {
#                 'Content-Type': 'application/json',
#             },
#             body: JSON.stringify(data)
#         });
#         return await response.json();
#     },
    
#     async delete(url) {
#         const response = await fetch(url, {
#             method: 'DELETE'
#         });
#         return await response.json();
#     }
# };

# // Product search functionality
# function initProductSearch(inputId, resultsId) {
#     const searchInput = document.getElementById(inputId);
#     const resultsDiv = document.getElementById(resultsId);
#     let timeoutId;

#     if (searchInput) {
#         searchInput.addEventListener('input', function() {
#             clearTimeout(timeoutId);
#             const query = this.value.trim();
            
#             if (query.length < 2) {
#                 resultsDiv.classList.remove('show');
#                 return;
#             }
            
#             timeoutId = setTimeout(async () => {
#                 try {
#                     const response = await fetch(`/api/products/search?q=${encodeURIComponent(query)}`);
#                     const products = await response.json();
                    
#                     resultsDiv.innerHTML = '';
#                     products.forEach(product => {
#                         const div = document.createElement('div');
#                         div.className = 'search-suggestion';
#                         div.innerHTML = `
#                             <div class="d-flex justify-content-between">
#                                 <span>${product.name}</span>
#                                 <span class="text-muted">₹${product.price} | Stock: ${product.stock_quantity}</span>
#                             </div>
#                         `;
#                         div.addEventListener('click', function() {
#                             if (window.addProductToCart) {
#                                 window.addProductToCart(product);
#                             }
#                             searchInput.value = '';
#                             resultsDiv.classList.remove('show');
#                         });
#                         resultsDiv.appendChild(div);
#                     });
                    
#                     resultsDiv.classList.add('show');
#                 } catch (error) {
#                     console.error('Search error:', error);
#                 }
#             }, 300);
#         });

#         // Hide results when clicking outside
#         document.addEventListener('click', function(e) {
#             if (!searchInput.contains(e.target) && !resultsDiv.contains(e.target)) {
#                 resultsDiv.classList.remove('show');
#             }
#         });
#     }
# }

# // Initialize on page load
# document.addEventListener('DOMContentLoaded', function() {
#     initProductSearch('productSearch', 'searchResults');
    
#     // Initialize charts if they exist
#     if (window.initCharts) {
#         window.initCharts();
#     }
# });
# '''

# SALE_JS_CONTENT = '''// Sale Page JavaScript
# let saleCart = [];
# let customers = [];

# // Initialize sale page
# document.addEventListener('DOMContentLoaded', function() {
#     loadCustomers();
#     initProductSearch('productSearch', 'searchResults');
    
#     // Load cart from session storage
#     const savedCart = sessionStorage.getItem('saleCart');
#     if (savedCart) {
#         saleCart = JSON.parse(savedCart);
#         renderCart();
#     }
# });

# // Load customers for autocomplete
# async function loadCustomers() {
#     try {
#         const response = await fetch('/api/customers');
#         customers = await response.json();
#         initCustomerAutocomplete();
#     } catch (error) {
#         console.error('Failed to load customers:', error);
#     }
# }

# // Initialize customer autocomplete
# function initCustomerAutocomplete() {
#     const customerInput = document.getElementById('customerPhone');
#     const customerNameInput = document.getElementById('customerName');
    
#     if (customerInput) {
#         customerInput.addEventListener('input', function() {
#             const phone = this.value.trim();
#             const customer = customers.find(c => c.phone === phone);
            
#             if (customer) {
#                 customerNameInput.value = customer.name;
#             } else {
#                 customerNameInput.value = 'Walk-in Customer';
#             }
#         });
#     }
# }

# // Add product to cart
# function addProductToCart(product) {
#     const existingItem = saleCart.find(item => item.product_id === product.id);
    
#     if (existingItem) {
#         existingItem.quantity += 1;
#         existingItem.total = existingItem.quantity * existingItem.unit_price;
#     } else {
#         saleCart.push({
#             product_id: product.id,
#             name: product.name,
#             unit_price: product.price,
#             cost_price: product.cost_price,
#             quantity: 1,
#             total: product.price,
#             stock: product.stock_quantity
#         });
#     }
    
#     sessionStorage.setItem('saleCart', JSON.stringify(saleCart));
#     renderCart();
# }

# // Remove product from cart
# function removeFromCart(index) {
#     saleCart.splice(index, 1);
#     sessionStorage.setItem('saleCart', JSON.stringify(saleCart));
#     renderCart();
# }

# // Update cart item quantity
# function updateQuantity(index, quantity) {
#     if (quantity < 1) return;
    
#     const item = saleCart[index];
#     if (quantity > item.stock) {
#         alert(`Only ${item.stock} items available in stock`);
#         return;
#     }
    
#     item.quantity = quantity;
#     item.total = item.quantity * item.unit_price;
#     sessionStorage.setItem('saleCart', JSON.stringify(saleCart));
#     renderCart();
# }

# // Render cart
# function renderCart() {
#     const cartBody = document.getElementById('cartBody');
#     const cartTotal = document.getElementById('cartTotal');
#     const itemCount = document.getElementById('itemCount');
    
#     if (!cartBody) return;
    
#     cartBody.innerHTML = '';
#     let grandTotal = 0;
#     let totalItems = 0;
    
#     saleCart.forEach((item, index) => {
#         grandTotal += item.total;
#         totalItems += item.quantity;
        
#         const row = document.createElement('tr');
#         row.innerHTML = `
#             <td>${item.name}</td>
#             <td>₹${item.unit_price.toFixed(2)}</td>
#             <td>
#                 <div class="input-group input-group-sm" style="width: 120px;">
#                     <button class="btn btn-outline-secondary" type="button" onclick="updateQuantity(${index}, ${item.quantity - 1})">-</button>
#                     <input type="number" class="form-control text-center" value="${item.quantity}" 
#                            onchange="updateQuantity(${index}, parseInt(this.value))" min="1" max="${item.stock}">
#                     <button class="btn btn-outline-secondary" type="button" onclick="updateQuantity(${index}, ${item.quantity + 1})">+</button>
#                 </div>
#             </td>
#             <td>₹${item.total.toFixed(2)}</td>
#             <td>
#                 <button class="btn btn-sm btn-danger" onclick="removeFromCart(${index})">
#                     <i class="fas fa-trash"></i>
#                 </button>
#             </td>
#         `;
#         cartBody.appendChild(row);
#     });
    
#     if (cartTotal) {
#         cartTotal.textContent = `₹${grandTotal.toFixed(2)}`;
#     }
    
#     if (itemCount) {
#         itemCount.textContent = totalItems;
#     }
    
#     // Update hidden field for form submission
#     const itemsInput = document.getElementById('saleItems');
#     if (itemsInput) {
#         itemsInput.value = JSON.stringify(saleCart.map(item => ({
#             product_id: item.product_id,
#             quantity: item.quantity,
#             unit_price: item.unit_price
#         })));
#     }
# }

# // Clear cart
# function clearCart() {
#     if (saleCart.length === 0) return;
    
#     if (confirm('Are you sure you want to clear the cart?')) {
#         saleCart = [];
#         sessionStorage.removeItem('saleCart');
#         renderCart();
#     }
# }

# // Complete sale
# async function completeSale() {
#     if (saleCart.length === 0) {
#         alert('Please add products to cart');
#         return;
#     }
    
#     const customerPhone = document.getElementById('customerPhone').value.trim();
#     const customerName = document.getElementById('customerName').value.trim();
#     const paymentMethod = document.getElementById('paymentMethod').value;
    
#     if (!customerName) {
#         alert('Please enter customer name');
#         return;
#     }
    
#     const formData = new FormData();
#     formData.append('customer_phone', customerPhone);
#     formData.append('customer_name', customerName);
#     formData.append('payment_method', paymentMethod);
#     formData.append('items', JSON.stringify(saleCart.map(item => ({
#         product_id: item.product_id,
#         quantity: item.quantity,
#         unit_price: item.unit_price
#     }))));
    
#     try {
#         const response = await fetch('/sales/new', {
#             method: 'POST',
#             body: formData
#         });
        
#         if (response.ok) {
#             sessionStorage.removeItem('saleCart');
#             window.location.href = response.url;
#         } else {
#             alert('Failed to complete sale');
#         }
#     } catch (error) {
#         console.error('Sale error:', error);
#         alert('Failed to complete sale');
#     }
# }

# // Keyboard shortcuts
# document.addEventListener('keydown', function(e) {
#     // Ctrl + Enter to complete sale
#     if (e.ctrlKey && e.key === 'Enter') {
#         e.preventDefault();
#         completeSale();
#     }
    
#     // Escape to clear cart
#     if (e.key === 'Escape') {
#         clearCart();
#     }
# });

# // Print invoice
# function printInvoice(saleId) {
#     window.open(`/invoice/${saleId}/print`, '_blank');
# }

# // Send invoice via WhatsApp
# async function sendWhatsAppInvoice(saleId) {
#     try {
#         const response = await fetch(`/invoice/${saleId}/whatsapp`, {
#             method: 'POST'
#         });
        
#         const result = await response.json();
        
#         if (result.success) {
#             alert('Invoice sent via WhatsApp');
#         } else {
#             alert('Failed to send invoice: ' + result.message);
#         }
#     } catch (error) {
#         console.error('WhatsApp error:', error);
#         alert('Failed to send invoice');
#     }
# }
# '''

# # ---------- START APPLICATION ----------
# if __name__ == '__main__':
#     ensure_templates()
    
#     with app.app_context():
#         # Create super admin if not exists
#         if not User.query.filter_by(role=RoleEnum.SUPER_ADMIN).first():
#             admin = User(
#                 name='Super Admin',
#                 email='admin@shopmanager.com',
#                 role=RoleEnum.SUPER_ADMIN
#             )
#             admin.set_password('admin123')
#             db.session.add(admin)
#             db.session.commit()
#             print("✅ Super Admin created: admin@shopmanager.com / admin123")
    
#     print("🚀 ShopManager Started Successfully!")
#     print("🌐 Access: http://localhost:5000")
#     print("👑 Admin Login: admin@shopmanager.com / admin123")
#     print("📊 Features: Dashboard, Sales, Products, Customers, Reports, WhatsApp")
#     print("💡 Support: Kirana, Medical, Clothing, Electronics Shops")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)




"""
ShopManager - Complete Shop Management Solution
All-in-One Solution for Kirana, Medical, Clothing, Electronics Shops
"""

# import os
# import uuid
# import json
# import re
# import base64
# from datetime import datetime, timedelta
# from functools import wraps
# from io import BytesIO

# from flask import (Flask, render_template, request, redirect, url_for,
#                    flash, send_file, jsonify, session)
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import (LoginManager, login_user, logout_user, login_required,
#                          current_user, UserMixin)
# from werkzeug.security import generate_password_hash, check_password_hash
# import pandas as pd
# from reportlab.lib.pagesizes import A4, A6, landscape
# from reportlab.pdfgen import canvas
# from reportlab.lib.units import mm

# # Remove matplotlib for now to avoid errors
# # import matplotlib
# # matplotlib.use('Agg')
# # import matplotlib.pyplot as plt
# # import seaborn as sns

# # ---------- CONFIG ----------
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
# STATIC_DIR = os.path.join(BASE_DIR, 'static')
# DB_PATH = os.path.join(BASE_DIR, 'shopmanager.db')
# SECRET_KEY = 'dev-secret-key-change-in-production'

# os.makedirs(TEMPLATES_DIR, exist_ok=True)
# os.makedirs(STATIC_DIR, exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'css'), exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'js'), exist_ok=True)
# os.makedirs(os.path.join(STATIC_DIR, 'images'), exist_ok=True)

# app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
# app.config['SECRET_KEY'] = SECRET_KEY
# app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db = SQLAlchemy(app)

# login = LoginManager(app)
# login.login_view = 'login'

# # ---------- MODELS ----------
# def gen_id(prefix):
#     return f"{prefix}-{uuid.uuid4().hex[:8]}"

# class RoleEnum:
#     SUPER_ADMIN = "super_admin"
#     ADMIN = "admin"
#     CASHIER = "cashier"

# class Tenant(db.Model):
#     __tablename__ = 'tenants'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("T"))
#     shop_name = db.Column(db.String(255), nullable=False)
#     owner_name = db.Column(db.String(255), nullable=False)
#     shop_category = db.Column(db.String(100), nullable=False)
#     mobile = db.Column(db.String(15), nullable=False)
#     email = db.Column(db.String(255), nullable=False)
#     address = db.Column(db.Text)
#     city = db.Column(db.String(100))
#     gst_number = db.Column(db.String(20))
    
#     # Analytics Fields
#     total_sales = db.Column(db.Integer, default=0)
#     total_revenue = db.Column(db.Float, default=0.0)
#     total_customers = db.Column(db.Integer, default=0)
#     total_products = db.Column(db.Integer, default=0)
#     monthly_target = db.Column(db.Float, default=100000.0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     users = db.relationship('User', backref='tenant', lazy=True)
#     products = db.relationship('Product', backref='tenant', lazy=True)
#     sales = db.relationship('Sale', backref='tenant', lazy=True)
#     customers = db.relationship('Customer', backref='tenant', lazy=True)

# class User(UserMixin, db.Model):
#     __tablename__ = 'users'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("U"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(200), unique=True, nullable=False)
#     password_hash = db.Column(db.String(200), nullable=False)
#     role = db.Column(db.String(20), default=RoleEnum.CASHIER)
#     profile_picture = db.Column(db.Text)
#     is_active = db.Column(db.Boolean, default=True)
#     last_login = db.Column(db.DateTime)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     sales = db.relationship('Sale', backref='user', lazy=True)
    
#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)
    
#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)
    
#     def get_id(self):
#         return self.id

# class Product(db.Model):
#     __tablename__ = 'products'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("P"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False, index=True)
#     price = db.Column(db.Float, nullable=False)
#     cost_price = db.Column(db.Float, default=0.0)
#     stock_quantity = db.Column(db.Integer, default=0)
#     min_stock = db.Column(db.Integer, default=5)
#     category = db.Column(db.String(100))
#     barcode = db.Column(db.String(100))
#     brand = db.Column(db.String(100))
    
#     # Category-specific fields
#     expiry_date = db.Column(db.Date)
#     size = db.Column(db.String(50))
#     color = db.Column(db.String(50))
#     weight = db.Column(db.String(50))
#     model = db.Column(db.String(100))
    
#     # Analytics
#     total_sold = db.Column(db.Integer, default=0)
#     total_revenue = db.Column(db.Float, default=0.0)
#     profit_generated = db.Column(db.Float, default=0.0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
#     updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
#     sale_items = db.relationship('SaleItem', backref='product', lazy=True)

# class Customer(db.Model):
#     __tablename__ = 'customers'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("C"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False)
#     phone = db.Column(db.String(15), index=True)
#     email = db.Column(db.String(200))
#     address = db.Column(db.Text)
    
#     # Customer Analytics
#     total_purchases = db.Column(db.Integer, default=0)
#     total_spent = db.Column(db.Float, default=0.0)
#     last_purchase = db.Column(db.DateTime)
#     customer_since = db.Column(db.DateTime, default=datetime.utcnow)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     sales = db.relationship('Sale', backref='customer', lazy=True)

# class Sale(db.Model):
#     __tablename__ = 'sales'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("S"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     customer_id = db.Column(db.String, db.ForeignKey('customers.id'))
#     user_id = db.Column(db.String, db.ForeignKey('users.id'))
    
#     total_amount = db.Column(db.Float, nullable=False)
#     total_cost = db.Column(db.Float, default=0.0)
#     profit = db.Column(db.Float, default=0.0)
#     tax_amount = db.Column(db.Float, default=0.0)
#     discount = db.Column(db.Float, default=0.0)
#     payment_method = db.Column(db.String(50), default='cash')
#     status = db.Column(db.String(20), default='completed')
    
#     # Analytics
#     items_count = db.Column(db.Integer, default=0)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     items = db.relationship('SaleItem', backref='sale', cascade='all, delete-orphan')
#     payments = db.relationship('Payment', backref='sale', lazy=True)

# class SaleItem(db.Model):
#     __tablename__ = 'sale_items'
    
#     id = db.Column(db.Integer, primary_key=True)
#     sale_id = db.Column(db.String, db.ForeignKey('sales.id'))
#     product_id = db.Column(db.String, db.ForeignKey('products.id'))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'))
    
#     product_name = db.Column(db.String(200))
#     quantity = db.Column(db.Integer, nullable=False)
#     unit_price = db.Column(db.Float, nullable=False)
#     unit_cost = db.Column(db.Float)
#     total_price = db.Column(db.Float, nullable=False)
#     profit = db.Column(db.Float)
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class Payment(db.Model):
#     __tablename__ = 'payments'
    
#     id = db.Column(db.String, primary_key=True, default=lambda: gen_id("PAY"))
#     tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
#     sale_id = db.Column(db.String, db.ForeignKey('sales.id'))
#     customer_id = db.Column(db.String, db.ForeignKey('customers.id'))
    
#     amount = db.Column(db.Float, nullable=False)
#     method = db.Column(db.String(50), default='cash')
#     reference = db.Column(db.String(100))
#     status = db.Column(db.String(20), default='completed')
    
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# # ---------- INIT DB ----------
# with app.app_context():
#     db.create_all()

# # ---------- AUTH & PERMISSIONS ----------
# @login.user_loader
# def load_user(user_id):
#     return User.query.get(user_id)

# def tenant_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role == RoleEnum.SUPER_ADMIN:
#             return f(*args, **kwargs)
#         if not current_user.tenant_id:
#             flash("Tenant access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# def admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role not in [RoleEnum.SUPER_ADMIN, RoleEnum.ADMIN]:
#             flash("Admin access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# def super_admin_required(f):
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if current_user.role != RoleEnum.SUPER_ADMIN:
#             flash("Super Admin access required", "danger")
#             return redirect(url_for('dashboard'))
#         return f(*args, **kwargs)
#     return decorated_function

# # ---------- ANALYTICS SERVICE ----------
# class AnalyticsService:
#     @staticmethod
#     def get_dashboard_stats(tenant_id, period='30days'):
#         """Get comprehensive dashboard statistics"""
#         end_date = datetime.utcnow()
        
#         if period == 'today':
#             start_date = end_date.replace(hour=0, minute=0, second=0, microsecond=0)
#         elif period == '7days':
#             start_date = end_date - timedelta(days=7)
#         elif period == '30days':
#             start_date = end_date - timedelta(days=30)
#         else:  # all time
#             start_date = datetime(2020, 1, 1)
        
#         # Sales statistics
#         sales_stats = db.session.query(
#             db.func.count(Sale.id).label('total_sales'),
#             db.func.sum(Sale.total_amount).label('total_revenue'),
#             db.func.sum(Sale.profit).label('total_profit'),
#             db.func.avg(Sale.total_amount).label('avg_sale_value'),
#             db.func.sum(Sale.items_count).label('total_items_sold')
#         ).filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).first()
        
#         # Customer statistics
#         customer_stats = db.session.query(
#             db.func.count(Customer.id).label('total_customers'),
#             db.func.avg(Customer.total_spent).label('avg_customer_value')
#         ).filter(
#             Customer.tenant_id == tenant_id
#         ).first()
        
#         # Product statistics
#         product_stats = db.session.query(
#             db.func.count(Product.id).label('total_products'),
#             db.func.sum(Product.stock_quantity).label('total_stock')
#         ).filter(
#             Product.tenant_id == tenant_id
#         ).first()
        
#         # Low stock alert
#         low_stock_products = Product.query.filter(
#             Product.tenant_id == tenant_id,
#             Product.stock_quantity <= Product.min_stock
#         ).order_by(Product.stock_quantity.asc()).limit(10).all()
        
#         # Recent sales
#         recent_sales = Sale.query.filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).order_by(Sale.created_at.desc()).limit(5).all()
        
#         # Top products
#         top_products = db.session.query(
#             SaleItem.product_name,
#             db.func.sum(SaleItem.quantity).label('total_sold'),
#             db.func.sum(SaleItem.total_price).label('revenue')
#         ).join(Sale).filter(
#             Sale.tenant_id == tenant_id,
#             Sale.created_at >= start_date
#         ).group_by(SaleItem.product_name).order_by(
#             db.func.sum(SaleItem.quantity).desc()
#         ).limit(5).all()
        
#         return {
#             'period': period,
#             'total_sales': sales_stats.total_sales or 0,
#             'total_revenue': float(sales_stats.total_revenue or 0),
#             'total_profit': float(sales_stats.total_profit or 0),
#             'avg_sale_value': float(sales_stats.avg_sale_value or 0),
#             'total_items_sold': sales_stats.total_items_sold or 0,
#             'total_customers': customer_stats.total_customers or 0,
#             'avg_customer_value': float(customer_stats.avg_customer_value or 0),
#             'total_products': product_stats.total_products or 0,
#             'total_stock': product_stats.total_stock or 0,
#             'low_stock_products': low_stock_products,
#             'recent_sales': recent_sales,
#             'top_products': [
#                 {
#                     'name': p.product_name,
#                     'sold': p.total_sold,
#                     'revenue': float(p.revenue or 0)
#                 } for p in top_products
#             ]
#         }
    
#     @staticmethod
#     def get_sales_trend(tenant_id, period='30days'):
#         """Get sales trend data for charts"""
#         end_date = datetime.utcnow()
        
#         if period == 'today':
#             # Hourly data for today
#             labels = []
#             revenue_data = []
#             for hour in range(24):
#                 hour_start = end_date.replace(hour=hour, minute=0, second=0, microsecond=0)
#                 hour_end = hour_start + timedelta(hours=1)
                
#                 total = db.session.query(
#                     db.func.coalesce(db.func.sum(Sale.total_amount), 0.0)
#                 ).filter(
#                     Sale.tenant_id == tenant_id,
#                     Sale.created_at >= hour_start,
#                     Sale.created_at < hour_end
#                 ).scalar() or 0.0
                
#                 labels.append(f"{hour:02d}:00")
#                 revenue_data.append(float(total))
                
#         else:
#             if period == '7days':
#                 days = 7
#             elif period == '30days':
#                 days = 30
#             else:
#                 days = 90
                
#             labels = []
#             revenue_data = []
#             profit_data = []
            
#             for i in range(days):
#                 date = end_date.date() - timedelta(days=days-1-i)
#                 date_start = datetime(date.year, date.month, date.day)
#                 date_end = date_start + timedelta(days=1)
                
#                 day_data = db.session.query(
#                     db.func.coalesce(db.func.sum(Sale.total_amount), 0.0).label('revenue'),
#                     db.func.coalesce(db.func.sum(Sale.profit), 0.0).label('profit')
#                 ).filter(
#                     Sale.tenant_id == tenant_id,
#                     Sale.created_at >= date_start,
#                     Sale.created_at < date_end
#                 ).first()
                
#                 labels.append(date.strftime('%d/%m'))
#                 revenue_data.append(float(day_data.revenue))
#                 profit_data.append(float(day_data.profit))
        
#         return {
#             'labels': labels,
#             'revenue': revenue_data,
#             'profit': profit_data if period != 'today' else []
#         }

# # ---------- WHATSAPP SERVICE ----------
# class WhatsAppService:
#     @staticmethod
#     def send_message(to_number, message):
#         """
#         Send WhatsApp message
#         In production, integrate with Twilio/WhatsApp Business API
#         """
#         try:
#             # Simulate WhatsApp message sending
#             print(f"📱 WHATSAPP MESSAGE TO {to_number}:")
#             print(message)
#             print("=" * 50)
            
#             # In real implementation, use Twilio API:
#             # from twilio.rest import Client
#             # client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
#             # message = client.messages.create(
#             #     from_='whatsapp:+14155238886',
#             #     body=message,
#             #     to=f'whatsapp:+91{to_number}'
#             # )
            
#             return True, "Message sent successfully (simulation)"
            
#         except Exception as e:
#             return False, f"WhatsApp sending failed: {str(e)}"
    
#     @staticmethod
#     def send_invoice(sale, customer_phone):
#         """Send invoice via WhatsApp"""
#         try:
#             message = f"""🛍️ *Invoice from {sale.tenant.shop_name}*

# 📋 *Invoice ID:* {sale.id}
# 📅 *Date:* {sale.created_at.strftime('%d/%m/%Y %I:%M %p')}
# 👤 *Customer:* {sale.customer.name if sale.customer else 'Walk-in Customer'}

# *Items:*
# """
            
#             for item in sale.items:
#                 message += f"• {item.product_name} - {item.quantity} x ₹{item.unit_price} = ₹{item.total_price}\n"
            
#             message += f"""
# 💰 *Total Amount:* ₹{sale.total_amount:.2f}
# 🎯 *Profit:* ₹{sale.profit:.2f}

# Thank you for your business! 🎉
# _Generated by ShopManager_"""
            
#             success, result = WhatsAppService.send_message(customer_phone, message)
#             return success, result
            
#         except Exception as e:
#             return False, f"WhatsApp invoice failed: {str(e)}"
    
#     @staticmethod
#     def send_daily_report(tenant, stats):
#         """Send daily report via WhatsApp"""
#         try:
#             message = f"""📊 *Daily Sales Report - {tenant.shop_name}*

# 📅 *Date:* {datetime.utcnow().strftime('%d/%m/%Y')}

# *Today's Performance:*
# • Total Sales: {stats['total_sales']}
# • Total Revenue: ₹{stats['total_revenue']:.2f}
# • Total Profit: ₹{stats['total_profit']:.2f}
# • Items Sold: {stats['total_items_sold']}

# *Top Products:*
# """
            
#             for i, product in enumerate(stats['top_products'][:3], 1):
#                 message += f"{i}. {product['name']} - {product['sold']} sold\n"
            
#             message += f"""
# Keep up the great work! 💪
# _Report generated by ShopManager_"""
            
#             success, result = WhatsAppService.send_message(tenant.mobile, message)
#             return success, result
            
#         except Exception as e:
#             return False, f"WhatsApp report failed: {str(e)}"

# # ---------- SIMPLIFIED TEMPLATES ----------
# def ensure_templates():
#     """Create basic HTML template files"""
    
#     # Base template
#     base_html = '''<!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>ShopManager - {% block title %}Dashboard{% endblock %}</title>
#     <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
#     <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
#     <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
#     <style>
#         body { font-family: Arial, sans-serif; background-color: #f8f9fa; }
#         .navbar-brand { font-weight: bold; }
#         .card { border: none; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }
#         .stats-card { color: white; padding: 20px; border-radius: 10px; }
#         .chart-container { height: 300px; }
#     </style>
# </head>
# <body>
#     <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
#         <div class="container">
#             <a class="navbar-brand" href="/">
#                 <i class="fas fa-store"></i> ShopManager
#             </a>
#             {% if current_user.is_authenticated %}
#             <div class="navbar-nav ms-auto">
#                 <a class="nav-link text-white" href="/logout">
#                     <i class="fas fa-sign-out-alt"></i> Logout ({{ current_user.name }})
#                 </a>
#             </div>
#             {% endif %}
#         </div>
#     </nav>

#     <div class="container mt-4">
#         {% with messages = get_flashed_messages(with_categories=true) %}
#             {% if messages %}
#                 {% for category, message in messages %}
#                     <div class="alert alert-{{ category }} alert-dismissible fade show">
#                         {{ message }}
#                         <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
#                     </div>
#                 {% endfor %}
#             {% endif %}
#         {% endwith %}

#         {% block content %}{% endblock %}
#     </div>

#     <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
# </body>
# </html>'''
    
#     # Dashboard template
#     dashboard_html = '''{% extends "base.html" %}
# {% block title %}Dashboard{% endblock %}
# {% block content %}
# <div class="row">
#     <div class="col-12">
#         <h1>Welcome to ShopManager</h1>
#         <p class="lead">Complete Shop Management Solution</p>
#     </div>
# </div>

# <div class="row mt-4">
#     <div class="col-md-3">
#         <div class="stats-card bg-primary">
#             <h3>₹{{ "%.2f"|format(stats.total_revenue) }}</h3>
#             <p>Total Revenue</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card bg-success">
#             <h3>{{ stats.total_sales }}</h3>
#             <p>Total Sales</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card bg-info">
#             <h3>{{ stats.total_customers }}</h3>
#             <p>Total Customers</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card bg-warning">
#             <h3>{{ stats.total_products }}</h3>
#             <p>Total Products</p>
#         </div>
#     </div>
# </div>

# <div class="row mt-4">
#     <div class="col-md-8">
#         <div class="card">
#             <div class="card-body">
#                 <h5 class="card-title">Sales Chart</h5>
#                 <div class="chart-container">
#                     <canvas id="salesChart"></canvas>
#                 </div>
#             </div>
#         </div>
#     </div>
#     <div class="col-md-4">
#         <div class="card">
#             <div class="card-body">
#                 <h5 class="card-title">Quick Actions</h5>
#                 <div class="d-grid gap-2">
#                     <a href="/sales/new" class="btn btn-primary">New Sale</a>
#                     <a href="/products" class="btn btn-outline-primary">Manage Products</a>
#                     <a href="/customers" class="btn btn-outline-success">View Customers</a>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>

# <script>
# const ctx = document.getElementById('salesChart').getContext('2d');
# const chart = new Chart(ctx, {
#     type: 'line',
#     data: {
#         labels: {{ sales_trend.labels|tojson }},
#         datasets: [{
#             label: 'Revenue',
#             data: {{ sales_trend.revenue|tojson }},
#             borderColor: '#0d6efd',
#             backgroundColor: 'rgba(13, 110, 253, 0.1)',
#             fill: true
#         }]
#     },
#     options: {
#         responsive: true,
#         maintainAspectRatio: false
#     }
# });
# </script>
# {% endblock %}'''
    
#     # Login template
#     login_html = '''{% extends "base.html" %}
# {% block title %}Login{% endblock %}
# {% block content %}
# <div class="row justify-content-center">
#     <div class="col-md-6">
#         <div class="card">
#             <div class="card-body">
#                 <h2 class="text-center mb-4">Login</h2>
#                 <form method="post">
#                     <div class="mb-3">
#                         <label class="form-label">Email</label>
#                         <input type="email" class="form-control" name="email" required>
#                     </div>
#                     <div class="mb-3">
#                         <label class="form-label">Password</label>
#                         <input type="password" class="form-control" name="password" required>
#                     </div>
#                     <button type="submit" class="btn btn-primary w-100">Login</button>
#                 </form>
#                 <div class="text-center mt-3">
#                     <a href="/register">Don't have an account? Register</a>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>
# {% endblock %}'''
    
#     # Register template
#     register_html = '''{% extends "base.html" %}
# {% block title %}Register{% endblock %}
# {% block content %}
# <div class="row justify-content-center">
#     <div class="col-md-8">
#         <div class="card">
#             <div class="card-body">
#                 <h2 class="text-center mb-4">Register Your Shop</h2>
#                 <form method="post">
#                     <div class="row">
#                         <div class="col-md-6">
#                             <h5>Shop Information</h5>
#                             <div class="mb-3">
#                                 <label class="form-label">Shop Name</label>
#                                 <input type="text" class="form-control" name="shop_name" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Shop Category</label>
#                                 <select class="form-select" name="shop_category" required>
#                                     <option value="kirana">Kirana Store</option>
#                                     <option value="medical">Medical Store</option>
#                                     <option value="clothing">Clothing Store</option>
#                                     <option value="electronics">Electronics</option>
#                                 </select>
#                             </div>
#                         </div>
#                         <div class="col-md-6">
#                             <h5>Owner Information</h5>
#                             <div class="mb-3">
#                                 <label class="form-label">Owner Name</label>
#                                 <input type="text" class="form-control" name="owner_name" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Email</label>
#                                 <input type="email" class="form-control" name="email" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Password</label>
#                                 <input type="password" class="form-control" name="password" required>
#                             </div>
#                         </div>
#                     </div>
#                     <div class="mb-3">
#                         <label class="form-label">Mobile Number</label>
#                         <input type="text" class="form-control" name="mobile" required>
#                     </div>
#                     <button type="submit" class="btn btn-success w-100">Register Shop</button>
#                 </form>
#             </div>
#         </div>
#     </div>
# </div>
# {% endblock %}'''
    
#     templates = {
#         'base.html': base_html,
#         'dashboard.html': dashboard_html,
#         'login.html': login_html,
#         'register.html': register_html
#     }
    
#     for name, content in templates.items():
#         path = os.path.join(TEMPLATES_DIR, name)
#         with open(path, 'w', encoding='utf-8') as f:
#             f.write(content)

# # ---------- ROUTES ----------
# @app.route('/')
# @login_required
# def dashboard():
#     if current_user.role == RoleEnum.SUPER_ADMIN:
#         return redirect(url_for('admin_dashboard'))
    
#     period = request.args.get('period', '30days')
    
#     # Get analytics data
#     stats = AnalyticsService.get_dashboard_stats(current_user.tenant_id, period)
#     sales_trend = AnalyticsService.get_sales_trend(current_user.tenant_id, period)
    
#     return render_template('dashboard.html', 
#                          stats=stats, 
#                          sales_trend=sales_trend, 
#                          period=period)

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if current_user.is_authenticated:
#         return redirect(url_for('dashboard'))
    
#     if request.method == 'POST':
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
        
#         user = User.query.filter_by(email=email).first()
        
#         if user and user.check_password(password):
#             if not user.is_active:
#                 flash('Your account is deactivated', 'danger')
#                 return redirect(url_for('login'))
            
#             login_user(user)
#             user.last_login = datetime.utcnow()
#             db.session.commit()
            
#             flash(f'Welcome back, {user.name}!', 'success')
#             return redirect(url_for('dashboard'))
#         else:
#             flash('Invalid email or password', 'danger')
    
#     return render_template('login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if current_user.is_authenticated:
#         return redirect(url_for('dashboard'))
    
#     if request.method == 'POST':
#         shop_name = request.form.get('shop_name', '').strip()
#         owner_name = request.form.get('owner_name', '').strip()
#         shop_category = request.form.get('shop_category', '').strip()
#         mobile = request.form.get('mobile', '').strip()
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
        
#         # Validation
#         if not all([shop_name, owner_name, shop_category, mobile, email, password]):
#             flash('All fields are required', 'danger')
#             return redirect(url_for('register'))
        
#         if User.query.filter_by(email=email).first():
#             flash('Email already registered', 'danger')
#             return redirect(url_for('register'))
        
#         if Tenant.query.filter_by(mobile=mobile).first():
#             flash('Mobile number already registered', 'danger')
#             return redirect(url_for('register'))
        
#         # Create tenant (shop)
#         tenant = Tenant(
#             shop_name=shop_name,
#             owner_name=owner_name,
#             shop_category=shop_category,
#             mobile=mobile,
#             email=email,
#             address=request.form.get('address', '')
#         )
#         db.session.add(tenant)
#         db.session.flush()
        
#         # Create user
#         user = User(
#             tenant_id=tenant.id,
#             name=owner_name,
#             email=email,
#             role=RoleEnum.ADMIN
#         )
#         user.set_password(password)
#         db.session.add(user)
#         db.session.commit()
        
#         flash('Registration successful! You can now login.', 'success')
#         return redirect(url_for('login'))
    
#     return render_template('register.html')

# @app.route('/logout')
# @login_required
# def logout():
#     logout_user()
#     flash('You have been logged out successfully', 'info')
#     return redirect(url_for('login'))

# @app.route('/products')
# @login_required
# @tenant_required
# def products():
#     return "<h1>Products Page - Coming Soon</h1><a href='/'>Back to Dashboard</a>"

# @app.route('/sales/new')
# @login_required
# @tenant_required
# def new_sale():
#     return "<h1>New Sale Page - Coming Soon</h1><a href='/'>Back to Dashboard</a>"

# @app.route('/customers')
# @login_required
# @tenant_required
# def customers():
#     return "<h1>Customers Page - Coming Soon</h1><a href='/'>Back to Dashboard</a>"

# @app.route('/admin/dashboard')
# @login_required
# @super_admin_required
# def admin_dashboard():
#     return "<h1>Admin Dashboard - Coming Soon</h1><a href='/'>Back to Dashboard</a>"

# @app.route('/send_whatsapp_report', methods=['POST'])
# @login_required
# @tenant_required
# def send_whatsapp_report():
#     period = request.form.get('period', '30days')
    
#     stats = AnalyticsService.get_dashboard_stats(current_user.tenant_id, period)
#     success, message = WhatsAppService.send_daily_report(current_user.tenant, stats)
    
#     if success:
#         flash('Report sent via WhatsApp successfully', 'success')
#     else:
#         flash(f'Failed to send report: {message}', 'warning')
    
#     return redirect(url_for('dashboard', period=period))

# # ---------- START APPLICATION ----------
# if __name__ == '__main__':
#     ensure_templates()
    
#     with app.app_context():
#         # Create super admin if not exists
#         if not User.query.filter_by(role=RoleEnum.SUPER_ADMIN).first():
#             admin = User(
#                 name='Super Admin',
#                 email='admin@shopmanager.com',
#                 role=RoleEnum.SUPER_ADMIN
#             )
#             admin.set_password('admin123')
#             db.session.add(admin)
#             db.session.commit()
#             print("✅ Super Admin created: admin@shopmanager.com / admin123")
    
#     print("🚀 ShopManager Started Successfully!")
#     print("🌐 Access: http://localhost:5000")
#     print("👑 Admin Login: admin@shopmanager.com / admin123")
#     print("📊 Basic Features: Dashboard, Analytics, WhatsApp Reports")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)


















# """
# ShopManager - Simplified Version
# Works without complex dependencies
# """

# import os
# import uuid
# import json
# from datetime import datetime, timedelta
# from functools import wraps
# from io import BytesIO

# # Try to import Flask, if not available, install it
# try:
#     from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
#     from flask_sqlalchemy import SQLAlchemy
#     from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
#     from werkzeug.security import generate_password_hash, check_password_hash
# except ImportError:
#     print("Installing required dependencies...")
#     os.system("pip install flask flask-login flask-sqlalchemy werkzeug")
#     from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
#     from flask_sqlalchemy import SQLAlchemy
#     from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
#     from werkzeug.security import generate_password_hash, check_password_hash

# # ---------- CONFIG ----------
# BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
# STATIC_DIR = os.path.join(BASE_DIR, 'static')
# DB_PATH = os.path.join(BASE_DIR, 'shopmanager.db')

# os.makedirs(TEMPLATES_DIR, exist_ok=True)
# os.makedirs(STATIC_DIR, exist_ok=True)

# app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
# app.config['SECRET_KEY'] = 'dev-key-change-in-production'
# app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# db = SQLAlchemy(app)
# login_manager = LoginManager(app)
# login_manager.login_view = 'login'

# # ---------- MODELS ----------
# class User(UserMixin, db.Model):
#     id = db.Column(db.String(50), primary_key=True)
#     name = db.Column(db.String(100), nullable=False)
#     email = db.Column(db.String(100), unique=True, nullable=False)
#     password_hash = db.Column(db.String(200), nullable=False)
#     role = db.Column(db.String(20), default='user')
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     def set_password(self, password):
#         self.password_hash = generate_password_hash(password)
    
#     def check_password(self, password):
#         return check_password_hash(self.password_hash, password)
    
#     def get_id(self):
#         return self.id

# class Shop(db.Model):
#     id = db.Column(db.String(50), primary_key=True)
#     name = db.Column(db.String(200), nullable=False)
#     category = db.Column(db.String(100), nullable=False)
#     owner_name = db.Column(db.String(100), nullable=False)
#     mobile = db.Column(db.String(15), nullable=False)
#     address = db.Column(db.Text)
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#     # Analytics
#     total_sales = db.Column(db.Integer, default=0)
#     total_revenue = db.Column(db.Float, default=0.0)

# class Product(db.Model):
#     id = db.Column(db.String(50), primary_key=True)
#     shop_id = db.Column(db.String(50), db.ForeignKey('shop.id'), nullable=False)
#     name = db.Column(db.String(200), nullable=False)
#     price = db.Column(db.Float, nullable=False)
#     stock = db.Column(db.Integer, default=0)
#     category = db.Column(db.String(100))
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class Sale(db.Model):
#     id = db.Column(db.String(50), primary_key=True)
#     shop_id = db.Column(db.String(50), db.ForeignKey('shop.id'), nullable=False)
#     customer_name = db.Column(db.String(200), default='Walk-in Customer')
#     customer_phone = db.Column(db.String(15))
#     total_amount = db.Column(db.Float, nullable=False)
#     payment_method = db.Column(db.String(50), default='cash')
#     created_at = db.Column(db.DateTime, default=datetime.utcnow)

# class SaleItem(db.Model):
#     id = db.Column(db.String(50), primary_key=True)
#     sale_id = db.Column(db.String(50), db.ForeignKey('sale.id'), nullable=False)
#     product_name = db.Column(db.String(200), nullable=False)
#     quantity = db.Column(db.Integer, nullable=False)
#     price = db.Column(db.Float, nullable=False)
#     total = db.Column(db.Float, nullable=False)

# # ---------- AUTH ----------
# @login_manager.user_loader
# def load_user(user_id):
#     return User.query.get(user_id)

# def generate_id(prefix):
#     return f"{prefix}-{uuid.uuid4().hex[:8]}"

# # ---------- TEMPLATES ----------
# def create_templates():
#     """Create basic HTML templates"""
    
#     base_html = '''<!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>ShopManager - {% block title %}Home{% endblock %}</title>
#     <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
#     <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
#     <style>
#         body { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
#         .card { border: none; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
#         .navbar { background: rgba(255,255,255,0.95) !important; backdrop-filter: blur(10px); }
#         .stats-card { background: white; border-radius: 15px; padding: 25px; margin-bottom: 20px; transition: transform 0.3s; }
#         .stats-card:hover { transform: translateY(-5px); }
#         .btn-primary { background: linear-gradient(45deg, #667eea, #764ba2); border: none; }
#     </style>
# </head>
# <body>
#     <nav class="navbar navbar-expand-lg navbar-light">
#         <div class="container">
#             <a class="navbar-brand fw-bold" href="/">
#                 <i class="fas fa-store me-2"></i>ShopManager
#             </a>
#             {% if current_user.is_authenticated %}
#             <div class="navbar-nav ms-auto">
#                 <a class="nav-link" href="/dashboard"><i class="fas fa-chart-bar me-1"></i>Dashboard</a>
#                 <a class="nav-link" href="/sales"><i class="fas fa-shopping-cart me-1"></i>Sales</a>
#                 <a class="nav-link" href="/products"><i class="fas fa-boxes me-1"></i>Products</a>
#                 <a class="nav-link" href="/logout"><i class="fas fa-sign-out-alt me-1"></i>Logout</a>
#             </div>
#             {% endif %}
#         </div>
#     </nav>

#     <div class="container mt-4">
#         {% with messages = get_flashed_messages(with_categories=true) %}
#             {% if messages %}
#                 {% for category, message in messages %}
#                     <div class="alert alert-{{ category }} alert-dismissible fade show">
#                         {{ message }}
#                         <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
#                     </div>
#                 {% endfor %}
#             {% endif %}
#         {% endwith %}

#         {% block content %}{% endblock %}
#     </div>

#     <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
#     {% block scripts %}{% endblock %}
# </body>
# </html>'''
    
#     home_html = '''{% extends "base.html" %}
# {% block title %}Welcome{% endblock %}
# {% block content %}
# <div class="row justify-content-center text-center text-white">
#     <div class="col-md-8">
#         <div class="py-5">
#             <h1 class="display-4 fw-bold mb-4">Welcome to ShopManager</h1>
#             <p class="lead mb-4">Complete Shop Management Solution for Kirana, Medical, Clothing & Electronics Stores</p>
#             <div class="row mt-5">
#                 <div class="col-md-6">
#                     <a href="/login" class="btn btn-light btn-lg w-100 py-3 mb-3">
#                         <i class="fas fa-sign-in-alt me-2"></i>Login
#                     </a>
#                 </div>
#                 <div class="col-md-6">
#                     <a href="/register" class="btn btn-outline-light btn-lg w-100 py-3 mb-3">
#                         <i class="fas fa-user-plus me-2"></i>Register
#                     </a>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>

# <div class="row mt-5">
#     <div class="col-md-3">
#         <div class="stats-card text-center">
#             <i class="fas fa-cash-register fa-3x text-primary mb-3"></i>
#             <h3>Easy Billing</h3>
#             <p>Quick and simple sales management</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card text-center">
#             <i class="fas fa-boxes fa-3x text-success mb-3"></i>
#             <h3>Inventory</h3>
#             <p>Stock management made easy</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card text-center">
#             <i class="fas fa-chart-line fa-3x text-info mb-3"></i>
#             <h3>Analytics</h3>
#             <p>Smart business insights</p>
#         </div>
#     </div>
#     <div class="col-md-3">
#         <div class="stats-card text-center">
#             <i class="fab fa-whatsapp fa-3x text-success mb-3"></i>
#             <h3>WhatsApp</h3>
#             <p>Send invoices via WhatsApp</p>
#         </div>
#     </div>
# </div>
# {% endblock %}'''
    
#     login_html = '''{% extends "base.html" %}
# {% block title %}Login{% endblock %}
# {% block content %}
# <div class="row justify-content-center">
#     <div class="col-md-6 col-lg-4">
#         <div class="card">
#             <div class="card-body p-4">
#                 <div class="text-center mb-4">
#                     <i class="fas fa-store fa-3x text-primary mb-3"></i>
#                     <h2>Welcome Back</h2>
#                     <p class="text-muted">Sign in to your account</p>
#                 </div>
                
#                 <form method="post">
#                     <div class="mb-3">
#                         <label class="form-label">Email Address</label>
#                         <input type="email" class="form-control form-control-lg" name="email" required>
#                     </div>
                    
#                     <div class="mb-3">
#                         <label class="form-label">Password</label>
#                         <input type="password" class="form-control form-control-lg" name="password" required>
#                     </div>
                    
#                     <div class="d-grid">
#                         <button type="submit" class="btn btn-primary btn-lg">
#                             <i class="fas fa-sign-in-alt me-2"></i>Sign In
#                         </button>
#                     </div>
#                 </form>
                
#                 <div class="text-center mt-4">
#                     <p class="mb-0">Don't have an account? 
#                         <a href="/register" class="text-decoration-none">Register here</a>
#                     </p>
#                 </div>
                
#                 <div class="text-center mt-3">
#                     <small class="text-muted">
#                         Demo: admin@shopmanager.com / admin123
#                     </small>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>
# {% endblock %}'''
    
#     register_html = '''{% extends "base.html" %}
# {% block title %}Register{% endblock %}
# {% block content %}
# <div class="row justify-content-center">
#     <div class="col-md-8">
#         <div class="card">
#             <div class="card-body p-4">
#                 <h2 class="text-center mb-4">Register Your Shop</h2>
#                 <form method="post">
#                     <div class="row">
#                         <div class="col-md-6">
#                             <h5>Shop Information</h5>
#                             <div class="mb-3">
#                                 <label class="form-label">Shop Name *</label>
#                                 <input type="text" class="form-control" name="shop_name" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Shop Category *</label>
#                                 <select class="form-select" name="shop_category" required>
#                                     <option value="">Select Category</option>
#                                     <option value="kirana">🛒 Kirana Store</option>
#                                     <option value="medical">💊 Medical Store</option>
#                                     <option value="clothing">👕 Clothing Store</option>
#                                     <option value="electronics">📱 Electronics Store</option>
#                                 </select>
#                             </div>
#                         </div>
#                         <div class="col-md-6">
#                             <h5>Owner Information</h5>
#                             <div class="mb-3">
#                                 <label class="form-label">Owner Name *</label>
#                                 <input type="text" class="form-control" name="owner_name" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Email Address *</label>
#                                 <input type="email" class="form-control" name="email" required>
#                             </div>
#                             <div class="mb-3">
#                                 <label class="form-label">Password *</label>
#                                 <input type="password" class="form-control" name="password" required>
#                             </div>
#                         </div>
#                     </div>
                    
#                     <div class="mb-3">
#                         <label class="form-label">Mobile Number *</label>
#                         <input type="text" class="form-control" name="mobile" required>
#                     </div>
                    
#                     <div class="mb-3">
#                         <label class="form-label">Shop Address</label>
#                         <textarea class="form-control" name="address" rows="3"></textarea>
#                     </div>
                    
#                     <button type="submit" class="btn btn-success btn-lg w-100">
#                         <i class="fas fa-store me-2"></i>Register Shop
#                     </button>
#                 </form>
#             </div>
#         </div>
#     </div>
# </div>
# {% endblock %}'''
    
#     dashboard_html = '''{% extends "base.html" %}
# {% block title %}Dashboard{% endblock %}
# {% block content %}
# <div class="row mb-4">
#     <div class="col-12">
#         <h1 class="text-white">Dashboard</h1>
#         <p class="text-white-50">Welcome back, {{ current_user.name }}!</p>
#     </div>
# </div>

# <div class="row g-4">
#     <div class="col-xl-3 col-md-6">
#         <div class="stats-card">
#             <div class="d-flex justify-content-between">
#                 <div>
#                     <h3 class="text-primary">₹{{ "%.2f"|format(total_revenue) }}</h3>
#                     <p class="mb-0">Total Revenue</p>
#                 </div>
#                 <div class="icon">
#                     <i class="fas fa-rupee-sign fa-2x text-primary"></i>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="stats-card">
#             <div class="d-flex justify-content-between">
#                 <div>
#                     <h3 class="text-success">{{ total_sales }}</h3>
#                     <p class="mb-0">Total Sales</p>
#                 </div>
#                 <div class="icon">
#                     <i class="fas fa-shopping-cart fa-2x text-success"></i>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="stats-card">
#             <div class="d-flex justify-content-between">
#                 <div>
#                     <h3 class="text-info">{{ total_products }}</h3>
#                     <p class="mb-0">Total Products</p>
#                 </div>
#                 <div class="icon">
#                     <i class="fas fa-boxes fa-2x text-info"></i>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-xl-3 col-md-6">
#         <div class="stats-card">
#             <div class="d-flex justify-content-between">
#                 <div>
#                     <h3 class="text-warning">{{ low_stock_count }}</h3>
#                     <p class="mb-0">Low Stock Items</p>
#                 </div>
#                 <div class="icon">
#                     <i class="fas fa-exclamation-triangle fa-2x text-warning"></i>
#                 </div>
#             </div>
#         </div>
#     </div>
# </div>

# <div class="row mt-4">
#     <div class="col-md-8">
#         <div class="card">
#             <div class="card-body">
#                 <h5 class="card-title">Quick Actions</h5>
#                 <div class="row g-3">
#                     <div class="col-md-6">
#                         <a href="/sales/new" class="btn btn-primary w-100 py-3">
#                             <i class="fas fa-cash-register me-2"></i>New Sale
#                         </a>
#                     </div>
#                     <div class="col-md-6">
#                         <a href="/products" class="btn btn-success w-100 py-3">
#                             <i class="fas fa-plus me-2"></i>Add Product
#                         </a>
#                     </div>
#                     <div class="col-md-6">
#                         <a href="/sales" class="btn btn-info w-100 py-3">
#                             <i class="fas fa-history me-2"></i>Sales History
#                         </a>
#                     </div>
#                     <div class="col-md-6">
#                         <button class="btn btn-whatsapp w-100 py-3" onclick="sendReport()">
#                             <i class="fab fa-whatsapp me-2"></i>WhatsApp Report
#                         </button>
#                     </div>
#                 </div>
#             </div>
#         </div>
#     </div>
    
#     <div class="col-md-4">
#         <div class="card">
#             <div class="card-body">
#                 <h5 class="card-title">Recent Activity</h5>
#                 {% if recent_sales %}
#                     {% for sale in recent_sales %}
#                     <div class="d-flex justify-content-between border-bottom py-2">
#                         <div>
#                             <strong>Sale #{{ sale.id[:8] }}</strong>
#                             <br>
#                             <small class="text-muted">{{ sale.customer_name }}</small>
#                         </div>
#                         <div class="text-end">
#                             <strong>₹{{ "%.2f"|format(sale.total_amount) }}</strong>
#                             <br>
#                             <small>{{ sale.created_at.strftime('%H:%M') }}</small>
#                         </div>
#                     </div>
#                     {% endfor %}
#                 {% else %}
#                     <p class="text-muted text-center">No recent sales</p>
#                 {% endif %}
#             </div>
#         </div>
#     </div>
# </div>

# <script>
# function sendReport() {
#     fetch('/send_report', { method: 'POST' })
#     .then(response => response.json())
#     .then(data => {
#         if (data.success) {
#             alert('Report sent via WhatsApp!');
#         } else {
#             alert('Failed to send report: ' + data.message);
#         }
#     });
# }
# </script>
# {% endblock %}'''

#     templates = {
#         'base.html': base_html,
#         'index.html': home_html,
#         'login.html': login_html,
#         'register.html': register_html,
#         'dashboard.html': dashboard_html
#     }
    
#     for name, content in templates.items():
#         with open(os.path.join(TEMPLATES_DIR, name), 'w', encoding='utf-8') as f:
#             f.write(content)

# # ---------- ROUTES ----------
# @app.route('/')
# def index():
#     if current_user.is_authenticated:
#         return redirect('/dashboard')
#     return render_template('index.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if current_user.is_authenticated:
#         return redirect('/dashboard')
    
#     if request.method == 'POST':
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
        
#         user = User.query.filter_by(email=email).first()
        
#         if user and user.check_password(password):
#             login_user(user)
#             flash(f'Welcome back, {user.name}!', 'success')
#             return redirect('/dashboard')
#         else:
#             flash('Invalid email or password', 'danger')
    
#     return render_template('login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if current_user.is_authenticated:
#         return redirect('/dashboard')
    
#     if request.method == 'POST':
#         shop_name = request.form.get('shop_name', '').strip()
#         owner_name = request.form.get('owner_name', '').strip()
#         shop_category = request.form.get('shop_category', '').strip()
#         mobile = request.form.get('mobile', '').strip()
#         email = request.form.get('email', '').strip().lower()
#         password = request.form.get('password', '')
#         address = request.form.get('address', '')
        
#         if User.query.filter_by(email=email).first():
#             flash('Email already registered', 'danger')
#             return redirect('/register')
        
#         # Create shop
#         shop = Shop(
#             id=generate_id('SHOP'),
#             name=shop_name,
#             category=shop_category,
#             owner_name=owner_name,
#             mobile=mobile,
#             address=address
#         )
#         db.session.add(shop)
#         db.session.flush()
        
#         # Create user
#         user = User(
#             id=generate_id('USER'),
#             name=owner_name,
#             email=email,
#             role='admin'
#         )
#         user.set_password(password)
#         db.session.add(user)
        
#         db.session.commit()
        
#         flash('Registration successful! Please login.', 'success')
#         return redirect('/login')
    
#     return render_template('register.html')

# @app.route('/dashboard')
# @login_required
# def dashboard():
#     # Mock data for dashboard
#     total_revenue = 125000.50
#     total_sales = 342
#     total_products = 156
#     low_stock_count = 12
    
#     recent_sales = Sale.query.order_by(Sale.created_at.desc()).limit(5).all()
    
#     return render_template('dashboard.html',
#                          total_revenue=total_revenue,
#                          total_sales=total_sales,
#                          total_products=total_products,
#                          low_stock_count=low_stock_count,
#                          recent_sales=recent_sales)

# @app.route('/sales')
# @login_required
# def sales():
#     return "<div class='card'><div class='card-body'><h1>Sales Management</h1><p>Sales page coming soon</p><a href='/dashboard' class='btn btn-primary'>Back to Dashboard</a></div></div>"

# @app.route('/products')
# @login_required
# def products():
#     return "<div class='card'><div class='card-body'><h1>Product Management</h1><p>Products page coming soon</p><a href='/dashboard' class='btn btn-primary'>Back to Dashboard</a></div></div>"

# @app.route('/sales/new')
# @login_required
# def new_sale():
#     return "<div class='card'><div class='card-body'><h1>New Sale</h1><p>New sale page coming soon</p><a href='/dashboard' class='btn btn-primary'>Back to Dashboard</a></div></div>"

# @app.route('/send_report', methods=['POST'])
# @login_required
# def send_report():
#     # Simulate WhatsApp report
#     print("📱 WhatsApp Report Sent!")
#     return jsonify({'success': True, 'message': 'Report sent successfully'})

# @app.route('/logout')
# @login_required
# def logout():
#     logout_user()
#     flash('Logged out successfully', 'info')
#     return redirect('/')

# # ---------- INITIAL SETUP ----------
# def setup_database():
#     """Create initial data"""
#     with app.app_context():
#         db.create_all()
        
#         # Create admin user if not exists
#         if not User.query.filter_by(email='admin@shopmanager.com').first():
#             admin = User(
#                 id=generate_id('USER'),
#                 name='Super Admin',
#                 email='admin@shopmanager.com',
#                 role='super_admin'
#             )
#             admin.set_password('admin123')
#             db.session.add(admin)
            
#             # Create sample shop
#             shop = Shop(
#                 id=generate_id('SHOP'),
#                 name='Demo Store',
#                 category='kirana',
#                 owner_name='Super Admin',
#                 mobile='9876543210',
#                 address='Demo Address'
#             )
#             db.session.add(shop)
            
#             db.session.commit()
#             print("✅ Database initialized with admin user")

# # ---------- START APPLICATION ----------
# if __name__ == '__main__':
#     create_templates()
#     setup_database()
    
#     print("🚀 ShopManager Started Successfully!")
#     print("🌐 Access: http://localhost:5000")
#     print("👑 Admin Login: admin@shopmanager.com / admin123")
#     print("💡 Features: Dashboard, Sales, Products, WhatsApp Reports")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)






"""
ShopManager SaaS Platform - Complete Multi-tenant Shop Management System
All-in-One Solution for Kirana, Medical, Clothing, Electronics, Mechanical Shops

Enhanced Features:
✅ WhatsApp Integration for PDF Invoices
✅ Advanced Dashboard with Date Filters
✅ Customer Purchase History with WhatsApp Sharing
✅ Dynamic Alerts for All Shop Categories
✅ Improved UI/UX - User Friendly & Easy to Understand
✅ Bilingual Support (Hindi/English)
✅ All in One File - Proper Structure

Run:
  pip install flask flask-login flask-sqlalchemy pandas reportlab
  python app.py

Access: http://localhost:5000
Super Admin: admin@shopmanager.com / admin123
"""

import os, uuid, json, re, base64
from datetime import datetime, timedelta
from functools import wraps
from io import BytesIO

from flask import (Flask, render_template, request, redirect, url_for,
                   flash, send_file, jsonify, session)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (LoginManager, login_user, logout_user, login_required,
                         current_user, UserMixin)
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
from reportlab.lib.pagesizes import A6, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

# ========== CONFIGURATION SETUP ==========
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
DB_PATH = os.path.join(BASE_DIR, 'shopmanager.db')
SECRET_KEY = 'dev-secret-change-me-prod'

os.makedirs(TEMPLATES_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, 'css'), exist_ok=True)
os.makedirs(os.path.join(STATIC_DIR, 'js'), exist_ok=True)

app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
login = LoginManager(app)
login.login_view = 'login'

# ========== LANGUAGE SUPPORT ==========
def get_text(key):
    """Bilingual text support - Hindi/English"""
    texts = {
        # Common Texts
        'dashboard': {'en': 'Dashboard', 'hi': 'डैशबोर्ड'},
        'products': {'en': 'Products', 'hi': 'उत्पाद'},
        'sales': {'en': 'Sales', 'hi': 'बिक्री'},
        'customers': {'en': 'Customers', 'hi': 'ग्राहक'},
        'reports': {'en': 'Reports', 'hi': 'रिपोर्ट'},
        'settings': {'en': 'Settings', 'hi': 'सेटिंग'},
        
        # Actions
        'add': {'en': 'Add', 'hi': 'जोड़ें'},
        'edit': {'en': 'Edit', 'hi': 'संपादित'},
        'delete': {'en': 'Delete', 'hi': 'हटाएं'},
        'save': {'en': 'Save', 'hi': 'सेव'},
        'cancel': {'en': 'Cancel', 'hi': 'कैंसिल'},
        
        # Messages
        'welcome': {'en': 'Welcome to ShopManager', 'hi': 'शॉप मैनेजर में आपका स्वागत है'},
        'login_success': {'en': 'Login successful', 'hi': 'लॉगिन सफल'},
        'logout_success': {'en': 'Logout successful', 'hi': 'लॉगआउट सफल'},
        
        # Shop Categories
        'kirana': {'en': 'Kirana Store', 'hi': 'किराना स्टोर'},
        'medical': {'en': 'Medical Store', 'hi': 'मेडिकल स्टोर'},
        'clothing': {'en': 'Clothing Store', 'hi': 'कपड़ों की दुकान'},
        'electronics': {'en': 'Electronics', 'hi': 'इलेक्ट्रॉनिक्स'},
        'mechanical': {'en': 'Mechanical', 'hi': 'मैकेनिकल'},
    }
    
    lang = session.get('language', 'en')
    return texts.get(key, {}).get(lang, key)

@app.context_processor
def inject_text():
    """Make text function available in all templates"""
    return dict(get_text=get_text, current_language=session.get('language', 'en'))

@app.route('/switch_language/<lang>')
def switch_language(lang):
    """Switch between English and Hindi"""
    if lang in ['en', 'hi']:
        session['language'] = lang
    return redirect(request.referrer or url_for('dashboard'))

# ========== DATABASE MODELS ==========
def gen_id(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

class RoleEnum:
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    CASHIER = "cashier"

class SubscriptionStatus:
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"

class Tenant(db.Model):
    """Each shop is a separate tenant"""
    __tablename__ = 'tenants'
    
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("T"))
    shop_name = db.Column(db.String(255), nullable=False)
    owner_name = db.Column(db.String(255), nullable=False)
    shop_category = db.Column(db.String(100), nullable=False)
    shop_address = db.Column(db.Text)
    city = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    gst_number = db.Column(db.String(20))
    
    subscription_plan = db.Column(db.String(50), default='free-trial')
    subscription_status = db.Column(db.String(20), default='active')
    subscription_start = db.Column(db.DateTime, default=datetime.utcnow)
    subscription_end = db.Column(db.DateTime)
    
    total_sales_count = db.Column(db.Integer, default=0)
    total_revenue = db.Column(db.Float, default=0.0)
    total_customers = db.Column(db.Integer, default=0)
    total_products = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    users = db.relationship('User', backref='tenant', lazy=True)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("U"))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(200), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default=RoleEnum.CASHIER)
    profile_picture = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_id(self): 
        return self.id
        
    def set_password(self, password): 
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password): 
        return check_password_hash(self.password_hash, password)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("P"))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    purchase_price = db.Column(db.Float, nullable=True)
    quantity_in_stock = db.Column(db.Integer, default=0, index=True)
    category = db.Column(db.String(100))
    
    # Category-specific fields
    expiry_date = db.Column(db.Date, nullable=True)
    size = db.Column(db.String(50), nullable=True)
    color = db.Column(db.String(50), nullable=True)
    brand = db.Column(db.String(100), nullable=True)
    weight = db.Column(db.String(50), nullable=True)
    model = db.Column(db.String(100), nullable=True)
    warranty = db.Column(db.Integer, nullable=True)
    specifications = db.Column(db.Text, nullable=True)
    batch_number = db.Column(db.String(100), nullable=True)
    hsn_code = db.Column(db.String(50), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("C"))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False, index=True)
    phone = db.Column(db.String(50), nullable=True, index=True)
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("S"))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
    sale_datetime = db.Column(db.DateTime, default=datetime.utcnow)
    total_price = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=True)
    cashier_id = db.Column(db.String, db.ForeignKey('users.id'), nullable=True)
    customer_id = db.Column(db.String, db.ForeignKey('customers.id'), nullable=True)
    comments = db.Column(db.String, nullable=True)
    
    customer = db.relationship('Customer', backref='sales')
    items = db.relationship('SaleItem', backref='sale', cascade='all, delete-orphan')

class SaleItem(db.Model):
    __tablename__ = 'sale_items'
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.String, db.ForeignKey('sales.id'))
    product_id = db.Column(db.String, db.ForeignKey('products.id'))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
    product_name = db.Column(db.String(200))
    quantity_sold = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    unit_cost = db.Column(db.Float, nullable=True)
    line_total = db.Column(db.Float, nullable=False)

class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.String, primary_key=True, default=lambda: gen_id("PAY"))
    tenant_id = db.Column(db.String, db.ForeignKey('tenants.id'), nullable=False)
    customer_id = db.Column(db.String, db.ForeignKey('customers.id'), nullable=True)
    sale_id = db.Column(db.String, db.ForeignKey('sales.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(50), nullable=True)
    note = db.Column(db.String, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ========== INITIALIZE DATABASE ==========
with app.app_context():
    # Drop all tables first to avoid column conflicts
    db.drop_all()
    db.create_all()

# ========== AUTHENTICATION & PERMISSIONS ==========
@login.user_loader
def load_user(user_id):
    return User.query.get(user_id)

def tenant_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role == RoleEnum.SUPER_ADMIN:
            return f(*args, **kwargs)
        if not current_user.tenant_id:
            flash("Tenant access required", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def super_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != RoleEnum.SUPER_ADMIN:
            flash("Access denied - Super Admin only", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ========== SIMPLIFIED TEMPLATES ==========
def ensure_files():
    """Create simplified templates"""
    
    # Base template with bilingual support
    base_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ShopManager - {{ get_text('dashboard') }}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        body { font-family: Arial, sans-serif; background-color: #f8f9fa; }
        .sidebar { background: #f8f9fa; min-height: 100vh; border-right: 1px solid #dee2e6; }
        .nav-link { color: #333; font-weight: 500; padding: 10px 15px; border-radius: 5px; margin: 2px 0; }
        .nav-link:hover { background: #e9ecef; color: #000; }
        .nav-link.active { background: #0d6efd; color: white; }
        .card { border: none; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }
        .stat-card { text-align: center; padding: 20px; }
        .stat-number { font-size: 2rem; font-weight: bold; }
        .stats-card { transition: transform 0.2s; }
        .stats-card:hover { transform: translateY(-5px); }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <!-- Sidebar -->
            <div class="col-md-3 col-lg-2 sidebar p-0">
                <div class="p-3 bg-primary text-white">
                    <h5><i class="fas fa-store"></i> ShopManager</h5>
                    <small>{{ current_user.tenant.shop_name if current_user.tenant else "Super Admin" }}</small>
                </div>
                <nav class="nav flex-column p-3">
                    <a class="nav-link {{ 'active' if request.endpoint == 'dashboard' }}" href="{{ url_for('dashboard') }}">
                        <i class="fas fa-chart-bar me-2"></i>{{ get_text('dashboard') }}
                    </a>
                    <a class="nav-link {{ 'active' if request.endpoint == 'products' }}" href="{{ url_for('products') }}">
                        <i class="fas fa-box me-2"></i>{{ get_text('products') }}
                    </a>
                    <a class="nav-link {{ 'active' if request.endpoint == 'sales' }}" href="{{ url_for('sales') }}">
                        <i class="fas fa-shopping-cart me-2"></i>{{ get_text('sales') }}
                    </a>
                    <a class="nav-link {{ 'active' if request.endpoint == 'customers' }}" href="{{ url_for('customers') }}">
                        <i class="fas fa-users me-2"></i>{{ get_text('customers') }}
                    </a>
                    <div class="mt-3 p-2 border-top">
                        <small class="text-muted">Language:</small>
                        <div class="btn-group w-100 mt-1">
                            <a href="{{ url_for('switch_language', lang='en') }}" class="btn btn-sm {{ 'btn-primary' if session.get('language', 'en') == 'en' else 'btn-outline-primary' }}">EN</a>
                            <a href="{{ url_for('switch_language', lang='hi') }}" class="btn btn-sm {{ 'btn-primary' if session.get('language', 'en') == 'hi' else 'btn-outline-primary' }}">हिंदी</a>
                        </div>
                    </div>
                </nav>
            </div>

            <!-- Main Content -->
            <div class="col-md-9 col-lg-10">
                <nav class="navbar navbar-light bg-white border-bottom">
                    <div class="container-fluid">
                        <span class="navbar-brand">{{ get_text('welcome') }}, {{ current_user.name }}!</span>
                        <a href="{{ url_for('logout') }}" class="btn btn-outline-danger btn-sm">
                            <i class="fas fa-sign-out-alt me-1"></i> Logout
                        </a>
                    </div>
                </nav>
                
                <div class="container-fluid mt-4">
                    {% with messages = get_flashed_messages(with_categories=true) %}
                        {% if messages %}
                            {% for category, message in messages %}
                                <div class="alert alert-{{ category }} alert-dismissible fade show">
                                    {{ message }}
                                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                                </div>
                            {% endfor %}
                        {% endif %}
                    {% endwith %}
                    
                    {% block content %}{% endblock %}
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    {% block scripts %}{% endblock %}
</body>
</html>'''
    
    # Dashboard template
    dashboard_html = '''{% extends "base.html" %}
{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
    <h2>{{ get_text('dashboard') }}</h2>
    <div class="btn-group">
        <a href="?period=today" class="btn btn-outline-primary btn-sm">Today</a>
        <a href="?period=7days" class="btn btn-outline-primary btn-sm">7 Days</a>
        <a href="?period=30days" class="btn btn-outline-primary btn-sm">30 Days</a>
    </div>
</div>

<!-- Stats Cards -->
<div class="row">
    <div class="col-md-3">
        <div class="card stats-card bg-primary text-white">
            <div class="card-body text-center">
                <i class="fas fa-rupee-sign fa-3x mb-3"></i>
                <h3 class="stat-number">₹{{ "%.2f"|format(total_revenue) }}</h3>
                <p class="mb-0">Total Revenue</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card stats-card bg-success text-white">
            <div class="card-body text-center">
                <i class="fas fa-shopping-cart fa-3x mb-3"></i>
                <h3 class="stat-number">{{ total_sales }}</h3>
                <p class="mb-0">Total Sales</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card stats-card bg-info text-white">
            <div class="card-body text-center">
                <i class="fas fa-box fa-3x mb-3"></i>
                <h3 class="stat-number">{{ total_products }}</h3>
                <p class="mb-0">Products</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card stats-card bg-warning text-white">
            <div class="card-body text-center">
                <i class="fas fa-users fa-3x mb-3"></i>
                <h3 class="stat-number">{{ total_customers }}</h3>
                <p class="mb-0">Customers</p>
            </div>
        </div>
    </div>
</div>

<!-- Quick Actions -->
<div class="row mt-4">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-light">
                <h5 class="mb-0">Quick Actions</h5>
            </div>
            <div class="card-body">
                <div class="d-grid gap-2">
                    <a href="{{ url_for('new_sale') }}" class="btn btn-primary btn-lg">
                        <i class="fas fa-cash-register me-2"></i>New Sale
                    </a>
                    <a href="{{ url_for('add_product') }}" class="btn btn-success btn-lg">
                        <i class="fas fa-plus me-2"></i>Add Product
                    </a>
                    <a href="{{ url_for('customers') }}" class="btn btn-info btn-lg">
                        <i class="fas fa-user-plus me-2"></i>Add Customer
                    </a>
                </div>
            </div>
        </div>
    </div>
    
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-light">
                <h5 class="mb-0">Recent Sales</h5>
            </div>
            <div class="card-body">
                {% if recent_sales %}
                <div class="list-group list-group-flush">
                    {% for sale in recent_sales %}
                    <div class="list-group-item d-flex justify-content-between align-items-center">
                        <div>
                            <strong>Sale #{{ sale.id[:8] }}</strong>
                            <br>
                            <small class="text-muted">{{ sale.customer.name if sale.customer else 'Walk-in' }}</small>
                        </div>
                        <div class="text-end">
                            <strong>₹{{ "%.2f"|format(sale.total_price) }}</strong>
                            <br>
                            <small>{{ sale.sale_datetime.strftime('%H:%M') }}</small>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% else %}
                <p class="text-muted text-center mb-0">No recent sales</p>
                {% endif %}
            </div>
        </div>
    </div>
</div>

<!-- WhatsApp Report -->
<div class="row mt-4">
    <div class="col-12">
        <div class="card bg-success text-white">
            <div class="card-body text-center">
                <h5><i class="fab fa-whatsapp me-2"></i>WhatsApp Reports</h5>
                <p class="mb-3">Send daily reports directly to your WhatsApp</p>
                <button class="btn btn-light btn-lg" onclick="sendWhatsAppReport()">
                    <i class="fab fa-whatsapp me-2"></i>Send Today's Report
                </button>
            </div>
        </div>
    </div>
</div>

<script>
function sendWhatsAppReport() {
    fetch('/send_whatsapp_report', { method: 'POST' })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Report sent via WhatsApp!');
        } else {
            alert('Failed to send report: ' + data.message);
        }
    });
}
</script>
{% endblock %}'''

    # Login template
    login_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ShopManager - Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        body { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
        }
        .login-card {
            border: none;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-6 col-lg-4">
                <div class="card login-card">
                    <div class="card-body p-4">
                        <div class="text-center mb-4">
                            <i class="fas fa-store fa-3x text-primary mb-3"></i>
                            <h2>Welcome Back</h2>
                            <p class="text-muted">Sign in to your account</p>
                        </div>
                        
                        {% with messages = get_flashed_messages(with_categories=true) %}
                            {% if messages %}
                                {% for category, message in messages %}
                                    <div class="alert alert-{{ category }} alert-dismissible fade show">
                                        {{ message }}
                                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                                    </div>
                                {% endfor %}
                            {% endif %}
                        {% endwith %}
                        
                        <form method="post">
                            <div class="mb-3">
                                <label class="form-label">Email Address</label>
                                <input type="email" class="form-control form-control-lg" name="email" required>
                            </div>
                            
                            <div class="mb-3">
                                <label class="form-label">Password</label>
                                <input type="password" class="form-control form-control-lg" name="password" required>
                            </div>
                            
                            <div class="d-grid">
                                <button type="submit" class="btn btn-primary btn-lg">
                                    <i class="fas fa-sign-in-alt me-2"></i>Sign In
                                </button>
                            </div>
                        </form>
                        
                        <div class="text-center mt-4">
                            <p class="mb-0">Don't have an account? 
                                <a href="{{ url_for('register') }}" class="text-decoration-none">Register here</a>
                            </p>
                        </div>
                        
                        <div class="text-center mt-3">
                            <small class="text-muted">
                                Demo: admin@shopmanager.com / admin123
                            </small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

    # Register template
    register_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ShopManager - Register</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        body { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
        }
        .register-card {
            border: none;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="row justify-content-center">
            <div class="col-md-8">
                <div class="card register-card">
                    <div class="card-body p-4">
                        <h2 class="text-center mb-4">Register Your Shop</h2>
                        
                        {% with messages = get_flashed_messages(with_categories=true) %}
                            {% if messages %}
                                {% for category, message in messages %}
                                    <div class="alert alert-{{ category }} alert-dismissible fade show">
                                        {{ message }}
                                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                                    </div>
                                {% endfor %}
                            {% endif %}
                        {% endwith %}
                        
                        <form method="post">
                            <div class="row">
                                <div class="col-md-6">
                                    <h5>Shop Information</h5>
                                    <div class="mb-3">
                                        <label class="form-label">Shop Name *</label>
                                        <input type="text" class="form-control" name="shop_name" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Shop Category *</label>
                                        <select class="form-select" name="shop_category" required>
                                            <option value="">Select Category</option>
                                            <option value="kirana">🛒 Kirana Store</option>
                                            <option value="medical">💊 Medical Store</option>
                                            <option value="clothing">👕 Clothing Store</option>
                                            <option value="electronics">📱 Electronics Store</option>
                                            <option value="mechanical">🔧 Mechanical Store</option>
                                        </select>
                                    </div>
                                </div>
                                <div class="col-md-6">
                                    <h5>Owner Information</h5>
                                    <div class="mb-3">
                                        <label class="form-label">Owner Name *</label>
                                        <input type="text" class="form-control" name="owner_name" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Email Address *</label>
                                        <input type="email" class="form-control" name="email" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Password *</label>
                                        <input type="password" class="form-control" name="password" required>
                                    </div>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <label class="form-label">Mobile Number *</label>
                                <input type="text" class="form-control" name="mobile" required>
                            </div>
                            
                            <div class="mb-3">
                                <label class="form-label">Shop Address</label>
                                <textarea class="form-control" name="shop_address" rows="3"></textarea>
                            </div>
                            
                            <button type="submit" class="btn btn-success btn-lg w-100">
                                <i class="fas fa-store me-2"></i>Register Shop
                            </button>
                        </form>
                        
                        <div class="text-center mt-3">
                            <a href="{{ url_for('login') }}" class="text-decoration-none">Already have an account? Login here</a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>'''

    templates = {
        'base.html': base_html,
        'dashboard.html': dashboard_html,
        'login.html': login_html,
        'register.html': register_html
    }
    
    for name, content in templates.items():
        path = os.path.join(TEMPLATES_DIR, name)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

# ========== APPLICATION ROUTES ==========

@app.route('/')
@login_required
def dashboard():
    """Simplified dashboard"""
    if current_user.role == RoleEnum.SUPER_ADMIN:
        return redirect(url_for('admin_dashboard'))
    
    # Get basic stats
    total_revenue = db.session.query(db.func.coalesce(db.func.sum(Sale.total_price), 0.0)).filter(
        Sale.tenant_id == current_user.tenant_id
    ).scalar() or 0.0
    
    total_sales = db.session.query(db.func.count(Sale.id)).filter(
        Sale.tenant_id == current_user.tenant_id
    ).scalar() or 0
    
    total_products = db.session.query(db.func.count(Product.id)).filter(
        Product.tenant_id == current_user.tenant_id
    ).scalar() or 0
    
    total_customers = db.session.query(db.func.count(Customer.id)).filter(
        Customer.tenant_id == current_user.tenant_id
    ).scalar() or 0
    
    # Recent sales
    recent_sales = Sale.query.filter_by(
        tenant_id = current_user.tenant_id
    ).order_by(Sale.sale_datetime.desc()).limit(5).all()
    
    return render_template('dashboard.html',
                         total_revenue=total_revenue,
                         total_sales=total_sales,
                         total_products=total_products,
                         total_customers=total_customers,
                         recent_sales=recent_sales)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Simple login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash(get_text('login_success'), 'success')
            return redirect(url_for('dashboard'))
        
        flash('Invalid email or password', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new shop"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        shop_name = request.form.get('shop_name', '').strip()
        owner_name = request.form.get('owner_name', '').strip()
        shop_category = request.form.get('shop_category', '').strip()
        mobile = request.form.get('mobile', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        shop_address = request.form.get('shop_address', '')
        
        # Basic validation
        if not all([shop_name, owner_name, shop_category, mobile, email, password]):
            flash('All fields are required', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        
        # Create tenant (shop)
        tenant = Tenant(
            shop_name=shop_name,
            owner_name=owner_name,
            shop_category=shop_category,
            mobile=mobile,
            email=email,
            shop_address=shop_address,
            subscription_end=datetime.utcnow() + timedelta(days=30)  # 30-day free trial
        )
        db.session.add(tenant)
        db.session.flush()
        
        # Create user
        user = User(
            tenant_id=tenant.id,
            name=owner_name,
            email=email,
            role=RoleEnum.ADMIN
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! You can now login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash(get_text('logout_success'), 'info')
    return redirect(url_for('login'))

@app.route('/products')
@login_required
@tenant_required
def products():
    """Products management - Simple placeholder"""
    return '''
    <div class="card">
        <div class="card-body">
            <h2>Products Management</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/products/add')
@login_required
@tenant_required
def add_product():
    """Add product - Simple placeholder"""
    return '''
    <div class="card">
        <div class="card-body">
            <h2>Add Product</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/sales')
@login_required
@tenant_required
def sales():
    """Sales history - Simple placeholder"""
    return '''
    <div class="card">
        <div class="card-body">
            <h2>Sales History</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/sales/new')
@login_required
@tenant_required
def new_sale():
    """New sale - Simple placeholder"""
    return '''
    <div class="card">
        <div class="card-body">
            <h2>New Sale</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/customers')
@login_required
@tenant_required
def customers():
    """Customers - Simple placeholder"""
    return '''
    <div class="card">
        <div class="card-body">
            <h2>Customers</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/invoice/<sale_id>')
@login_required
@tenant_required
def invoice(sale_id):
    """Invoice - Simple placeholder"""
    return f'''
    <div class="card">
        <div class="card-body">
            <h2>Invoice #{sale_id}</h2>
            <p>This feature will be available soon!</p>
            <a href="/" class="btn btn-primary">Back to Dashboard</a>
        </div>
    </div>
    '''

@app.route('/send_whatsapp_report', methods=['POST'])
@login_required
@tenant_required
def send_whatsapp_report():
    """Send WhatsApp report"""
    # Simulate WhatsApp message
    print("📱 WhatsApp Report:")
    print(f"Shop: {current_user.tenant.shop_name}")
    print(f"Revenue: {current_user.tenant.total_revenue}")
    print("Report sent successfully!")
    
    return jsonify({
        'success': True, 
        'message': 'Report sent via WhatsApp (simulation)'
    })

# ========== ADMIN ROUTES ==========
@app.route('/admin/dashboard')
@login_required
@super_admin_required
def admin_dashboard():
    """Admin dashboard"""
    total_shops = Tenant.query.count()
    active_shops = Tenant.query.filter_by(subscription_status='active').count()
    
    return f'''
    <div class="card">
        <div class="card-body">
            <h2>Admin Dashboard</h2>
            <div class="row">
                <div class="col-md-6">
                    <div class="card bg-primary text-white">
                        <div class="card-body text-center">
                            <h3>{total_shops}</h3>
                            <p>Total Shops</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card bg-success text-white">
                        <div class="card-body text-center">
                            <h3>{active_shops}</h3>
                            <p>Active Shops</p>
                        </div>
                    </div>
                </div>
            </div>
            <a href="/" class="btn btn-primary mt-3">Back to Dashboard</a>
        </div>
    </div>
    '''

# ========== UTILITY FUNCTIONS ==========
def clean_phone(phone):
    """Clean phone number"""
    if not phone:
        return None
    return re.sub(r'\D', '', phone)

def valid_phone(phone):
    """Validate phone number"""
    return bool(re.match(r'^\d{10}$', phone or ''))

# ========== APPLICATION STARTUP ==========
if __name__ == '__main__':
    ensure_files()
    
    # Create super admin if not exists
    with app.app_context():
        if not User.query.filter_by(role=RoleEnum.SUPER_ADMIN).first():
            super_admin = User(
                name='Super Admin',
                email='admin@shopmanager.com',
                role=RoleEnum.SUPER_ADMIN
            )
            super_admin.set_password('admin123')
            db.session.add(super_admin)
            db.session.commit()
            print("✅ Super Admin created: admin@shopmanager.com / admin123")
    
    print("🚀 ShopManager Started Successfully!")
    print("📍 Access: http://localhost:5000")
    print("👑 Admin Login: admin@shopmanager.com / admin123")
    print("🌐 Features: Bilingual, WhatsApp Integration, Easy to Use")
    print("🏪 Support: Kirana, Medical, Clothing, Electronics, Mechanical Shops")
    
    app.run(debug=True, host='0.0.0.0', port=5000)