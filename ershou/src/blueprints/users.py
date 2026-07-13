from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from src.models.database import db, User, Product, Order, Category
from datetime import datetime
import hashlib

users_bp = Blueprint('users', __name__)

@users_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('products.index'))
    
    errors = {}
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username:
            errors['username'] = '用户名不能为空'
        if not password:
            errors['password'] = '密码不能为空'
        
        if not errors:
                    user = User.query.filter((User.username == username) | (User.email == username)).first()
                    if user:
                        if check_password_hash(user.password, password):
                            session['user_id'] = user.id
                            session['username'] = user.username
                            return redirect(url_for('products.index'))
                        elif user.password == password:
                            user.password = generate_password_hash(password)
                            db.session.commit()
                            session['user_id'] = user.id
                            session['username'] = user.username
                            return redirect(url_for('products.index'))
                        elif len(user.password) == 32 and user.password == hashlib.md5(password.encode()).hexdigest():
                            user.password = generate_password_hash(password)
                            db.session.commit()
                            session['user_id'] = user.id
                            session['username'] = user.username
                            return redirect(url_for('products.index'))
                        else:
                            errors['global'] = '用户名或密码错误'
                    else:
                        errors['global'] = '用户名或密码错误'
    
    return render_template('login.html', errors=errors)

@users_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('products.index'))
    
    errors = {}
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        if not username:
            errors['username'] = '用户名不能为空'
        if not email:
            errors['email'] = '邮箱不能为空'
        if not password:
            errors['password'] = '密码不能为空'
        if password != confirm_password:
            errors['confirm_password'] = '两次密码不一致'
        
        if not errors:
            if User.query.filter_by(email=email).first():
                errors['email'] = '该邮箱已被注册'
            elif User.query.filter_by(username=username).first():
                errors['username'] = '该用户名已被使用'
        
        if not errors:
            hashed_password = generate_password_hash(password)
            new_user = User(
                username=username,
                email=email,
                password=hashed_password
            )
            db.session.add(new_user)
            db.session.commit()
            
            session['user_id'] = new_user.id
            session['username'] = new_user.username
            return redirect(url_for('products.index'))
    
    return render_template('register.html', errors=errors)

@users_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect(url_for('products.index'))

@users_bp.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('users.login'))
    
    user = User.query.get(session['user_id'])
    
    available_count = Product.query.filter_by(user_id=session['user_id'], status='available').count()
    sold_count = Product.query.filter_by(user_id=session['user_id'], status='sold').count()
    bought_count = Order.query.filter_by(buyer_id=session['user_id']).count()
    sold_order_count = Order.query.filter_by(seller_id=session['user_id']).count()
    
    recent_products = Product.query.filter_by(user_id=session['user_id']).order_by(Product.created_at.desc()).limit(5).all()
    
    recent_orders = Order.query.join(Product, Order.product_id == Product.id).join(User, Order.seller_id == User.id).filter(Order.buyer_id == session['user_id']).order_by(Order.created_at.desc()).limit(5).all()
    
    return render_template('profile.html', 
                           user=user,
                           available_count=available_count,
                           sold_count=sold_count,
                           bought_count=bought_count,
                           sold_order_count=sold_order_count,
                           recent_products=recent_products,
                           recent_orders=recent_orders)
