import os
from typing import Optional
from openai import OpenAI
from hello_agents import HelloAgentsLLM

class MyLLM(HelloAgentsLLM):
    """
    自定义LLM类，继承HelloAgentsLLM增加对ModelScope的支持
    """
    def __init__(self,
                 model:Optional[str]=None,
                 api_key:Optional[str]=None,
                 base_url:Optional[str]=None,
                 provider:Optional[str]="auto",
                 **kwargs):
        if provider == "modelscope":
            print("使用ModelScope作为LLM提供者")
            self.provider = "modelscope"

            #解析ModelScope相关参数
            self.api_key = api_key or os.getenv("MODELSCOPE_API_KEY")
            self.base_url = base_url or "https://api-inference.modelscope.cn/v1/"

            # 验证凭证是否存在
            if not self.api_key:
                raise ValueError("ModelScope API key not found. Please set MODELSCOPE_API_KEY environment variable.")
            
            self.model = model or os.getenv("LLM_MODEL_ID") or "MiniMax/MiniMax-M2.5"
            self.temperature=kwargs.get("temperature", 0.7)
            self.max_tokens=kwargs.get("max_tokens")
            self.timeout=kwargs.get("timeout", 60)

            #使用获取的参数创建OpenAI客户端
            self._client=OpenAI(api_key=self.api_key, base_url=self.base_url,timeout=self.timeout)

        else:
            print("使用默认LLM提供者")
            super().__init__(model=model, api_key=api_key, base_url=base_url, provider=provider, **kwargs)    