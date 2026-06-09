from nonebot import on_command
from nonebot.rule import to_me

test = on_command("test", rule=to_me())

@test.handle()
async def test_handle():
    await test.finish("test")
