import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='12345678',
    database='ershou_platform',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor
)
cursor = conn.cursor()

# 先查询当前分类
cursor.execute("SELECT id, name FROM categories ORDER BY id")
categories = cursor.fetchall()
print("当前分类:")
for cat in categories:
    print(f"  {cat['id']}: {cat['name']}")

# 添加新分类（书籍、运动装备、自行车）
new_categories = [
    ('书籍', 0, 10),
    ('运动装备', 0, 11),
    ('自行车', 0, 12),
]

for name, parent_id, sort_order in new_categories:
    cursor.execute("INSERT INTO categories (name, parent_id, sort_order) VALUES (%s, %s, %s)", (name, parent_id, sort_order))
    print(f"添加分类: {name}")

# 添加子分类
sub_categories = [
    ('教材教辅', 17, 1),
    ('小说', 17, 2),
    ('考试资料', 17, 3),
    ('球类', 18, 1),
    ('健身器材', 18, 2),
    ('户外装备', 18, 3),
    ('山地车', 19, 1),
    ('电动车', 19, 2),
    ('配件', 19, 3),
]

for name, parent_id, sort_order in sub_categories:
    cursor.execute("INSERT INTO categories (name, parent_id, sort_order) VALUES (%s, %s, %s)", (name, parent_id, sort_order))
    print(f"添加子分类: {name}")

conn.commit()
print('分类更新成功！')
conn.close()