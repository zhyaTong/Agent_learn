from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable, get_type_hints
from pydantic import BaseModel
import inspect
import re


class ToolParameter(BaseModel):
    """
    工具参数定义，包含参数名称、类型和描述
    """
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None


class Tool(ABC):
    """
    工具接口，所有工具必须实现这个接口
    """
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        
    @abstractmethod
    def run(self, parameters: Dict[str, Any]) -> str:
        """执行工具的核心方法"""
        pass
    
    @abstractmethod
    def get_parameters(self) -> List[ToolParameter]:
        """返回工具需要的参数列表"""
        pass