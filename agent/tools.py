# agent/tools.py | 最终版：真实MySQL数据库对接
import pymysql
import os
from dotenv import load_dotenv
from core.rag import rag_answer  # 确保导入正确

load_dotenv()  # 加载.env配置

# -------------------------- 数据库连接 --------------------------
def get_db_conn():
    """获取MySQL连接（从.env读取配置）"""
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "123456"),
        database=os.getenv("MYSQL_DB", "ecommerce_agent"),
        charset="utf8mb4",
        port=int(os.getenv("MYSQL_PORT", 3306))
    )

# -------------------------- 真实数据库工具函数 --------------------------
# 1. 查询订单（完全匹配你截图里的表结构）
def tool_query_order(order_id: str):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        # ✅ 字段名完全对应你的orders表：product_name、price、status
        cursor.execute("SELECT product_name, price, status FROM orders WHERE order_id = %s", (order_id,))
        res = cursor.fetchone()
        conn.close()
        
        if res:
            return f"订单{order_id}：商品【{res[0]}】，金额{res[1]}元，状态【{res[2]}】"
        else:
            return f"订单{order_id}不存在"
    except Exception as e:
        return f"订单{order_id}查询失败：{str(e)}"

# 2. 查询物流
def tool_query_logistics(order_id: str):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT company, logistics_no, status FROM logistics WHERE order_id = %s", (order_id,))
        res = cursor.fetchone()
        conn.close()
        
        if res:
            return f"【物流】{order_id}：{res[0]} {res[1]} {res[2]}"
        else:
            return f"订单{order_id}无物流信息"
    except Exception as e:
        return f"订单{order_id}物流查询失败：{str(e)}"

# 3. 更新售后
def tool_update_aftersale(order_id: str, status: str):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        cursor.execute("UPDATE aftersale SET status = %s WHERE order_id = %s", (status, order_id))
        conn.commit()
        conn.close()
        return f"售后订单{order_id}已更新为：{status}"
    except Exception as e:
        return f"售后订单{order_id}更新失败：{str(e)}"

# 4. RAG问答
def tool_rag_answer(question: str, img_path=None):
    return rag_answer(question, img_path)