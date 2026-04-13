from agent.workflow import build_workflow, generate_report, AgentState

if __name__ == "__main__":
    print("🚀 电商智能运营 Agent 已启动")
    app = build_workflow()
    
    # 1. 获取用户输入
    session_id = input("请输入会话ID：")
    query = input("用户问题：")
    img_path = input("图片路径（无则回车）：") or None
    
    # 2. 初始化状态（严格匹配TypedDict结构）
    initial_state: AgentState = {
        "session_id": session_id,
        "query": query,
        "img_path": img_path,
        "think": "",
        "tool_result": "",
        "step": 0
    }
    
    # 3. 调用工作流（单次执行，无递归）
    try:
        final_state = app.invoke(initial_state)
        
        # 4. 生成报告
        report = generate_report(final_state)
        print("\n✅ 处理完成：")
        print(final_state["tool_result"])
        print("\n📄 报告：")
        print(report)
        
        print("\n🎉 程序正常结束！")
    except Exception as e:
        print(f"\n❌ 运行出错：{str(e)}")
        import traceback
        traceback.print_exc()