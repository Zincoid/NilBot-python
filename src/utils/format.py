"""消息格式化工具函数。"""

from nonebot.adapters.onebot.v11 import GroupMessageEvent, PrivateMessageEvent


def format_user_message(event: GroupMessageEvent | PrivateMessageEvent) -> str:
    """构造附带发送者信息的消息文本，格式统一。"""
    text = event.get_plaintext().strip()
    user_id = event.get_user_id()
    msg_id = event.message_id
    nickname = getattr(event.sender, "card", None) or getattr(event.sender, "nickname", user_id)
    return f"[{nickname}({user_id})][{msg_id}]: {text}"
