# 二手平台数据库项目

## 项目简介

本项目是一个二手交易平台的数据库设计和后端应用示例，基于 MySQL 数据库和 Python 语言开发。

## 项目结构

```
ershou_platform/
├── ershou_platform.sql    # 数据库初始化脚本（建表语句）
├── insert_sample_data.sql # 示例数据填充脚本
├── app.py                 # Python应用程序
└── README.md              # 项目说明文档
```

## 数据库架构

### 表结构概览

| 表名 | 说明 | 主要字段 |
|------|------|----------|
| users | 用户表 | id, username, email, phone, role, status |
| categories | 商品分类表 | id, name, parent_id |
| products | 商品表 | id, user_id, category_id, title, price, condition |
| orders | 订单表 | id, order_no, buyer_id, seller_id, product_id, status |
| reviews | 评论表 | id, order_id, reviewer_id, rating, content |
| favorites | 收藏表 | id, user_id, product_id |
| chats | 聊天消息表 | id, sender_id, receiver_id, content |

### 表关系图

```
users 1 -- * products (卖家)
users 1 -- * orders (买家/卖家)
users 1 -- * reviews (评论者/被评论者)
users 1 -- * favorites
users 1 -- * chats (发送者/接收者)
categories 1 -- * products
products 1 -- * orders
products 1 -- * favorites
orders 1 -- * reviews
products 1 -- * chats
```

## 环境要求

- MySQL 5.7+ 或 MariaDB 10.2+
- Python 3.6+
- pymysql 库

## 安装与运行

### 1. 创建数据库

```bash
mysql -u root -p < ershou_platform.sql
```

### 2. 导入示例数据

```bash
mysql -u root -p ershou_platform < insert_sample_data.sql
```

### 3. 安装依赖

```bash
pip install pymysql
```

### 4. 运行应用

修改 `app.py` 中的数据库连接参数：

```python
app = ErshouPlatform(
    host='localhost',
    user='root',
    password='your_password',
    database='ershou_platform'
)
```

运行：

```bash
python app.py
```

## 功能特性

### 用户管理
- 用户注册、登录
- 用户信息维护
- 用户角色管理（普通用户/管理员）

### 商品管理
- 商品发布
- 商品分类
- 商品搜索
- 商品状态管理

### 订单管理
- 创建订单
- 订单状态跟踪
- 订单历史记录

### 互动功能
- 商品收藏
- 商品评论与评分
- 买卖双方聊天

## 示例数据说明

### 用户数据
- zhangsan (用户) - 北京
- lisi (用户) - 上海
- wangwu (用户) - 广州
- admin (管理员)

### 商品分类
- 数码产品 → 手机、电脑、平板
- 家电 → 空调、洗衣机、冰箱
- 家具 → 床、沙发、桌子
- 服装 → 男装、女装、鞋靴

### 商品状态
- available: 在售
- sold: 已售出
- removed: 已下架

### 订单状态
- pending: 待付款
- paid: 已付款
- shipped: 已发货
- completed: 已完成
- cancelled: 已取消
- refunded: 已退款

### 商品成色
- new: 全新
- like_new: 几乎全新
- good: 良好
- fair: 一般

## SQL 查询示例

### 查询在售商品
```sql
SELECT * FROM products WHERE status = 'available';
```

### 查询用户订单
```sql
SELECT o.*, p.title 
FROM orders o 
JOIN products p ON o.product_id = p.id
WHERE o.buyer_id = 1;
```

### 查询商品评论
```sql
SELECT r.*, u.username 
FROM reviews r 
JOIN users u ON r.reviewer_id = u.id
WHERE r.order_id = 1;
```

## 许可证

MIT License
