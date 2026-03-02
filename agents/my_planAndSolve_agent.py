import re
import ast
from typing import Optional, List, Tuple, Dict, Any
from hello_agents import PlanAndSolveAgent, HelloAgentsLLM, Config, Message


# 默认规划器提示词模板
DEFAULT_PLANNER_PROMPT = """
你是一个顶级的AI规划专家。你的任务是将用户提出的复杂问题分解成一个由多个简单步骤组成的行动计划。
请确保计划中的每个步骤都是一个独立的、可执行的子任务，并且严格按照逻辑顺序排列。
你的输出必须是一个Python列表，其中每个元素都是一个描述子任务的字符串。

问题: {question}

请严格按照以下格式输出你的计划:
```python
["步骤1", "步骤2", "步骤3", ...]
```
"""

# 默认执行器提示词模板
DEFAULT_EXECUTOR_PROMPT = """
你是一位顶级的AI执行专家。你的任务是严格按照给定的计划，一步步地解决问题。
你将收到原始问题、完整的计划、以及到目前为止已经完成的步骤和结果。
请你专注于解决"当前步骤"，并仅输出该步骤的最终答案，不要输出任何额外的解释或对话。

# 原始问题:
{question}

# 完整计划:
{plan}

# 历史步骤与结果:
{history}

# 当前步骤:
{current_step}

请仅输出针对"当前步骤"的回答:
"""


class Planner:
    """
    规划器模块，负责将复杂问题分解成步骤列表
    """
    def __init__(self, llm: HelloAgentsLLM, prompt_template: Optional[str] = None):
        self.llm = llm
        self.prompt_template = prompt_template if prompt_template else DEFAULT_PLANNER_PROMPT
        
    def generate_plan(self, question: str, **kwargs) -> List[str]:
        """
        根据问题生成行动计划
        """
        
        prompt = self.prompt_template.format(question=question)
        messages = [Message(role="user", content=prompt)]
        
        print("--- 正在生成计划 ---")
        
        response = self.llm.invoke(messages, **kwargs)
        print(f"✅ 计划已生成:\n{response}")
        
        #解析计划
        try:
            plan_str = re.search(r"```python(.*?)```", response, re.DOTALL).group(1).strip()
            plan = ast.literal_eval(plan_str)
            
            return plan if isinstance(plan, list) else []
        except (ValueError, SyntaxError, IndexError) as e:
            print(f"❌ 解析计划时出错: {e}")
            print(f"原始响应: {response}")
            return []
        except Exception as e:
            print(f"❌ 解析计划时发生未知错误: {e}")
            return []
        

class Executor:
    """
    执行器模块，负责根据计划逐步解决问题
    """
    def __init__(self, llm: HelloAgentsLLM, prompt_template: Optional[str] = None):
        self.llm = llm
        self.prompt_template = prompt_template if prompt_template else DEFAULT_EXECUTOR_PROMPT
        
    def execute(self, question: str, plan: List[str], **kwargs):
        """
        根据计划逐步解决问题
        """
        history = ""
        final_answer = ""
        
        print("\n--- 正在执行计划 ---")
        for i,step in enumerate(plan,1):
            print(f"\n-> 正在执行步骤 {i}/{len(plan)}: {step}")
            prompt = self.prompt_template.format(
                question = question,
                plan = plan,
                history = history if history else "无",
                current_step = step
            )
            
            messages = [Message(role="user", content=prompt)]
            response = self.llm.invoke(messages, **kwargs)
            
            history += f"步骤 {i}: {step}\n结果: {response}\n\n"
            final_answer = response
            print(f"✅ 步骤 {i} 已完成，结果: {final_answer}")

        return final_answer
        
class MyPlanAndSolveAgent(PlanAndSolveAgent):
    """
    结合规划器和执行器的智能体，将复杂问题分解并逐步解决
    """
    def __init__(
        self,
        name: str,
        llm: HelloAgentsLLM,
        system_prompt: Optional[str] = None,
        config: Optional[Config] = None,
        custom_prompts: Optional[Dict[str, str]] = None
    ):
        super().__init__(name, llm, system_prompt, config)
        
        # 设置提示词模板：用户自定义优先，否则使用默认模板
        if custom_prompts:
            planner_prompt = custom_prompts.get("planner")
            executor_prompt = custom_prompts.get("executor")
        else:
            planner_prompt = None
            executor_prompt = None
            
        self.planner = Planner(llm, planner_prompt)
        self.executor = Executor(llm, executor_prompt)
        
    def run(self, input_text: str, **kwargs) -> str:
        """
        重写的运行方法，实现规划与执行的完整流程
        """
        print(f"\n🤖 {self.name} 开始处理问题: {input_text}")
        
        #1. 生成计划
        plan = self.planner.generate_plan(input_text, **kwargs)
        if not plan:
            final_answer = "无法生成有效的行动计划，任务终止。"
            print(f"\n--- 任务终止 ---\n{final_answer}")
            
            # 保存到历史记录
            self.add_message(Message(input_text, "user"))
            self.add_message(Message(final_answer, "assistant"))
            
            return final_answer
        
        #2. 执行计划
        final_answer = self.executor.execute(input_text, plan, **kwargs)
        
        # 保存到历史记录
        self.add_message(Message(input_text, "user"))
        self.add_message(Message(final_answer, "assistant"))
        
        return final_answer