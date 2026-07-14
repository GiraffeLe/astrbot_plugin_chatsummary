from .summary import Summary
from .obsidian import append_daily
from .Tools.tool_summary import Message_Fetch,llm_summary,daily_push
from astrbot.api import AstrBotConfig,logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star, register


@register("astrbot_plugin_chatsummary", "laopanmemz", "一个基于LLM的历史聊天记录总结插件", "1.2.0")
class ChatSummary(Star):

    s : Summary
    app_path : str
    def __init__(self, context: Context,config:AstrBotConfig):
        super().__init__(context)
        self.s = Summary(context,config)
        self.app_path = config.get("app_path","")
        self.context.add_llm_tools(Message_Fetch(summary=self.s))
        self.context.add_llm_tools(llm_summary(summary=self.s))
        self.context.add_llm_tools(daily_push(app_path=self.app_path))

    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    @filter.command("group_summary",alias={"消息总结"})
    async def group_summary(self,event:AstrMessageEvent,params:str):
        """群聊场景触发消息总结

        Args:
            params(string): 参数,可以为整数或者中文时间表达式.当为整数时,表示对前N条消息进行总结;当为时间表达式时,表示对时间范围内的消息进行总结,例如:今天,昨天,N天(N天内)
        使用:
            /group_summary <消息数量>       对前N条消息进行总结
            /group_summary <时间范围>       对指定时间范围内的消息进行总结,例如: 今天,昨天,N天
        """
        
        message_text = self.s.fetch_message(event,params)
        if message_text is None:
            yield event.plain_result("时间表达式解析失败,请输入正确的表达式.\n例如: 今天,昨天,N天")
            event.stop_event()
            return
        
        result = await self.s.do_summary(message_text) #type:ignore
        yield event.plain_result(result)

    @filter.command_group("obsidian")
    def obsidian():
        pass

    @obsidian.command("daily")
    async def obsidian_daily_append(self,event:AstrMessageEvent,content:str):
        result = await append_daily(content,self.app_path)
        logger.info(result)
        returncode = result["returncode"] #type:ignore
        if not returncode:
            yield event.plain_result(f"内容:{content[:10]}...添加成功")
        else:
            yield event.plain_result(f"内容:{content[:10]}...添加失败,请检查控制台日志") 
