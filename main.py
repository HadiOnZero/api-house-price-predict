from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime, date, time
import os
import json
from typing import Dict, List, Optional

app = Flask(__name__)
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(basedir, "bengkel.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 'oli' atau 'sparepart'
    type = db.Column(db.String(50), nullable=False)
    brand = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    unit = db.Column(db.String(20), default='pcs')
    description = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Fields khusus untuk oli
    viscosity = db.Column(db.String(20))  # contoh: "20W-50"
    capacity = db.Column(db.String(20))   # contoh: "1L"
    vehicle_type = db.Column(db.String(100))  # motor, mobil
    
    # Fields khusus untuk sparepart
    vehicle_model = db.Column(db.String(100))  # Honda Beat, Yamaha Mio, dll
    part_number = db.Column(db.String(50))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'type': self.type,
            'brand': self.brand,
            'price': self.price,
            'stock': self.stock,
            'unit': self.unit,
            'description': self.description,
            'image_url': self.image_url,
            'viscosity': self.viscosity,
            'capacity': self.capacity,
            'vehicle_type': self.vehicle_type,
            'vehicle_model': self.vehicle_model,
            'part_number': self.part_number,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Employee(db.Model):
    __tablename__ = 'employees'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    position = db.Column(db.String(100))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    face_encoding = db.Column(db.Text)  # JSON string of face encoding
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    attendances = db.relationship('Attendance', backref='employee', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'name': self.name,
            'department': self.department,
            'position': self.position,
            'email': self.email,
            'phone': self.phone,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Attendance(db.Model):
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(50), db.ForeignKey('employees.employee_id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    check_in_time = db.Column(db.Time)
    check_out_time = db.Column(db.Time)
    status = db.Column(db.String(20), default='hadir')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'name': self.name,
            'date': self.date.isoformat() if self.date else None,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'check_out_time': self.check_out_time.isoformat() if self.check_out_time else None,
            'status': self.status,
            'work_duration': self.calculate_work_duration(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def calculate_work_duration(self):
        """Calculate work duration in hours"""
        if self.check_in_time and self.check_out_time:
            check_in = datetime.combine(date.min, self.check_in_time)
            check_out = datetime.combine(date.min, self.check_out_time)
            duration = check_out - check_in
            return round(duration.total_seconds() / 3600, 2)
        return 0

# Routes

@app.route('/')
def index():
    return jsonify({
        'message': 'API Database Sparepart & Oli Bengkel + Face Recognition Attendance',
        'version': '2.0.0',
        'endpoints': {
            # Product endpoints
            'GET /api/products': 'Get all products',
            'GET /api/products/<id>': 'Get product by ID',
            'POST /api/products': 'Create new product',
            'PUT /api/products/<id>': 'Update product',
            'DELETE /api/products/<id>': 'Delete product',
            'GET /api/products/category/<category>': 'Get products by category',
            'GET /api/products/search': 'Search products',
            'GET /api/products/low-stock': 'Get low stock products',
            # Employee endpoints
            'GET /api/employees': 'Get all employees',
            'POST /api/employees': 'Create new employee',
            'GET /api/employees/<employee_id>': 'Get employee by ID',
            'PUT /api/employees/<employee_id>': 'Update employee',
            # Attendance endpoints
            'GET /api/attendance': 'Get attendance records',
            'POST /api/attendance': 'Mark attendance',
            'GET /api/attendance/today': 'Get today attendance',
            'GET /api/attendance/report': 'Get attendance report'
        }
    })

@app.route('/api/products', methods=['GET'])
def get_all_products():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        category = request.args.get('category')
        
        query = Product.query
        
        if category:
            query = query.filter_by(category=category)
        
        products = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [product.to_dict() for product in products.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': products.total,
                'pages': products.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        return jsonify({
            'success': True,
            'data': product.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()
        
        # Validasi required fields
        required_fields = ['name', 'category', 'type', 'brand', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Field {field} is required'}), 400
        
        product = Product(
            name=data['name'],
            category=data['category'],
            type=data['type'],
            brand=data['brand'],
            price=data['price'],
            stock=data.get('stock', 0),
            unit=data.get('unit', 'pcs'),
            description=data.get('description'),
            image_url=data.get('image_url'),
            viscosity=data.get('viscosity'),
            capacity=data.get('capacity'),
            vehicle_type=data.get('vehicle_type'),
            vehicle_model=data.get('vehicle_model'),
            part_number=data.get('part_number')
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product created successfully',
            'data': product.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        data = request.get_json()
        
        # Update fields jika ada dalam request
        for field in ['name', 'category', 'type', 'brand', 'price', 'stock', 'unit', 
                     'description', 'image_url', 'viscosity', 'capacity', 'vehicle_type',
                     'vehicle_model', 'part_number']:
            if field in data:
                setattr(product, field, data[field])
        
        product.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product updated successfully',
            'data': product.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Product deleted successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/category/<category>', methods=['GET'])
def get_products_by_category(category):
    try:
        if category not in ['oli', 'sparepart']:
            return jsonify({'success': False, 'error': 'Invalid category'}), 400
        
        products = Product.query.filter_by(category=category).all()
        
        return jsonify({
            'success': True,
            'data': [product.to_dict() for product in products]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/search', methods=['GET'])
def search_products():
    try:
        query = request.args.get('q', '')
        category = request.args.get('category')
        brand = request.args.get('brand')
        
        search_query = Product.query
        
        if query:
            search_query = search_query.filter(
                Product.name.contains(query) | 
                Product.description.contains(query) |
                Product.vehicle_model.contains(query)
            )
        
        if category:
            search_query = search_query.filter_by(category=category)
        
        if brand:
            search_query = search_query.filter_by(brand=brand)
        
        products = search_query.all()
        
        return jsonify({
            'success': True,
            'data': [product.to_dict() for product in products]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/low-stock', methods=['GET'])
def get_low_stock_products():
    try:
        threshold = request.args.get('threshold', 5, type=int)
        products = Product.query.filter(Product.stock <= threshold).all()
        
        return jsonify({
            'success': True,
            'data': [product.to_dict() for product in products]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Employee Management Routes
@app.route('/api/employees', methods=['GET'])
def get_employees():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        department = request.args.get('department')
        is_active = request.args.get('is_active', type=lambda x: x.lower() == 'true' if x else None)
        
        query = Employee.query
        
        if department:
            query = query.filter_by(department=department)
        
        if is_active is not None:
            query = query.filter_by(is_active=is_active)
        
        employees = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [emp.to_dict() for emp in employees.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': employees.total,
                'pages': employees.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/employees', methods=['POST'])
def create_employee():
    try:
        data = request.get_json()
        
        required_fields = ['employee_id', 'name']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Field {field} is required'}), 400
        
        employee = Employee(
            employee_id=data['employee_id'],
            name=data['name'],
            department=data.get('department', ''),
            position=data.get('position', ''),
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(employee)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Employee created successfully',
            'data': employee.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/employees/<employee_id>', methods=['GET'])
def get_employee(employee_id):
    try:
        employee = Employee.query.filter_by(employee_id=employee_id).first()
        if not employee:
            return jsonify({'success': False, 'error': 'Employee not found'}), 404
        
        return jsonify({
            'success': True,
            'data': employee.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/employees/<employee_id>', methods=['PUT'])
def update_employee(employee_id):
    try:
        employee = Employee.query.filter_by(employee_id=employee_id).first()
        if not employee:
            return jsonify({'success': False, 'error': 'Employee not found'}), 404
        
        data = request.get_json()
        
        for field in ['name', 'department', 'position', 'email', 'phone', 'is_active']:
            if field in data:
                setattr(employee, field, data[field])
        
        employee.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Employee updated successfully',
            'data': employee.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# Attendance Routes
@app.route('/api/attendance', methods=['POST'])
def mark_attendance():
    try:
        data = request.get_json()
        
        required_fields = ['employee_id', 'name']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Field {field} is required'}), 400
        
        employee_id = data['employee_id']
        name = data['name']
        date_str = data.get('date')
        check_in_time = data.get('check_in_time')
        check_out_time = data.get('check_out_time')
        
        # Parse date
        if date_str:
            attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        else:
            attendance_date = date.today()
        
        # Check if attendance record exists for today
        existing_record = Attendance.query.filter_by(
            employee_id=employee_id,
            date=attendance_date
        ).first()
        
        if existing_record:
            # Update check-out time
            if check_out_time:
                existing_record.check_out_time = datetime.strptime(check_out_time, '%H:%M:%S').time()
            existing_record.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Check-out recorded successfully',
                'data': existing_record.to_dict()
            })
        else:
            # Create new attendance record
            attendance = Attendance(
                employee_id=employee_id,
                name=name,
                date=attendance_date,
                check_in_time=datetime.strptime(check_in_time, '%H:%M:%S').time() if check_in_time else datetime.now().time(),
                check_out_time=datetime.strptime(check_out_time, '%H:%M:%S').time() if check_out_time else None
            )
            
            db.session.add(attendance)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Check-in recorded successfully',
                'data': attendance.to_dict()
            }), 201
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    try:
        employee_id = request.args.get('employee_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        query = Attendance.query.join(Employee)
        
        if employee_id:
            query = query.filter(Attendance.employee_id == employee_id)
        
        if start_date:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(Attendance.date >= start_date_obj)
        
        if end_date:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(Attendance.date <= end_date_obj)
        
        attendance_records = query.order_by(Attendance.date.desc()).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'success': True,
            'data': [record.to_dict() for record in attendance_records.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': attendance_records.total,
                'pages': attendance_records.pages
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/attendance/today', methods=['GET'])
def get_today_attendance():
    try:
        today = date.today()
        
        attendance_records = Attendance.query.filter_by(date=today).all()
        
        return jsonify({
            'success': True,
            'data': [record.to_dict() for record in attendance_records],
            'date': today.isoformat(),
            'total_records': len(attendance_records)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

def init_sample_data():
    """Initialize database with sample data"""
    sample_products = [
        {
            'name': 'Oli Mesin Castrol GTX 20W-50',
            'category': 'oli',
            'type': 'oli_mesin',
            'brand': 'Castrol',
            'price': 85000,
            'stock': 25,
            'unit': 'liter',
            'viscosity': '20W-50',
            'capacity': '1L',
            'vehicle_type': 'motor,mobil',
            'description': 'Oli mesin berkualitas tinggi untuk perlindungan maksimal'
        },
        {
            'name': 'Filter Oli Honda Beat',
            'category': 'sparepart',
            'type': 'filter',
            'brand': 'Honda',
            'price': 35000,
            'stock': 15,
            'unit': 'pcs',
            'vehicle_model': 'Honda Beat',
            'part_number': '15410-KVB-901',
            'description': 'Filter oli original Honda untuk Beat'
        },
        {
            'name': 'Kampas Rem Depan Yamaha Mio',
            'category': 'sparepart',
            'type': 'kampas_rem',
            'brand': 'Yamaha',
            'price': 45000,
            'stock': 20,
            'unit': 'set',
            'vehicle_model': 'Yamaha Mio',
            'part_number': '5TL-W0045-00',
            'description': 'Kampas rem depan original Yamaha Mio'
        },
        {
            'name': 'Oli Transmisi Yamalube Gear Oil',
            'category': 'oli',
            'type': 'oli_transmisi',
            'brand': 'Yamalube',
            'price': 25000,
            'stock': 30,
            'unit': 'ml',
            'capacity': '120ml',
            'vehicle_type': 'motor',
            'description': 'Oli transmisi khusus untuk motor Yamaha'
        }
    ]
    
    for product_data in sample_products:
        if not Product.query.filter_by(name=product_data['name']).first():
            product = Product(**product_data)
            db.session.add(product)
    
    try:
        db.session.commit()
        print("Sample data initialized successfully!")
    except Exception as e:
        db.session.rollback()
        print(f"Error initializing sample data: {e}")

def init_sample_employees():
    """Initialize database with sample employee data"""
    sample_employees = [
        {
            'employee_id': 'EMP001',
            'name': 'Budi Santoso',
            'department': 'Teknik',
            'position': 'Mekanik Senior',
            'email': 'budi@bengkel.com',
            'phone': '081234567890'
        },
        {
            'employee_id': 'EMP002',
            'name': 'Siti Nurhaliza',
            'department': 'Administrasi',
            'position': 'Admin',
            'email': 'siti@bengkel.com',
            'phone': '081234567891'
        },
        {
            'employee_id': 'EMP003',
            'name': 'Ahmad Rahman',
            'department': 'Teknik',
            'position': 'Mekanik',
            'email': 'ahmad@bengkel.com',
            'phone': '081234567892'
        }
    ]
    
    for employee_data in sample_employees:
        if not Employee.query.filter_by(employee_id=employee_data['employee_id']).first():
            employee = Employee(**employee_data)
            db.session.add(employee)
    
    try:
        db.session.commit()
        print("Sample employee data initialized successfully!")
    except Exception as e:
        db.session.rollback()
        print(f"Error initializing sample employee data: {e}")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_sample_data()
        init_sample_employees()
    
    print("=" * 60)
    print("BENGKEL API SERVER + FACE RECOGNITION ATTENDANCE")
    print("=" * 60)
    print("Server starting on http://0.0.0.0:3000")
    print("\nAvailable endpoints:")
    print("\n📦 PRODUCT ENDPOINTS:")
    print("  GET    /api/products - Get all products")
    print("  POST   /api/products - Create product")
    print("  GET    /api/products/{id} - Get product by ID")
    print("  PUT    /api/products/{id} - Update product")
    print("  DELETE /api/products/{id} - Delete product")
    print("  GET    /api/products/category/{category} - Get by category")
    print("  GET    /api/products/search?q={query} - Search products")
    print("  GET    /api/products/low-stock?threshold={number} - Low stock products")
    
    print("\n👥 EMPLOYEE ENDPOINTS:")
    print("  GET    /api/employees - Get all employees")
    print("  POST   /api/employees - Create employee")
    print("  GET    /api/employees/{employee_id} - Get employee by ID")
    print("  PUT    /api/employees/{employee_id} - Update employee")
    
    print("\n📊 ATTENDANCE ENDPOINTS:")
    print("  GET    /api/attendance - Get attendance records")
    print("  POST   /api/attendance - Mark attendance")
    print("  GET    /api/attendance/today - Get today attendance")
    print("  GET    /api/attendance/report - Get attendance report")
    
    print("\n🤖 FACE RECOGNITION:")
    print("  Run: python face-recognition.py")
    print("  Run: python absen.py")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=3000)