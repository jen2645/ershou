import pymysql
import json
from datetime import datetime

class ErshouPlatform:
    def __init__(self, host='localhost', user='root', password='', database='ershou_platform'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            print("数据库连接成功！")
        except pymysql.MySQLError as e:
            print(f"数据库连接失败: {e}")

    def close(self):
        if self.connection:
            self.connection.close()
            print("数据库连接已关闭")

    def get_all_users(self):
        try:
            with self.connection.cursor() as cursor:
                sql = "SELECT id, username, email, phone, real_name, role, status, created_at FROM users"
                cursor.execute(sql)
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"查询用户失败: {e}")
            return []

    def get_all_products(self):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT p.*, u.username as seller_name, c.name as category_name
                FROM products p
                JOIN users u ON p.user_id = u.id
                JOIN categories c ON p.category_id = c.id
                ORDER BY p.created_at DESC
                """
                cursor.execute(sql)
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"查询商品失败: {e}")
            return []

    def get_available_products(self):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT p.*, u.username as seller_name, c.name as category_name
                FROM products p
                JOIN users u ON p.user_id = u.id
                JOIN categories c ON p.category_id = c.id
                WHERE p.status = 'available'
                ORDER BY p.created_at DESC
                """
                cursor.execute(sql)
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"查询在售商品失败: {e}")
            return []

    def get_product_by_id(self, product_id):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT p.*, u.username as seller_name, u.phone as seller_phone, c.name as category_name
                FROM products p
                JOIN users u ON p.user_id = u.id
                JOIN categories c ON p.category_id = c.id
                WHERE p.id = %s
                """
                cursor.execute(sql, (product_id,))
                return cursor.fetchone()
        except pymysql.MySQLError as e:
            print(f"查询商品详情失败: {e}")
            return None

    def search_products(self, keyword):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT p.*, u.username as seller_name, c.name as category_name
                FROM products p
                JOIN users u ON p.user_id = u.id
                JOIN categories c ON p.category_id = c.id
                WHERE p.title LIKE %s OR p.description LIKE %s
                AND p.status = 'available'
                ORDER BY p.created_at DESC
                """
                pattern = f"%{keyword}%"
                cursor.execute(sql, (pattern, pattern))
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"搜索商品失败: {e}")
            return []

    def get_user_orders(self, user_id):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT o.*, p.title as product_title, p.images as product_images,
                       b.username as buyer_name, s.username as seller_name
                FROM orders o
                JOIN products p ON o.product_id = p.id
                JOIN users b ON o.buyer_id = b.id
                JOIN users s ON o.seller_id = s.id
                WHERE o.buyer_id = %s OR o.seller_id = %s
                ORDER BY o.created_at DESC
                """
                cursor.execute(sql, (user_id, user_id))
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"查询订单失败: {e}")
            return []

    def get_user_favorites(self, user_id):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                SELECT f.*, p.title, p.price, p.images, c.name as category_name
                FROM favorites f
                JOIN products p ON f.product_id = p.id
                JOIN categories c ON p.category_id = c.id
                WHERE f.user_id = %s AND p.status = 'available'
                ORDER BY f.created_at DESC
                """
                cursor.execute(sql, (user_id,))
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"查询收藏失败: {e}")
            return []

    def add_product(self, user_id, category_id, title, description, original_price, price, item_condition, images, location):
        try:
            with self.connection.cursor() as cursor:
                sql = """
                INSERT INTO products (user_id, category_id, title, description, original_price, price, item_condition, images, location)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (user_id, category_id, title, description, original_price, price, item_condition, json.dumps(images), location))
            self.connection.commit()
            return cursor.lastrowid
        except pymysql.MySQLError as e:
            print(f"发布商品失败: {e}")
            self.connection.rollback()
            return None

    def add_to_favorites(self, user_id, product_id):
        try:
            with self.connection.cursor() as cursor:
                sql = "INSERT INTO favorites (user_id, product_id) VALUES (%s, %s)"
                cursor.execute(sql, (user_id, product_id))
            self.connection.commit()
            return True
        except pymysql.MySQLError as e:
            print(f"收藏失败: {e}")
            self.connection.rollback()
            return False

    def remove_from_favorites(self, user_id, product_id):
        try:
            with self.connection.cursor() as cursor:
                sql = "DELETE FROM favorites WHERE user_id = %s AND product_id = %s"
                cursor.execute(sql, (user_id, product_id))
            self.connection.commit()
            return cursor.rowcount > 0
        except pymysql.MySQLError as e:
            print(f"取消收藏失败: {e}")
            self.connection.rollback()
            return False

    def create_order(self, buyer_id, seller_id, product_id, price, shipping_address, remark=''):
        try:
            order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}"
            with self.connection.cursor() as cursor:
                sql = """
                INSERT INTO orders (order_no, buyer_id, seller_id, product_id, price, status, shipping_address, remark)
                VALUES (%s, %s, %s, %s, %s, 'pending', %s, %s)
                """
                cursor.execute(sql, (order_no, buyer_id, seller_id, product_id, price, shipping_address, remark))
                
                sql_update = "UPDATE products SET status = 'sold' WHERE id = %s"
                cursor.execute(sql_update, (product_id,))
            self.connection.commit()
            return order_no
        except pymysql.MySQLError as e:
            print(f"创建订单失败: {e}")
            self.connection.rollback()
            return None

    def update_order_status(self, order_id, status):
        try:
            with self.connection.cursor() as cursor:
                sql = "UPDATE orders SET status = %s WHERE id = %s"
                cursor.execute(sql, (status, order_id))
            self.connection.commit()
            return cursor.rowcount > 0
        except pymysql.MySQLError as e:
            print(f"更新订单状态失败: {e}")
            self.connection.rollback()
            return False

def print_users(users):
    print("\n=== 用户列表 ===")
    for user in users:
        print(f"ID: {user['id']}, 用户名: {user['username']}, 邮箱: {user['email']}, 手机号: {user['phone']}, 姓名: {user['real_name']}, 角色: {user['role']}, 状态: {user['status']}")

def print_products(products):
    print("\n=== 商品列表 ===")
    for product in products:
        images = json.loads(product['images']) if product['images'] else []
        print(f"\nID: {product['id']}")
        print(f"标题: {product['title']}")
        print(f"分类: {product['category_name']}")
        print(f"卖家: {product['seller_name']}")
        print(f"原价: {product['original_price']}元, 售价: {product['price']}元")
        print(f"成色: {product['item_condition']}")
        print(f"地点: {product['location']}")
        print(f"状态: {product['status']}")
        print(f"浏览: {product['views']}, 点赞: {product['likes']}")
        print(f"图片数量: {len(images)}")
        print(f"描述: {product['description'][:50]}..." if product['description'] and len(product['description']) > 50 else f"描述: {product['description']}")

def print_orders(orders):
    print("\n=== 订单列表 ===")
    for order in orders:
        print(f"\n订单号: {order['order_no']}")
        print(f"商品: {order['product_title']}")
        print(f"买家: {order['buyer_name']}, 卖家: {order['seller_name']}")
        print(f"价格: {order['price']}元")
        print(f"状态: {order['status']}")
        print(f"收货地址: {order['shipping_address']}")

def main():
    app = ErshouPlatform(password='12345678')
    
    print("\n===== 二手平台数据库演示 =====")
    
    print("\n1. 查询所有用户")
    users = app.get_all_users()
    print_users(users)
    
    print("\n2. 查询所有商品")
    products = app.get_all_products()
    print_products(products)
    
    print("\n3. 查询在售商品")
    available_products = app.get_available_products()
    print_products(available_products)
    
    print("\n4. 搜索商品（关键词：iPhone）")
    search_results = app.search_products("iPhone")
    print_products(search_results)
    
    print("\n5. 查询用户订单（用户ID: 1）")
    orders = app.get_user_orders(1)
    print_orders(orders)
    
    print("\n6. 查询用户收藏（用户ID: 2）")
    favorites = app.get_user_favorites(2)
    print("\n=== 用户收藏 ===")
    for fav in favorites:
        print(f"商品ID: {fav['product_id']}, 标题: {fav['title']}, 价格: {fav['price']}元")
    
    app.close()

if __name__ == "__main__":
    main()