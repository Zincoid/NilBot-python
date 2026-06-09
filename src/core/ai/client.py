import os

from openai import AsyncOpenAI, APIError

from .config import load_conf


class LLMClient:
    """OpenAI-compatible LLM client wrapper."""

    def __init__(self):
        cfg = load_conf().get("ai", {}).get("llm", {})
        self.base_url = cfg.get("base_url", "https://api.openai.com/v1")
        # 优先环境变量，其次配置文件
        self.api_key = os.environ.get("LLM_API_KEY") or cfg.get("api_key", "")
        self.model = cfg.get("model", "gpt-4o")
        self.max_tokens = cfg.get("max_tokens", 4096)
        self.temperature = cfg.get("temperature", 0.7)
        self.system_prompt = cfg.get(
            "system_prompt",
            "你是一个智能助手，请用中文简洁地回答用户的问题。",
        )
        self._client: AsyncOpenAI | None = None

    @property
    def client(self) -> AsyncOpenAI:
        if self._client is None:
            key = self.api_key
            if not key:
                raise ValueError(
                    "LLM API Key 未配置，请设置环境变量 LLM_API_KEY "
                    "或在 conf.yml 中配置 api_key"
                )
            self._client = AsyncOpenAI(
                base_url=self.base_url,
                api_key=key,
            )
        assert self._client is not None
        return self._client

    async def chat(self, messages: list[dict]) -> str:
        """发送聊天请求，返回回复文本。"""
        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
            )
            content = resp.choices[0].message.content
            return content or "（空回复）"
        except APIError as e:
            return f"API 调用失败: {e.message}"
        except ValueError as e:
            return str(e)
