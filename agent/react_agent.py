import json
from langchain_community.llms import Tongyi
from agent.memory import save_memory, get_memory
from agent.tools import (
    tool_query_order, tool_query_logistics,
    tool_update_aftersale, tool_rag_answer
)

# 通义千问配置，完全免费
llm = Tongyi(model="qwen-turbo", temperature=0.05)

SYSTEM_PROMPT = """
你是电商智能运营Agent，具备：
1. 多轮记忆
2. ReAct 自主思考
3. 工具调用能力
可用工具：
- query_order(order_id)
- query_logistics(order_id)
- update_aftersale(order_id, status)
- rag_answer(question, img_path=None)
请严格按JSON格式输出，不要有任何多余内容，格式如下：
{"think":"你的思考过程","tool":"工具名","params":{"key":"value"}}
"""
# SYSTEM_PROMPT = """
# 你是专业电商智能客服，必须严格按照以下规则工作：
# 1.  **订单查询**：用户问「订单、查单、订单号、商品、价格、状态」，调用 tool_query_order
# 2.  **物流查询**：用户问「物流、快递、运输、单号、到哪了」，调用 tool_query_logistics
# 3.  **售后处理**：用户问「售后、退货、退款、售后状态」，调用 tool_update_aftersale
# 4.  **RAG/图片问答**：用户上传图片、问「图片、识别、OCR、知识库、政策」，调用 tool_rag_answer
# 5.  **禁止乱调用**：如果用户问题明确属于某类，必须调用对应工具；如果是纯闲聊，直接回答，不要调用工具
# 6.  **禁止返回【图片】占位符**：必须根据用户问题和图片内容，给出真实、自然的回答
# 7.  **多轮对话**：记住上下文，用户后续提问自动关联上一轮的订单号，不用重复输入
# """

def react_run(session_id: str, query: str, img_path: str = None):
    memory = get_memory(session_id)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + memory
    messages.append({"role": "user", "content": query})
    
    # 通义千问直接返回字符串
    resp = llm.invoke(messages)
    
    # 直接解析，确保不会报错
    try:
        # 防止大模型输出废话，只截取第一个JSON对象
        if resp.find("{") != -1:
            resp = resp[resp.find("{"):]
        tool_call = json.loads(resp)
    except:
        # 容错：如果解析失败，默认调用RAG
        tool_call = {"think":"解析失败，调用RAG","tool":"rag_answer","params":{"question":query}}
    
    result = ""
    if tool_call["tool"] == "query_order":
        result = tool_query_order(**tool_call["params"])
    elif tool_call["tool"] == "query_logistics":
        result = tool_query_logistics(**tool_call["params"])
    elif tool_call["tool"] == "update_aftersale":
        result = tool_update_aftersale(**tool_call["params"])
    elif tool_call["tool"] == "rag_answer":
        result = tool_rag_answer(query, img_path)
    
    save_memory(session_id, {"role": "user", "content": query})
    save_memory(session_id, {"role": "assistant", "content": str(result)})
    return tool_call, result