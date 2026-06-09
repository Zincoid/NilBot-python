import json
from pathlib import Path


class ConversationMemory:
    """基于会话的多轮对话记忆管理（支持 JSON 持久化）。"""

    def __init__(
        self,
        max_messages: int = 10,
        persist_path: str | None = None,
        save_interval: int = 5,
    ):
        self.max_messages = max_messages
        self.persist_path = persist_path
        self._save_interval = save_interval  # 每 N 次写入落盘一次
        self._sessions: dict[str, list[dict]] = {}
        self._dirty = False
        self._ops_since_save = 0
        if persist_path:
            self._load()

    # ── 持久化 ──────────────────────────────────────────

    def _load(self):
        if not self.persist_path:
            return
        p = Path(self.persist_path)
        if p.exists():
            try:
                self._sessions = json.loads(p.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._sessions = {}

    def _save(self, force: bool = False):
        if not self.persist_path or not self._dirty:
            return
        if not force and self._ops_since_save < self._save_interval:
            return
        p = Path(self.persist_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(
            json.dumps(self._sessions, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        self._dirty = False
        self._ops_since_save = 0

    def flush(self):
        """立即将内存状态写入磁盘。"""
        self._save(force=True)

    # ── 核心操作 ────────────────────────────────────────

    def _trim(self, messages: list[dict]) -> list[dict]:
        if len(messages) > self.max_messages:
            return messages[-self.max_messages:]
        return messages

    def add_message(self, session_id: str, role: str, content: str):
        if session_id not in self._sessions:
            self._sessions[session_id] = []
        self._sessions[session_id].append({"role": role, "content": content})
        self._sessions[session_id] = self._trim(self._sessions[session_id])
        self._dirty = True
        self._ops_since_save += 1
        # 定期（而非每条消息）落盘，减少高频 I/O
        self._save()

    def get_history(self, session_id: str) -> list[dict]:
        return self._sessions.get(session_id, []).copy()

    def clear(self, session_id: str):
        self._sessions.pop(session_id, None)
        self._dirty = True
        self._save(force=True)

    def clear_all(self):
        self._sessions.clear()
        self._dirty = True
        self._save(force=True)
