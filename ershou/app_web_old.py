from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import pymysql
import json
import os
import uuid
from ai_service import AIService

app = Flask(__name__)
app.secret_key = 'ershou_platform_secret_key'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='12345678',
        database='ershou_platform',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def index():
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT p.*, u.username as seller_name, c.name as category_name
            FROM products p
            JOIN users u ON p.user_id = u.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.status = 'available'
            ORDER BY p.created_at DESC
            LIMIT %s OFFSET %s
        """, (per_page, offset))
        products = cursor.fetchall()
        
        cursor.execute("""
            SELECT COUNT(*) as total
            FROM products p
            WHERE p.status = 'available'
        """)
        total = cursor.fetchone()['total']
        total_pages = (total + per_page - 1) // per_page
        
        # 解析图片 JSON
        for p in products:
            if p['images'] and p['images'] != '[]':
                p['image_list'] = json.loads(p['images'])
            else:
                p['image_list'] = []
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
    conn.close()
    return render_template('index.html', products=products, categories=categories, page=page, total_pages=total_pages)

@app.route('/category/<int:cat_id>')
def category(cat_id):
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT p.*, u.username as seller_name, c.name as category_name
            FROM products p
            JOIN users u ON p.user_id = u.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.status = 'available' AND p.category_id = %s
            ORDER BY p.created_at DESC
            LIMIT %s OFFSET %s
        """, (cat_id, per_page, offset))
        products = cursor.fetchall()
        
        cursor.execute("""
            SELECT COUNT(*) as total
            FROM products p
            WHERE p.category_id = %s AND p.status = 'available'
        """, (cat_id,))
        total = cursor.fetchone()['total']
        total_pages = (total + per_page - 1) // per_page
        
        # 解析图片 JSON
        for p in products:
            if p['images'] and p['images'] != '[]':
                p['image_list'] = json.loads(p['images'])
            else:
                p['image_list'] = []
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
        
        cursor.execute("SELECT name FROM categories WHERE id = %s", (cat_id,))
        cat_name = cursor.fetchone()['name']
    conn.close()
    return render_template('index.html', products=products, categories=categories, cat_name=cat_name, cat_id=cat_id, page=page, total_pages=total_pages)

@app.route('/search')
def search():
    keyword = request.args.get('keyword', '')
    page = int(request.args.get('page', 1))
    per_page = 9
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT p.*, u.username as seller_name, c.name as category_name
            FROM products p
            JOIN users u ON p.user_id = u.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.status = 'available' AND (
                p.title LIKE %s OR p.description LIKE %s OR 
                p.category_name LIKE %s OR u.username LIKE %s
            )
            ORDER BY p.created_at DESC
            LIMIT %s OFFSET %s
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", per_page, offset))
        products = cursor.fetchall()
        
        cursor.execute("""
            SELECT COUNT(*) as total
            FROM products p
            JOIN users u ON p.user_id = u.id
            JOIN categories c ON p.category_id = c.id
            WHERE (p.title LIKE %s OR p.description LIKE %s OR u.username LIKE %s OR u.real_name LIKE %s) AND p.status = 'available'
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        total = cursor.fetchone()['total']
        total_pages = (total + per_page - 1) // per_page
        
        # 解析图片 JSON
        for p in products:
            if p['images'] and p['images'] != '[]':
                p['image_list'] = json.loads(p['images'])
            else:
                p['image_list'] = []
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
    conn.close()
    return render_template('index.html', products=products, categories=categories, keyword=keyword, page=page, total_pages=total_pages)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT p.*, u.username as seller_name, u.phone as seller_phone, u.address as seller_address, c.name as category_name
            FROM products p
            JOIN users u ON p.user_id = u.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.id = %s
        """, (product_id,))
        product = cursor.fetchone()
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
        
        cursor.execute("UPDATE products SET views = views + 1 WHERE id = %s", (product_id,))
        
        if product:
            cursor.execute("""
                SELECT AVG(rating) as avg_rating, COUNT(*) as review_count
                FROM reviews r
                JOIN orders o ON r.order_id = o.id
                WHERE o.seller_id = %s AND r.status = 'visible'
            """, (product['user_id'],))
            seller_reputation = cursor.fetchone()
            
            cursor.execute("""
                SELECT r.*, u.username as reviewer_name
                FROM reviews r
                JOIN orders o ON r.order_id = o.id
                JOIN users u ON r.reviewer_id = u.id
                WHERE o.seller_id = %s AND r.status = 'visible'
                ORDER BY r.created_at DESC
                LIMIT 5
            """, (product['user_id'],))
            seller_reviews = cursor.fetchall()
    conn.commit()
    conn.close()
    
    if product:
        condition_text = {
            'new': '全新',
            'like_new': '几乎全新',
            'good': '良好',
            'fair': '一般'
        }
        product['condition_text'] = condition_text.get(product['item_condition'], product['item_condition'])
        
        # 解析图片 JSON
        if product['images'] and product['images'] != '[]':
            product['image_list'] = json.loads(product['images'])
        else:
            product['image_list'] = []
        
        if seller_reputation:
            product['seller_avg_rating'] = round(seller_reputation['avg_rating'], 1) if seller_reputation['avg_rating'] else 0
            product['seller_review_count'] = seller_reputation['review_count'] or 0
        else:
            product['seller_avg_rating'] = 0
            product['seller_review_count'] = 0
    else:
        seller_reviews = []
    
    return render_template('product.html', product=product, categories=categories, seller_reviews=seller_reviews)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s AND password = MD5(%s)", (username, password))
            user = cursor.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='用户名或密码错误')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        phone = request.form['phone']
        real_name = request.form['real_name']
        
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (username, password, email, phone, real_name, role)
                    VALUES (%s, MD5(%s), %s, %s, %s, 'user')
                """, (username, password, email, phone, real_name))
            conn.commit()
            return redirect(url_for('login'))
        except pymysql.MySQLError as e:
            conn.rollback()
            return render_template('register.html', error='注册失败，可能用户名或邮箱已存在')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT o.*, p.title as product_title, b.username as buyer_name, s.username as seller_name
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users b ON o.buyer_id = b.id
            JOIN users s ON o.seller_id = s.id
            WHERE o.buyer_id = %s OR o.seller_id = %s
            ORDER BY o.created_at DESC
        """, (user_id, user_id))
        orders = cursor.fetchall()
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
    conn.close()
    
    status_text = {
        'pending': '待付款',
        'paid': '已付款',
        'shipped': '已发货',
        'completed': '已完成',
        'cancelled': '已取消',
        'refunded': '已退款'
    }
    
    for order in orders:
        order['status_text'] = status_text.get(order['status'], order['status'])
    
    return render_template('orders.html', orders=orders, categories=categories)

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM categories ORDER BY parent_id, sort_order")
        all_categories = cursor.fetchall()
        
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
    
    if request.method == 'POST':
        title = request.form['title']
        category_id = request.form['category_id']
        original_price = request.form['original_price']
        price = request.form['price']
        item_condition = request.form['condition']
        location = request.form['location']
        description = request.form['description']
        
        # 处理图片上传
        images = []
        if 'images' in request.files:
            files = request.files.getlist('images')
            for file in files:
                if file and allowed_file(file.filename):
                    # 生成唯一文件名
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    filename = f"{uuid.uuid4().hex}.{ext}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(file_path)
                    images.append(f"/{file_path}")
        
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO products (user_id, category_id, title, description, original_price, price, item_condition, images, location)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (session['user_id'], category_id, title, description, original_price, price, item_condition, json.dumps(images), location))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    conn.close()
    return render_template('add_product.html', all_categories=all_categories, categories=categories)

# AI功能API
@app.route('/api/ai/generate_description', methods=['POST'])
def ai_generate_description():
    title = request.form.get('title', '')
    category_name = request.form.get('category', '')
    sub_category_name = request.form.get('sub_category', '')
    
    if not title:
        return jsonify({'error': '请输入商品标题'}), 400
    
    description = AIService.generate_description(title, category_name, sub_category_name)
    return jsonify({'description': description})

@app.route('/api/ai/suggest_price', methods=['POST', 'GET'])
def ai_suggest_price():
    if request.method == 'GET':
        # 测试用
        result = AIService.suggest_price('100', '书籍', '教材教辅', 'good')
        return jsonify(result)
    
    original_price = request.form.get('original_price', '')
    category_name = request.form.get('category', '')
    sub_category_name = request.form.get('sub_category', '')
    condition = request.form.get('condition', 'good')
    
    if not original_price:
        return jsonify({'error': '请输入原价'}), 400
    
    result = AIService.suggest_price(original_price, category_name, sub_category_name, condition)
    return jsonify(result)

@app.route('/api/ai/fraud_detection', methods=['POST'])
def ai_fraud_detection():
    product_data = {
        'title': request.form.get('title', ''),
        'description': request.form.get('description', ''),
        'price': request.form.get('price', ''),
        'original_price': request.form.get('original_price', '')
    }
    
    result = AIService.fraud_detection(product_data)
    return jsonify(result)

@app.route('/api/ai/condition_verification', methods=['POST'])
def ai_condition_verification():
    product_data = {
        'title': request.form.get('title', ''),
        'description': request.form.get('description', ''),
        'item_condition': request.form.get('condition', 'good')
    }
    
    result = AIService.condition_verification(product_data)
    return jsonify(result)

@app.route('/api/ai/authenticity_check', methods=['POST'])
def ai_authenticity_check():
    product_data = {
        'title': request.form.get('title', ''),
        'description': request.form.get('description', ''),
        'price': request.form.get('price', ''),
        'original_price': request.form.get('original_price', '')
    }
    
    result = AIService.authenticity_check(product_data)
    return jsonify(result)

@app.route('/api/ai/chat_assistant', methods=['POST'])
def ai_chat_assistant():
    user_message = request.form.get('message', '')
    
    if not user_message:
        return jsonify({'error': '请输入消息'}), 400
    
    # 获取对话历史
    conversation_history_str = request.form.get('history', '')
    conversation_history = []
    if conversation_history_str:
        try:
            conversation_history = json.loads(conversation_history_str)
        except:
            conversation_history = []
    
    # 检查是否是关于用户数据的查询
    message_lower = user_message.lower()
    
    # 查询用户发布的商品数量
    if '发布' in user_message and '商品' in user_message and ('多少' in user_message or '数量' in user_message):
        if 'user_id' in session:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM products WHERE user_id = %s", (session['user_id'],))
                count = cursor.fetchone()['count']
            conn.close()
            return jsonify({'response': f'您一共发布了 {count} 件商品。'})
        else:
            return jsonify({'response': '请先登录后再查询您的商品信息。'})
    
    # 查询用户订单数量
    if '订单' in user_message and ('多少' in user_message or '数量' in user_message):
        if 'user_id' in session:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM orders WHERE buyer_id = %s", (session['user_id'],))
                buyer_count = cursor.fetchone()['count']
                cursor.execute("SELECT COUNT(*) as count FROM orders WHERE seller_id = %s", (session['user_id'],))
                seller_count = cursor.fetchone()['count']
            conn.close()
            return jsonify({'response': f'您作为买家有 {buyer_count} 个订单，作为卖家有 {seller_count} 个订单，总共 {buyer_count + seller_count} 个订单。'})
        else:
            return jsonify({'response': '请先登录后再查询您的订单信息。'})
    
    # 查询用户闲置商品
    if '闲置' in user_message and ('多少' in user_message or '商品' in user_message):
        if 'user_id' in session:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM products WHERE user_id = %s AND status = 'available'", (session['user_id'],))
                count = cursor.fetchone()['count']
            conn.close()
            return jsonify({'response': f'您目前有 {count} 件闲置商品待出售。'})
        else:
            return jsonify({'response': '请先登录后再查询您的闲置商品。'})
    
    # 检查是否开启联网搜索
    web_search_enabled = request.form.get('web_search', 'false') == 'true'
    
    # 如果开启联网搜索，先搜索再让AI整合
    search_context = ""
    sources = []
    if web_search_enabled:
        search_results = AIService.web_search(user_message, max_results=5)
        if search_results:
            sources = search_results
            search_context = "\n\n[联网搜索获得的信息]：\n"
            for i, r in enumerate(search_results):
                search_context += f"{i+1}. {r['title']}\n   {r.get('body', '')[:200]}...\n   来源：{r.get('href', '')}\n\n"
    
    # 构建增强的提示词
    if search_context:
        enhanced_message = f"""用户问题：{user_message}

{search_context}

请根据以上联网搜索获得的信息，结合你的知识库来回答用户的问题。
如果搜索结果中有相关信息，请优先使用搜索结果。
请用有条理的方式回答，并适当引用信息来源。"""
    else:
        enhanced_message = user_message
    
    # 调用AI（传递对话历史用于上下文理解）
    response = AIService.chat_assistant(
        enhanced_message, 
        conversation_history=conversation_history
    )
    
    return jsonify({
        'response': response,
        'sources': sources if sources else []
    })

@app.route('/api/ai/logistics_planning', methods=['POST'])
def ai_logistics_planning():
    seller_location = request.form.get('seller_location', '')
    buyer_location = request.form.get('buyer_location', '')
    product_size = request.form.get('product_size', 'medium')
    
    result = AIService.logistics_planning(seller_location, buyer_location, product_size)
    return jsonify(result)

@app.route('/api/ai/textbook_optimization', methods=['POST'])
def ai_textbook_optimization():
    product_data = {
        'title': request.form.get('title', ''),
        'description': request.form.get('description', '')
    }
    
    result = AIService.textbook_optimization(product_data)
    return jsonify(result)

@app.route('/api/ai/campus_qa', methods=['POST'])
def ai_campus_qa():
    question = request.form.get('question', '')
    category = request.form.get('category', '')
    
    if not question:
        return jsonify({'error': '请输入问题'}), 400
    
    result = AIService.campus_qa(question, category)
    return jsonify(result)

@app.route('/ai_chat')
def ai_chat():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM categories WHERE parent_id = 0")
        categories = cursor.fetchall()
    conn.close()
    return render_template('ai_chat.html', categories=categories)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
        user = cursor.fetchone()
        
        cursor.execute("SELECT COUNT(*) as count FROM products WHERE user_id = %s AND status = 'available'", (session['user_id'],))
        available_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM products WHERE user_id = %s AND status = 'sold'", (session['user_id'],))
        sold_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM orders WHERE buyer_id = %s", (session['user_id'],))
        bought_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM orders WHERE seller_id = %s", (session['user_id'],))
        sold_order_count = cursor.fetchone()['count']
        
        cursor.execute("""
            SELECT p.*, c.name as category_name 
            FROM products p 
            JOIN categories c ON p.category_id = c.id 
            WHERE p.user_id = %s 
            ORDER BY p.created_at DESC 
            LIMIT 5
        """, (session['user_id'],))
        recent_products = cursor.fetchall()
        
        cursor.execute("""
            SELECT o.*, p.title as product_title, p.images as product_images, u.username as seller_name
            FROM orders o
            JOIN products p ON o.product_id = p.id
            JOIN users u ON o.seller_id = u.id
            WHERE o.buyer_id = %s
            ORDER BY o.created_at DESC
            LIMIT 5
        """, (session['user_id'],))
        recent_orders = cursor.fetchall()
    conn.close()
    
    return render_template('profile.html', 
                           user=user,
                           available_count=available_count,
                           sold_count=sold_count,
                           bought_count=bought_count,
                           sold_order_count=sold_order_count,
                           recent_products=recent_products,
                           recent_orders=recent_orders)

@app.route('/buy/<int:product_id>')
def buy(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
        
        if product and product['status'] == 'available' and product['user_id'] != session['user_id']:
            from datetime import datetime
            order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            cursor.execute("""
                INSERT INTO orders (order_no, buyer_id, seller_id, product_id, price, status, shipping_address)
                VALUES (%s, %s, %s, %s, %s, 'pending', %s)
            """, (order_no, session['user_id'], product['user_id'], product_id, product['price'], '默认地址'))
            
            cursor.execute("UPDATE products SET status = 'sold' WHERE id = %s", (product_id,))
        conn.commit()
    conn.close()
    return redirect(url_for('orders'))

if __name__ == '__main__':
    app.run(debug=True)