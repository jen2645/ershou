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

# 将家电和家具类商品转移到"其他"分类
cursor.execute("""
    UPDATE products 
    SET category_id = 16 
    WHERE category_id IN (5, 6, 7, 8, 9, 10, 11, 12)
""")
print(f"已转移 {cursor.rowcount} 个商品到其他分类")

# 删除家电和家具相关分类
cursor.execute("DELETE FROM categories WHERE id IN (5, 6, 7, 8, 9, 10, 11, 12)")
print("已删除家电和家具分类")

conn.commit()
print('操作完成！')
conn.close()