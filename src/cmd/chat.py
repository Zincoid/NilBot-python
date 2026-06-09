import re

from nonebot import on_message, logger
from nonebot.rule import to_me
from nonebot.adapters.onebot.v11 import (
    GroupMessageEvent,
    PrivateMessageEvent,
    MessageSegment,
)

from src.core.ai.instance import get_llm, get_memory, get_session_prompt, get_session_id
from src.utils.format import format_user_message

chat = on_message(rule=to_me(), priority=5)

llm = get_llm()
memory = get_memory()

# 消息格式指令（附加在 system prompt 之后）
_FORMAT_INSTRUCTIONS = (
    "========================= 消息格式注意事项 =========================\n"
    "1. 消息带有「用户昵称/用户ID/消息ID」，但是回复时不要携带这种格式化标识。\n"
    "2. 尽量少用换行符。不要用emoji。禁止讨论中国国内政治事件和人物相关问题。\n"
    "3. 可在开头添加 <reply id=\"消息ID\" /> 来引用消息，需强调回复消息时使用。\n"
)


def _cmd_starts() -> set[str]:
    """延迟获取指令前缀，避免模块导入时 NoneBot 尚未初始化。"""
    from nonebot import get_driver
    return get_driver().config.command_start


def _build_messages(event: GroupMessageEvent | PrivateMessageEvent) -> tuple[str, str, list[dict[str, str]]]:
    """组装消息列表，返回 (user_content, messages)。"""
    session_id = get_session_id(event)
    system_prompt = get_session_prompt(session_id)

    user_content = format_user_message(event)
    logger.info(f"[ai request] {user_content}")
    history = memory.get_history(session_id)

    messages = [{"role": "system", "content": f"{system_prompt}\n\n{_FORMAT_INSTRUCTIONS}"}]
    messages.extend(history)
    messages.append({"role": "user", "content": user_content})

    return session_id, user_content, messages


@chat.handle()
async def handle_chat(event: GroupMessageEvent | PrivateMessageEvent):
    # 指令开头的消息不触发 AI 对话
    raw_text = event.get_plaintext().strip()
    if any(raw_text.startswith(p) for p in _cmd_starts()):
        return

    session_id, user_content, messages = _build_messages(event)

    # 调用 LLM
    reply = await llm.chat(messages)
    logger.info(f"[ai response] {reply}")

    # 检查是否需要静默丢弃
    if "<discard />" in reply:
        return

    # 解析并处理 <reply id="xxx" /> 引用
    reply_text = reply
    seg_reply = None
    if m := re.match(r'<reply\s+id="?(\d+)"?\s*/>\s*(.*)', reply, re.DOTALL):
        reply_id = int(m.group(1))
        reply_text = m.group(2).strip()
        seg_reply = MessageSegment.reply(reply_id)

    # 保存到记忆（群消息由 listener 低优先级的监听器自动记录，无需重复）
    if isinstance(event, PrivateMessageEvent):
        memory.add_message(session_id, "user", user_content)
    memory.add_message(session_id, "assistant", reply_text)

    # 发送
    if seg_reply:
        await chat.finish(seg_reply + reply_text)
    else:
        await chat.finish(reply_text)
