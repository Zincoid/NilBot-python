from nonebot import on_command
from nonebot.rule import to_me
from nonebot.params import CommandArg
from nonebot.adapters.onebot.v11 import (
    GroupMessageEvent,
    PrivateMessageEvent,
    Message,
)

from src.core.ai.instance import (
    set_session_prompt,
    reset_session_prompt,
    get_session_prompt,
    get_session_id,
)

prompt = on_command("提示词", rule=to_me(), priority=1)


@prompt.handle()
async def handle_prompt(
    event: GroupMessageEvent | PrivateMessageEvent,
    args: Message = CommandArg(),
):
    session_id = get_session_id(event)
    raw = args.extract_plain_text().strip()

    # 重置
    if raw == "-reset":
        reset_session_prompt(session_id)
        await prompt.finish("提示词已重置为默认！")

    # 查看
    if not raw:
        current = get_session_prompt(session_id)
        await prompt.finish(f"当前提示词：\n{current}")

    # 设置
    if len(raw) < 4:
        await prompt.finish("提示词少于 4 字符")
    set_session_prompt(session_id, raw)
    await prompt.finish("提示词已更新！")
