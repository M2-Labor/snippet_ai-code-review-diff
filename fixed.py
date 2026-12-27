"""Slugify corrigido — trata acentos PT-BR, pontuação e hífens nas pontas.

Mudanças vs. generated.py:
1. Remove acentos via normalização Unicode NFKD + remove combining chars
2. Substitui qualquer sequência não-alfanumérica por um único hífen
3. Remove hífens nas pontas (strip)

Bugs documentados no README.md, expostos por tests.py.
"""

import re
import unicodedata


def slugify(text: str) -> str:
    """Converte texto em slug URL-friendly.

    Trata acentos PT-BR, pontuação, múltiplos espaços e hífens nas pontas.
    """
    # Remove acentos via normalização Unicode (NFKD decompõe chars acentuados)
    nfkd = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in nfkd if not unicodedata.combining(c))

    # Minúsculas
    text = text.lower()

    # Substitui qualquer sequência não-alfanumérica por um único hífen
    text = re.sub(r"[^a-z0-9]+", "-", text)

    # Remove hífens nas pontas
    return text.strip("-")