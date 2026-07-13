from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from src.models.database import db, User, Product, Order, Category

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('users.login'))
    
    user_id = session['user_id']
    
    orders_as_buyer = Order.query.filter_by(buyer_id=user_id).order_by(Order.created_at.desc()).all()
    orders_as_seller = Order.query.filter_by(seller_id=user_id).order_by(Order.created_at.desc()).all()
    
    return render_template('orders.html', 
                           orders_as_buyer=orders_as_buyer,
                           orders_as_seller=orders_as_seller)

@orders_bp.route('/create_order/<int:product_id>', methods=['POST'])
def create_order(product_id):
    if 'user_id' not in session:
        return jsonify({'error': '请先登录'}), 401
    
    product = Product.query.get_or_404(product_id)
    
    if product.status != 'available':
        return jsonify({'error': '商品已售出'}), 400
    
    if product.user_id == session['user_id']:
        return jsonify({'error': '不能购买自己的商品'}), 400
    
    new_order = Order(
        product_id=product_id,
        buyer_id=session['user_id'],
        seller_id=product.user_id,
        price=product.price,
        status='pending'
    )
    db.session.add(new_order)
    db.session.commit()
    
    return jsonify({'success': True, 'order_id': new_order.id})

@orders_bp.route('/update_order/<int:order_id>', methods=['POST'])
def update_order(order_id):
    if 'user_id' not in session:
        return jsonify({'error': '请先登录'}), 401
    
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status', '')
    
    if order.seller_id != session['user_id']:
        return jsonify({'error': '无权操作'}), 403
    
    valid_statuses = ['pending', 'paid', 'shipped', 'completed']
    if new_status not in valid_statuses:
        return jsonify({'error': '无效状态'}), 400
    
    order.status = new_status
    db.session.commit()
    
    return jsonify({'success': True})
