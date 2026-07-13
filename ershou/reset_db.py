import pymysql
import sys

def main():
    print("=== 重置二手平台数据库 ===")
    
    db_password = ''
    if len(sys.argv) > 1:
        db_password = sys.argv[1]
    
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password=db_password,
            charset='utf8mb4'
        )
        
        with connection.cursor() as cursor:
            print("删除并重建数据库...")
            cursor.execute("DROP DATABASE IF EXISTS ershou_platform")
            cursor.execute("CREATE DATABASE ershou_platform DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            cursor.execute("USE ershou_platform")
            
            print("\n创建用户表...")
            cursor.execute("""
                CREATE TABLE users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    phone VARCHAR(20) UNIQUE,
                    avatar VARCHAR(255),
                    real_name VARCHAR(50),
                    address TEXT,
                    role ENUM('user', 'admin') DEFAULT 'user',
                    status ENUM('active', 'inactive', 'banned') DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_username (username),
                    INDEX idx_email (email),
                    INDEX idx_status (status)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建分类表...")
            cursor.execute("""
                CREATE TABLE categories (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL UNIQUE,
                    parent_id INT DEFAULT 0,
                    icon VARCHAR(255),
                    sort_order INT DEFAULT 0,
                    status ENUM('active', 'inactive') DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_parent_id (parent_id),
                    INDEX idx_status (status)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建商品表...")
            cursor.execute("""
                CREATE TABLE products (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    category_id INT NOT NULL,
                    title VARCHAR(200) NOT NULL,
                    description TEXT,
                    original_price DECIMAL(10,2),
                    price DECIMAL(10,2) NOT NULL,
                    item_condition ENUM('new', 'like_new', 'good', 'fair') DEFAULT 'good',
                    images TEXT,
                    location VARCHAR(100),
                    status ENUM('available', 'sold', 'removed') DEFAULT 'available',
                    views INT DEFAULT 0,
                    likes INT DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_user_id (user_id),
                    INDEX idx_category_id (category_id),
                    INDEX idx_status (status),
                    INDEX idx_price (price),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建订单表...")
            cursor.execute("""
                CREATE TABLE orders (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    order_no VARCHAR(50) NOT NULL UNIQUE,
                    buyer_id INT NOT NULL,
                    seller_id INT NOT NULL,
                    product_id INT NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    status ENUM('pending', 'paid', 'shipped', 'completed', 'cancelled', 'refunded') DEFAULT 'pending',
                    shipping_address TEXT,
                    remark TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_order_no (order_no),
                    INDEX idx_buyer_id (buyer_id),
                    INDEX idx_seller_id (seller_id),
                    INDEX idx_status (status),
                    FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (seller_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建评论表...")
            cursor.execute("""
                CREATE TABLE reviews (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    order_id INT NOT NULL,
                    reviewer_id INT NOT NULL,
                    target_id INT NOT NULL,
                    rating INT NOT NULL,
                    content TEXT,
                    images TEXT,
                    status ENUM('visible', 'hidden') DEFAULT 'visible',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_order_id (order_id),
                    INDEX idx_reviewer_id (reviewer_id),
                    INDEX idx_target_id (target_id),
                    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                    FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (target_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建收藏表...")
            cursor.execute("""
                CREATE TABLE favorites (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    product_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY uk_user_product (user_id, product_id),
                    INDEX idx_user_id (user_id),
                    INDEX idx_product_id (product_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("创建聊天表...")
            cursor.execute("""
                CREATE TABLE chats (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    sender_id INT NOT NULL,
                    receiver_id INT NOT NULL,
                    content TEXT NOT NULL,
                    product_id INT,
                    is_read TINYINT(1) DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_sender_id (sender_id),
                    INDEX idx_receiver_id (receiver_id),
                    INDEX idx_product_id (product_id),
                    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            
            print("\n插入用户数据...")
            cursor.execute("""
                INSERT INTO users (username, password, email, phone, real_name, address, role) VALUES
                ('zhangsan', 'e10adc3949ba59abbe56e057f20f883e', 'zhangsan@example.com', '13800138001', '张三', '北京市朝阳区xxx街道xxx号', 'user'),
                ('lisi', 'e10adc3949ba59abbe56e057f20f883e', 'lisi@example.com', '13800138002', '李四', '上海市浦东新区xxx路xxx号', 'user'),
                ('wangwu', 'e10adc3949ba59abbe56e057f20f883e', 'wangwu@example.com', '13800138003', '王五', '广州市天河区xxx街xxx号', 'user'),
                ('admin', 'e10adc3949ba59abbe56e057f20f883e', 'admin@example.com', '13800138000', '管理员', '系统管理', 'admin')
            """)
            
            print("插入分类数据...")
            cursor.execute("""
                INSERT INTO categories (name, parent_id, sort_order) VALUES
                ('数码产品', 0, 1), ('手机', 1, 1), ('电脑', 1, 2), ('平板', 1, 3),
                ('家电', 0, 2), ('空调', 5, 1), ('洗衣机', 5, 2), ('冰箱', 5, 3),
                ('家具', 0, 3), ('床', 9, 1), ('沙发', 9, 2), ('桌子', 9, 3),
                ('服装', 0, 4), ('男装', 13, 1), ('女装', 13, 2), ('鞋靴', 13, 3), ('其他', 0, 5)
            """)
            
            print("插入商品数据...")
            cursor.execute("""
                INSERT INTO products (user_id, category_id, title, description, original_price, price, item_condition, images, location, status) VALUES
                (1, 2, 'iPhone 14 Pro 256GB 深空黑', '自用iPhone 14 Pro，成色95新，无划痕，电池健康度92%，全套配件齐全', 8999, 6500, 'like_new', '[]', '北京朝阳区', 'available'),
                (2, 3, 'MacBook Pro 14寸 M2 Pro', '2023款MacBook Pro，16GB+512GB，成色99新，带原装充电器', 16999, 12000, 'like_new', '[]', '上海浦东新区', 'available'),
                (3, 6, '格力空调 1.5匹 变频冷暖', '使用2年，功能正常，制冷效果好', 3599, 1800, 'good', '[]', '广州天河区', 'available'),
                (1, 11, '宜家三人沙发 灰色', '使用3年，无破损，可拆洗', 2999, 800, 'good', '[]', '北京朝阳区', 'available'),
                (2, 14, '优衣库羽绒服 XL码', '穿过3次，几乎全新，黑色XL码', 999, 450, 'like_new', '[]', '上海浦东新区', 'sold'),
                (3, 4, 'iPad Air 5 256GB', '2022年购买，成色9新，带Apple Pencil', 6499, 4000, 'good', '[]', '广州天河区', 'available'),
                (1, 8, '海尔冰箱 双开门 500L', '使用4年，功能正常', 4999, 1500, 'fair', '[]', '北京朝阳区', 'available'),
                (2, 10, '1.8米实木床', '实木材质，带床垫', 3500, 1200, 'good', '[]', '上海浦东新区', 'available')
            """)
            
            print("插入订单数据...")
            cursor.execute("""
                INSERT INTO orders (order_no, buyer_id, seller_id, product_id, price, status, shipping_address) VALUES
                ('ORD20240115001', 2, 1, 1, 6500, 'completed', '上海市浦东新区xxx路xxx号'),
                ('ORD20240120002', 3, 2, 5, 450, 'completed', '广州市天河区xxx街xxx号'),
                ('ORD20240201003', 1, 3, 3, 1800, 'shipped', '北京市朝阳区xxx街道xxx号'),
                ('ORD20240210004', 2, 3, 6, 4000, 'paid', '上海市浦东新区xxx路xxx号')
            """)
            
            print("插入评论数据...")
            cursor.execute("""
                INSERT INTO reviews (order_id, reviewer_id, target_id, rating, content) VALUES
                (1, 2, 1, 5, '卖家很诚信，手机成色很好，交易很顺利！'),
                (2, 3, 2, 4, '衣服质量不错，和描述一致'),
                (3, 1, 3, 5, '空调收到了，试了一下制冷效果很好')
            """)
            
            print("插入收藏数据...")
            cursor.execute("""
                INSERT INTO favorites (user_id, product_id) VALUES
                (2, 1), (3, 2), (1, 6), (2, 8)
            """)
            
            print("插入聊天数据...")
            cursor.execute("""
                INSERT INTO chats (sender_id, receiver_id, content, product_id) VALUES
                (2, 1, '你好，请问手机还在吗？', 1),
                (1, 2, '在的，还在出售', 1),
                (2, 1, '可以便宜一点吗？', 1),
                (1, 2, '最低6300，诚心要可以联系我看货', 1),
                (3, 2, 'MacBook还在吗？', 2),
                (2, 3, '在的，配置是M2 Pro 16GB+512GB', 2)
            """)
        
        connection.commit()
        print("\n[OK] 数据库初始化完成！")
        connection.close()
        
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        if connection:
            connection.rollback()
            connection.close()

if __name__ == "__main__":
    main()