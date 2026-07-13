USE ershou_platform;

INSERT INTO users (username, password, email, phone, real_name, address, role) VALUES
('zhangsan', 'e10adc3949ba59abbe56e057f20f883e', 'zhangsan@example.com', '13800138001', '张三', '北京市朝阳区xxx街道xxx号', 'user'),
('lisi', 'e10adc3949ba59abbe56e057f20f883e', 'lisi@example.com', '13800138002', '李四', '上海市浦东新区xxx路xxx号', 'user'),
('wangwu', 'e10adc3949ba59abbe56e057f20f883e', 'wangwu@example.com', '13800138003', '王五', '广州市天河区xxx街xxx号', 'user'),
('admin', 'e10adc3949ba59abbe56e057f20f883e', 'admin@example.com', '13800138000', '管理员', '系统管理', 'admin');

INSERT INTO categories (name, parent_id, sort_order) VALUES
('数码产品', 0, 1),
('手机', 1, 1),
('电脑', 1, 2),
('平板', 1, 3),
('家电', 0, 2),
('空调', 5, 1),
('洗衣机', 5, 2),
('冰箱', 5, 3),
('家具', 0, 3),
('床', 9, 1),
('沙发', 9, 2),
('桌子', 9, 3),
('服装', 0, 4),
('男装', 13, 1),
('女装', 13, 2),
('鞋靴', 13, 3),
('其他', 0, 5);

INSERT INTO products (user_id, category_id, title, description, original_price, price, item_condition, images, location, status) VALUES
(1, 2, 'iPhone 14 Pro 256GB 深空黑', '自用iPhone 14 Pro，成色95新，无划痕，电池健康度92%，全套配件齐全', 8999, 6500, 'like_new', '["https://example.com/iphone1.jpg", "https://example.com/iphone2.jpg"]', '北京朝阳区', 'available'),
(2, 3, 'MacBook Pro 14寸 M2 Pro', '2023款MacBook Pro，16GB+512GB，成色99新，带原装充电器', 16999, 12000, 'like_new', '["https://example.com/macbook1.jpg", "https://example.com/macbook2.jpg"]', '上海浦东新区', 'available'),
(3, 6, '格力空调 1.5匹 变频冷暖', '使用2年，功能正常，制冷效果好，自提或可协助配送', 3599, 1800, 'good', '["https://example.com/ac1.jpg"]', '广州天河区', 'available'),
(1, 11, '宜家三人沙发 灰色', '使用3年，无破损，可拆洗，需要自提', 2999, 800, 'good', '["https://example.com/sofa1.jpg", "https://example.com/sofa2.jpg"]', '北京朝阳区', 'available'),
(2, 14, '优衣库羽绒服 XL码', '穿过3次，几乎全新，黑色XL码', 999, 450, 'like_new', '["https://example.com/coat1.jpg"]', '上海浦东新区', 'sold'),
(3, 4, 'iPad Air 5 256GB', '2022年购买，成色9新，带Apple Pencil', 6499, 4000, 'good', '["https://example.com/ipad1.jpg"]', '广州天河区', 'available'),
(1, 8, '海尔冰箱 双开门 500L', '使用4年，功能正常，容量大，适合家庭使用', 4999, 1500, 'fair', '["https://example.com/fridge1.jpg"]', '北京朝阳区', 'available'),
(2, 10, '1.8米实木床', '实木材质，带床垫，需要自提', 3500, 1200, 'good', '["https://example.com/bed1.jpg"]', '上海浦东新区', 'available');

INSERT INTO orders (order_no, buyer_id, seller_id, product_id, price, status, shipping_address) VALUES
('ORD20240115001', 2, 1, 1, 6500, 'completed', '上海市浦东新区xxx路xxx号'),
('ORD20240120002', 3, 2, 5, 450, 'completed', '广州市天河区xxx街xxx号'),
('ORD20240201003', 1, 3, 3, 1800, 'shipped', '北京市朝阳区xxx街道xxx号'),
('ORD20240210004', 2, 3, 6, 4000, 'paid', '上海市浦东新区xxx路xxx号');

INSERT INTO reviews (order_id, reviewer_id, target_id, rating, content) VALUES
(1, 2, 1, 5, '卖家很诚信，手机成色很好，交易很顺利！'),
(2, 3, 2, 4, '衣服质量不错，和描述一致，物流也很快。'),
(3, 1, 3, 5, '空调收到了，试了一下制冷效果很好，卖家服务态度也很好。');

INSERT INTO favorites (user_id, product_id) VALUES
(2, 1),
(3, 2),
(1, 6),
(2, 8);

INSERT INTO chats (sender_id, receiver_id, content, product_id) VALUES
(2, 1, '你好，请问手机还在吗？', 1),
(1, 2, '在的，还在出售', 1),
(2, 1, '可以便宜一点吗？', 1),
(1, 2, '最低6300，诚心要可以联系我看货', 1),
(3, 2, 'MacBook还在吗？想了解一下具体配置', 2),
(2, 3, '在的，配置是M2 Pro 16GB+512GB', 2);