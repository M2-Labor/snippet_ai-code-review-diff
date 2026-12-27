"""Slugify gerado por IA (Cursor) — mantido como referência para a revisão.

Bugs documentados no README, expostos por tests.py, corrigidos em fixed.py.
"""

import re


def slugify(text: str) -> str:
    """Converte texto em slug (minúsculo, espaços para hífen)."""
    text = text.lower()
    text = re.sub(r'\s+', '-', text)
    return text