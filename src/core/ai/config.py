from pathlib import Path
from functools import cache

import yaml


@cache
def load_conf() -> dict:
    """加载 conf.yml，从 CWD 或项目根目录查找。"""
    for path in (
        "conf.yml",
        Path(__file__).parent.parent.parent.parent / "conf.yml",
    ):
        p = Path(path)
        if p.exists():
            with open(p, encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
    return {}
