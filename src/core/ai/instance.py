from nonebot import logger

from .client import LLMClient
from .config import load_conf
from ..mem import ConversationMemory

_llm: LLMClient | None = None
_memory: ConversationMemory | None = None
_session_prompts: dict[str, str] = {}


def get_llm() -> LLMClient:
    """获取 LLM 单例。"""
    global _llm
    if _llm is None:
        _llm = LLMClient()
    assert _llm is not None
    return _llm


def get_memory() -> ConversationMemory:
    """获取记忆单例。"""
    global _memory
    if _memory is None:
        memory_cfg = load_conf().get("ai", {}).get("memory", {})
        persist_path = None
        if memory_cfg.get("persist", False):
            persist_path = memory_cfg.get("persist_path", "data/memory.json")
        _memory = ConversationMemory(
            max_messages=memory_cfg.get("max_messages", 10),
            persist_path=persist_path,
        )
    assert _memory is not None
    return _memory


def get_default_system_prompt() -> str:
    """从 conf.yml 获取默认提示词。"""
    cfg = load_conf().get("ai", {}).get("llm", {})
    return cfg.get("system_prompt", "").strip() or "你是一个智能助手，请用中文简洁地回答用户的问题。"


def get_session_prompt(session_id: str) -> str:
    """获取会话的 system prompt，没有独立设置则用默认。"""
    if session_id in _session_prompts:
        return _session_prompts[session_id]
    return get_default_system_prompt()


def set_session_prompt(session_id: str, prompt: str):
    """设置会话的 system prompt。"""
    _session_prompts[session_id] = prompt
    logger.success(f"会话 {session_id} 的提示词已更新")


def reset_session_prompt(session_id: str) -> str:
    """重置会话的提示词为默认，返回默认值。"""
    _session_prompts.pop(session_id, None)
    default = get_default_system_prompt()
    logger.success(f"会话 {session_id} 的提示词已重置")
    return default


def get_session_id(event) -> str:
    """从事件提取会话 ID（群聊按群，私聊按用户）。"""
    from nonebot.adapters.onebot.v11 import GroupMessageEvent, PrivateMessageEvent
    if isinstance(event, GroupMessageEvent):
        return f"g_{event.group_id}"
    if isinstance(event, PrivateMessageEvent):
        return f"p_{event.get_user_id()}"
    return f"u_{event.get_user_id()}"


# 别名兼容
get_prompt_key = get_session_id
