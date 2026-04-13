from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from agent.react_agent import react_run
from agent.memory import get_memory

# 用TypedDict定义状态（LangGraph官方推荐，彻底解决类型问题）
class AgentState(TypedDict):
    session_id: str
    query: str
    img_path: Optional[str]
    think: str
    tool_result: str
    step: int

# 工作流节点：执行Agent逻辑，必须返回完整状态字典
def run_step(state: AgentState):
    tool_call, res = react_run(state["session_id"], state["query"], state["img_path"])
    # 必须返回完整的状态字典，不能只返回修改的字段
    return {
        "session_id": state["session_id"],
        "query": state["query"],
        "img_path": state["img_path"],
        "think": tool_call["think"],
        "tool_result": str(res),
        "step": state["step"] + 1
    }

# 构建单次执行工作流（绝对无循环）
def build_workflow():
    workflow = StateGraph(AgentState)
    workflow.add_node("agent", run_step)
    # 直接连接到END，彻底杜绝递归
    workflow.add_edge("agent", END)
    workflow.set_entry_point("agent")
    return workflow.compile()

# 生成报告函数（适配TypedDict状态）
def generate_report(state: AgentState):
    memory = get_memory(state["session_id"])
    report = f"""
==== 电商智能运营报告 ====
会话ID：{state['session_id']}
用户问题：{state['query']}
思考过程：{state['think']}
处理结果：{state['tool_result']}
会话记录：{memory}
========================
"""
    # 自动创建reports目录
    import os
    os.makedirs("reports", exist_ok=True)
    
    with open(f"reports/{state['session_id']}.txt", "w", encoding="utf8") as f:
        f.write(report)
    return report