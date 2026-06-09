from nonebot import on_message
from nonebot.adapters.onebot.v11 import GroupMessageEvent

from src.core.ai.instance import get_memory
from src.utils.format import format_user_message

# 低优先级，不干扰指令和 AI 对话处理器
group_listener = on_message(priority=10)


@group_listener.handle()
async def handle_group_msg(event: GroupMessageEvent):
    """监听所有群消息，存入群上下文记忆。"""
    # 不记录机器人自己的消息
    if event.self_id and str(event.get_user_id()) == str(event.self_id):
        return

    text = event.get_plaintext().strip()
    if not text:
        return

    session_id = f"g_{event.group_id}"
    content = format_user_message(event)
    get_memory().add_message(session_id, "user", content)
