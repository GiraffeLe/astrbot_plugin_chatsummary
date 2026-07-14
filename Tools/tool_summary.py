from pydantic import Field,ConfigDict
from pydantic.dataclasses import dataclass

from ..obsidian import append_daily
from astrbot.core.agent.run_context import ContextWrapper
from astrbot.core.agent.tool import FunctionTool, ToolExecResult
from astrbot.core.astr_agent_context import AstrAgentContext
from ..summary import Summary

@dataclass(config=ConfigDict(arbitrary_types_allowed=True))
class Message_Fetch(FunctionTool[AstrAgentContext]):
    name: str = "message_fetch"
    description: str = "收集群聊记录,并格式化处理"
    parameters: dict = Field(
        default_factory=lambda: {
            "type": "object",
            "properties": {
                "params": {
                    "type": "string",
                    "description": "参数可以为整数也可以是时间表达式.整数表示对前N条记录进行总结;时间表达式表示对某个时间范围内的记录进行总结,例如今天,昨天,N天"
                },
            },
            "required": ["params"]
        }
    )
    
    summary: Summary | None = None

    async def call(self,context:ContextWrapper[AstrAgentContext],**kwargs)-> ToolExecResult:
        if self.summary is None:
            return "Summary实例未配置,请检查后重新尝试"
        agent_ctx = context.context
        event = agent_ctx.event
        params = kwargs.get("params","")

        if not params:
            return "未获取到参数params,请检查后重新尝试"        

        message_text = await self.summary.fetch_message(event,params)

        return message_text # type: ignore

@dataclass(config=ConfigDict(arbitrary_types_allowed=True))   
class llm_summary(FunctionTool[AstrAgentContext]):
    name: str = "llm_summary"
    description: str = "将文本交给AI来总结"
    parameters: dict = Field(
        default_factory=lambda: {
            "type": "object",
            "properties": {
                "message_text": {
                    "type": "string",
                    "description": "要交给AI来总结的内容"
                },
            },
            "required": ["message_text"]
        }
    )

    summary: Summary | None = None
    async def call(self,context:ContextWrapper[AstrAgentContext],**kwargs)-> ToolExecResult:

        message_text = kwargs.get("message_text","")
        if not message_text:
            return "未获取到文本,请重新尝试"

        result = await self.summary.do_summary(message_text) #type: ignore
        return result
    
@dataclass
class daily_push(FunctionTool[AstrAgentContext]):
    name:str = "daily_push"
    description: str = "将文本内容推送至Obsidian的日记中,模式为末尾追加"
    parameters: dict = Field(
        default_factory=lambda: {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "要推送的内容"
                },
            },
            "required": ["text"]
        }
    )

    app_path:str = ""
    async def call(self,context:ContextWrapper[AstrAgentContext],**kwargs)-> ToolExecResult:
        text = kwargs.get("text","")
        if self.app_path == "":
            return "obsidian路径未配置"
        result = await append_daily(text,self.app_path)
        return result