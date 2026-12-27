"""Testes que expõem os bugs em generated.py e validam as correções em fixed.py.

Rodar: python tests.py
"""

import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fixed import slugify as slugify_fixed
from generated import slugify as slugify_generated

TEST_CASES = [
    ("already-slugified", "already-slugified"),
    ("hello world", "hello-world"),
    ("Café da Manhã", "cafe-da-manha"),
    ("Hello, World!", "hello-world"),
    ("  Multiple   Spaces  ", "multiple-spaces"),
    ("Ação & Reação", "acao-reacao"),
    ("Já-virou-slug?", "ja-virou-slug"),
]


def _check(fn: Callable[[str], str], input_text: str, expected: str) -> tuple[bool, str]:
    """Roda fn e retorna (ok, result). Captura exceções como falha."""
    try:
        result = fn(input_text)
        return result == expected, result
    except Exception as e:  # noqa: BLE001 (captura como falha do teste)
        return False, f"ERRO: {e}"


def main() -> int:
    INPUT_W, ESP_W, GEN_W, FIX_W = 26, 20, 25, 20
    header = (
        f"{'INPUT':<{INPUT_W}} | {'ESPERADO':<{ESP_W}} | "
        f"{'GENERATED':<{GEN_W}} | {'FIXED':<{FIX_W}}"
    )
    sep = "-" * (INPUT_W + ESP_W + GEN_W + FIX_W + 9)
    print(header)
    print(sep)

    gen_pass = fixed_pass = 0
    total = len(TEST_CASES)

    for input_text, expected in TEST_CASES:
        gen_ok, gen_result = _check(slugify_generated, input_text, expected)
        fixed_ok, fixed_result = _check(slugify_fixed, input_text, expected)

        gen_pass += gen_ok
        fixed_pass += fixed_ok

        gen_cell = f"{'✓' if gen_ok else '✗'} {gen_result}"[:GEN_W]
        fixed_cell = f"{'✓' if fixed_ok else '✗'} {fixed_result}"[:FIX_W]

        print(
            f"{input_text[:INPUT_W]:<{INPUT_W}} | "
            f"{expected[:ESP_W]:<{ESP_W}} | "
            f"{gen_cell:<{GEN_W}} | "
            f"{fixed_cell:<{FIX_W}}"
        )

    print()
    print(f"generated.py: {gen_pass}/{total} passou ({100 * gen_pass // total}%)")
    print(f"fixed.py:     {fixed_pass}/{total} passou ({100 * fixed_pass // total}%)")
    return 0 if fixed_pass == total else 1


if __name__ == "__main__":
    sys.exit(main())