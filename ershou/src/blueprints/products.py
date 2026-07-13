from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from src.models.database import db, User, Product, Order, Category
import os
import uuid
import json

def parse_images(images_str):
    if not images_str or images_str == '[]':
        return []
    if images_str.startswith('['):
        try:
            result = json.loads(images_str)
            if isinstance(result, list):
                return [img.replace('\\', '/') for img in result]
            return []
        except Exception as e:
            with open('parse_error.log', 'a') as f:
                f.write(f"JSON parse error: {e}, input: {repr(images_str)}\n")
            return []
    return images_str.split(',')

products_bp = Blueprint('products', __name__)

def allowed_file(filename):
    from src.config import Config
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@products_bp.route('/')
def index():
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    products = Product.query.join(User).join(Category).filter(Product.status == 'available').order_by(Product.created_at.desc()).offset(offset).limit(per_page).all()
    
    total = Product.query.filter(Product.status == 'available').count()
    total_pages = (total + per_page - 1) // per_page
    
    categories = Category.query.all()
    
    return render_template('index.html', 
                           products=products,
                           categories=categories,
                           page=page,
                           total_pages=total_pages)

@products_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product.html', product=product)

@products_bp.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session:
        return redirect(url_for('users.login'))
    
    categories = Category.query.all()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        price = float(request.form.get('price', '0'))
        category_id = int(request.form.get('category', '0'))
        
        image_paths = []
        upload_folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'static', 'uploads')
        for i in range(1, 4):
            image_key = f'image{i}'
            if image_key in request.files:
                file = request.files[image_key]
                if file and allowed_file(file.filename):
                    filename = str(uuid.uuid4()) + os.path.splitext(file.filename)[1]
                    file.save(os.path.join(upload_folder, filename))
                    image_paths.append(f'/static/uploads/{filename}')
        
        new_product = Product(
            title=title,
            description=description,
            price=price,
            images=','.join(image_paths),
            category_id=category_id,
            user_id=session['user_id'],
            status='available'
        )
        db.session.add(new_product)
        db.session.commit()
        
        return redirect(url_for('products.index'))
    
    return render_template('add_product.html', categories=categories)

@products_bp.route('/category/<int:cat_id>')
def category(cat_id):
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    products = Product.query.join(User).join(Category).filter(Product.status == 'available', Product.category_id == cat_id).order_by(Product.created_at.desc()).offset(offset).limit(per_page).all()
    
    total = Product.query.filter(Product.status == 'available', Product.category_id == cat_id).count()
    total_pages = (total + per_page - 1) // per_page
    
    categories = Category.query.all()
    current_category = Category.query.get(cat_id)
    
    return render_template('index.html', 
                           products=products,
                           categories=categories,
                           current_category=current_category,
                           page=page,
                           total_pages=total_pages)

@products_bp.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    products = Product.query.join(User).join(Category).filter(
        Product.status == 'available',
        (Product.title.like(f'%{keyword}%')) | 
        (Product.description.like(f'%{keyword}%')) |
        (User.username.like(f'%{keyword}%'))
    ).order_by(Product.created_at.desc()).offset(offset).limit(per_page).all()
    
    total = Product.query.join(User).filter(
        Product.status == 'available',
        (Product.title.like(f'%{keyword}%')) | 
        (Product.description.like(f'%{keyword}%')) |
        (User.username.like(f'%{keyword}%'))
    ).count()
    total_pages = (total + per_page - 1) // per_page
    
    categories = Category.query.all()
    
    return render_template('index.html', 
                           products=products,
                           categories=categories,
                           keyword=keyword,
                           page=page,
                           total_pages=total_pages)