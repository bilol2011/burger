from flask import Flask, render_template, request, jsonify, redirect, url_for, session, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from werkzeug.security import generate_password_hash, check_password_hash
import requests
import os

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = 'secret-key-for-restaurant-app'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///restaurant.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Admin Access Control
class MyAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login', next=request.url))

class MyModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('login', next=request.url))

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    image_url = db.Column(db.String(200))

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    persons = db.Column(db.String(10), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='Kutilmoqda') # Kutilmoqda, Tasdiqlandi, Bekor qilindi

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Admin Required Decorator
from functools import wraps
from flask import abort

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function

# Telegram Bot Config
TELEGRAM_BOT_TOKEN = 'YOUR_BOT_TOKEN' # User should replace this
TELEGRAM_CHAT_ID = 'YOUR_CHAT_ID'     # User should replace this

def send_telegram_message(message):
    if TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN':
        print(f"DEBUG: Telegram Message: {message}")
        return True
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending telegram message: {e}")
        return False

# Routes
@app.route('/')
def index():
    categories = ['Burgers', 'Pizzas', 'Steaks', 'Salads', 'Beverages', 'Desserts']
    products = Product.query.all()
    return render_template('index.html', products=products, categories=categories)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists'}), 400
        
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Registration successful'})
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username')
        password = data.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return jsonify({'success': True, 'message': 'Login successful'})
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/book-table', methods=['POST'])
def book_table():
    data = request.form
    name = data.get('name')
    phone = data.get('phone')
    email = data.get('email')
    persons = data.get('persons')
    date = data.get('date')
    
    # Save to database
    booking = Booking(name=name, phone=phone, email=email, persons=persons, date=date)
    db.session.add(booking)
    db.session.commit()
    
    message = f"<b>🆕 Yangi Buyurtma (Stol band qilish)</b>\n\n" \
              f"👤 Ism: {name}\n" \
              f"📞 Tel: {phone}\n" \
              f"📧 Email: {email}\n" \
              f"👥 Kishilar soni: {persons}\n" \
              f"📅 Sana: {date}"
    
    success = send_telegram_message(message)
    if success:
        return jsonify({'success': True, 'message': 'Stol muvaffaqiyatli band qilindi!'})
    else:
        return jsonify({'success': False, 'message': 'Xatolik yuz berdi.'}), 500

# Admin Routes
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    products_count = Product.query.count()
    users_count = User.query.count()
    bookings_count = Booking.query.count()
    return render_template('admin/dashboard.html', 
                          products_count=products_count, 
                          users_count=users_count, 
                          bookings_count=bookings_count)

@app.route('/admin/bookings')
@login_required
@admin_required
def admin_bookings():
    bookings = Booking.query.order_by(Booking.id.desc()).all()
    return render_template('admin/bookings.html', bookings=bookings)

@app.route('/admin/booking/delete/<int:id>')
@login_required
@admin_required
def delete_booking(id):
    booking = Booking.query.get_or_404(id)
    db.session.delete(booking)
    db.session.commit()
    return redirect(url_for('admin_bookings'))

@app.route('/admin/booking/status/<int:id>/<string:status>')
@login_required
@admin_required
def update_booking_status(id, status):
    booking = Booking.query.get_or_404(id)
    booking.status = status
    db.session.commit()
    return redirect(url_for('admin_bookings'))

@app.route('/admin/products')
@login_required
@admin_required
def admin_products():
    products = Product.query.all()
    return render_template('admin/products.html', products=products)

@app.route('/admin/product/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        category = request.form.get('category')
        image_url = request.form.get('image_url')
        
        new_product = Product(name=name, description=description, price=price, category=category, image_url=image_url)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('admin_products'))
    return render_template('admin/edit_product.html', product=None)

@app.route('/admin/product/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.category = request.form.get('category')
        product.image_url = request.form.get('image_url')
        db.session.commit()
        return redirect(url_for('admin_products'))
    return render_template('admin/edit_product.html', product=product)

@app.route('/admin/product/delete/<int:id>')
@login_required
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('admin_products'))

# Seed Products
def seed_db():
    # Create Admin if not exists
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@viva.uz',
            password=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)

    if Product.query.first():
        db.session.commit()
        return
    
    menu_items = [
        # Burgers
        ('Classic Beef', 'Juicy beef patty with lettuce, tomato, and secret sauce', 12.00, 'Burgers', 'static/images/b1.png'),
        ('Cheese Explosion', 'Double patty with melted cheddar and mozzarella', 15.00, 'Burgers', 'static/images/b2.png'),
        ('BBQ Bacon Burger', 'Smoky bacon with BBQ sauce and onion rings', 16.50, 'Burgers', 'static/images/b3.png'),
        ('Spicy Zinger', 'Crispy chicken with spicy mayo and jalapeños', 11.00, 'Burgers', 'static/images/b4.png'),
        ('Vegan Garden', 'Plant-based patty with fresh avocado and sprouts', 13.50, 'Burgers', 'static/images/b5.png'),
        
        # Pizzas
        ('Margherita Supreme', 'Fresh basil, tomatoes, and premium mozzarella', 18.00, 'Pizzas', 'static/images/p1.png'),
        ('Pepperoni Feast', 'Double layer of spicy pepperoni and cheese', 21.00, 'Pizzas', 'static/images/p2.png'),
        ('Quattro Formaggi', 'Four types of Italian cheese with garlic oil', 23.00, 'Pizzas', 'static/images/p3.png'),
        ('BBQ Chicken Pizza', 'Grilled chicken, red onions, and sweet BBQ base', 22.00, 'Pizzas', 'static/images/p4.png'),
        ('Truffle Mushroom', 'Wild mushrooms with truffle oil and herbs', 25.00, 'Pizzas', 'static/images/p5.png'),
        
        # Steaks
        ('Ribeye Steak', '300g premium ribeye cooked to perfection', 45.00, 'Steaks', 'static/images/s1.png'),
        ('Filet Mignon', 'Tenderloin with red wine reduction sauce', 52.00, 'Steaks', 'static/images/s2.png'),
        ('T-Bone Special', 'Large cut for meat lovers with herb butter', 48.00, 'Steaks', 'static/images/s3.png'),
        ('Sirloin Garlic', 'Sirloin steak topped with roasted garlic', 38.00, 'Steaks', 'static/images/s4.png'),
        ('Lamb Chops', 'Grilled lamb steaks with rosemary and mint', 42.00, 'Steaks', 'static/images/s5.png'),
        
        # Salads
        ('Caesar Deluxe', 'Classic caesar with grilled chicken and parmesan', 14.00, 'Salads', 'static/images/sl1.png'),
        ('Greek Fresh', 'Feta cheese, olives, and cucumber with lemon oil', 12.00, 'Salads', 'static/images/sl2.png'),
        ('Quinoa Power', 'Quinoa, kale, pomegranate, and nuts', 15.50, 'Salads', 'static/images/sl3.png'),
        ('Shrimp Avocado', 'Boiled shrimps with fresh avocado and greens', 18.00, 'Salads', 'static/images/sl4.png'),
        ('Burrata Bowl', 'Creamy burrata with cherry tomatoes and pesto', 20.00, 'Salads', 'static/images/sl5.png'),
        
        # Beverages
        ('Mint Lemonade', 'Freshly squeezed lemons with mint leaves', 5.00, 'Beverages', 'static/images/d1.png'),
        ('Iced Caramel Latte', 'Cold brew with rich caramel and milk', 6.50, 'Beverages', 'static/images/d2.png'),
        ('Berry Smoothie', 'Mix of strawberry, blueberry, and raspberry', 7.50, 'Beverages', 'static/images/d3.png'),
        ('Classic Cola', 'Chilled classic cola with ice', 3.00, 'Beverages', 'static/images/d4.png'),
        ('Green Tea Matcha', 'Premium matcha with almond milk', 6.00, 'Beverages', 'static/images/d5.png'),
        
        # Desserts
        ('Tiramisu', 'Italian coffee-flavored dessert', 9.00, 'Desserts', 'static/images/ds1.png'),
        ('Lava Cake', 'Warm chocolate cake with molten center', 11.00, 'Desserts', 'static/images/ds2.png'),
        ('Cheesecake', 'New York style cheesecake with berry coulis', 10.00, 'Desserts', 'static/images/ds3.png'),
        ('Apple Crumble', 'Baked apples with cinnamon and oat topping', 8.50, 'Desserts', 'static/images/ds4.png'),
        ('Macaron Set', 'Box of 5 colorful French macarons', 12.00, 'Desserts', 'static/images/ds5.png'),
    ]
    
    for name, desc, price, cat, img in menu_items:
        product = Product(name=name, description=desc, price=price, category=cat, image_url=img)
        db.session.add(product)
    
    db.session.commit()

# Initialize Flask-Admin
from flask_admin.theme import Bootstrap4Theme
admin = Admin(app, name='Viva Burger Admin', theme=Bootstrap4Theme(), index_view=MyAdminIndexView())
admin.add_view(MyModelView(User, db.session, name='Foydalanuvchilar'))
admin.add_view(MyModelView(Product, db.session, name='Taomlar'))
admin.add_view(MyModelView(Booking, db.session, name='Buyurtmalar'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_db()
    app.run(debug=True)
