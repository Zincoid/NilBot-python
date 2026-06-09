from nonebot import on_command
from nonebot.rule import to_me
from nonebot.adapters.onebot.v11 import (
    GroupMessageEvent,
    PrivateMessageEvent,
)

from src.core.ai.instance import get_memory, get_session_id


clear_history = on_command("重置聊天", rule=to_me(), priority=1)


@clear_history.handle()
async def handle_clear(event: GroupMessageEvent | PrivateMessageEvent):
    session_id = get_session_id(event)
    get_memory().clear(session_id)
    await clear_history.finish("历史记录已清空！")
