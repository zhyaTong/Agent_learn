from dotenv import load_dotenv
from agents import MyReflectionAgent
from my_llm import MyLLM

load_dotenv()
llm = MyLLM(provider="modelscope")

# 使用默认通用提示词
# general_agent = MyReflectionAgent(
#     name="我的反思助手", 
#     llm=llm, 
#     system_prompt="你是一个友好的AI助手，请根据提示要求回答问题。")

# 使用自定义代码生成提示词（类似第四章）
code_prompts = {
    "initial": "你是Python专家，请编写函数:{task}",
    "reflect": "请审查代码的算法效率:\n任务:{task}\n代码:{content}\n请分析这个回答的质量，指出不足之处，并提出具体的改进建议。如果回答已经很好，请回答'无需改进'。",
    "refine": "请根据反馈优化代码:\n任务:{task}\n上一轮回答:\n{last_attempt}\n反馈:{feedback}\n请提供一个改进后的回答。"
}
code_agent = MyReflectionAgent(
    name="我的代码生成助手",
    llm=llm,
    system_prompt="你是一个友好的AI助手，请根据提示要求回答问题。",
    custom_prompts=code_prompts
)

# 测试使用
# result = general_agent.run("写一篇关于人工智能发展历程的简短文章")
result = code_agent.run("写一个斐波那契数列的生成函数")
print(f"\n--- 任务完成 ---\n最终结果: {result}")
