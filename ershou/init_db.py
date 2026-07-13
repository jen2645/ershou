import pymysql
import os
import sys

def execute_sql_file(filepath, connection):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        sql_statements = sql_content.split(';')
        
        with connection.cursor() as cursor:
            for stmt in sql_statements:
                stmt = stmt.strip()
                if stmt:
                    try:
                        cursor.execute(stmt)
                        print(f"执行成功: {stmt[:50]}...")
                    except Exception as e:
                        print(f"执行失败: {stmt[:50]}...")
                        print(f"错误: {e}")
        
        connection.commit()
        print("\nSQL文件执行完成！")
        return True
    except Exception as e:
        print(f"执行失败: {e}")
        return False

if __name__ == "__main__":
    print("=== 初始化二手平台数据库 ===")
    print("注意：请确保MySQL服务已启动")
    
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
        
        print("\n正在创建数据库和表...")
        execute_sql_file('ershou_platform.sql', connection)
        
        print("\n正在插入示例数据...")
        execute_sql_file('insert_sample_data.sql', connection)
        
        connection.close()
        print("\n完成！")
        
    except Exception as e:
        print(f"数据库连接失败: {e}")