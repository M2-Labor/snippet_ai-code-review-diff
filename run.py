"""Executa o snippet ai-code-review-diff em um único comando.

Não há dependências externas: roda ``tests.py``, que compara ``generated.py``
(com bugs) com ``fixed.py`` (corrigido).

Uso::

    python run.py
"""

from __future__ import annotations

import subprocess  # nosec B404 - bootstrap local roda o alvo
import sys
from pathlib import Path

TARGET_SCRIPT = Path(__file__).resolve().parent / "tests.py"


def main() -> int:
    """Executa ``tests.py`` com o interpretador atual.

    Returns:
        Código de saída do script alvo (0 = correção passa em todos os casos).
    """
    return subprocess.call([sys.executable, str(TARGET_SCRIPT)])  # nosec B603 - args fixos


if __name__ == "__main__":
    sys.exit(main())
