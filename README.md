# ai-code-review-diff

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_ai-code-review-diff/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_ai-code-review-diff/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-7%20passed-brightgreen)

Compara código gerado por IA (com bugs) vs. versão corrigida, com testes que expõem cada bug.

**Prova que eu reviso o código que a IA gera — não confio cegamente.**

## Em 30 segundos

- **Problema:** código gerado por IA parece correto mas carrega bugs sutis de borda.
- **Decisão:** contrapor `generated.py` (com bugs) a `fixed.py` e escrever testes que expõem cada falha.
- **Prova:** 3 bugs identificados, corrigidos e cobertos por testes que falham no gerado e passam no corrigido.
- **Limitação:** diff didático e pequeno; não simula revisão de PR grande.

## Contexto

Prompt usado (Cursor / Copilot / Manus — equivalente):

> "Escreva uma função `slugify(text: str) -> str` em Python que converta um texto
> em slug (minúsculo, espaços para hífen). Simples."

O modelo gerou `generated.py`. Eu revisei, encontrei 3 bugs, corrigi em `fixed.py`,
e escrevi `tests.py` que expõe cada bug e valida a correção.

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `generated.py` | Versão como a IA gerou (com bugs) |
| `fixed.py` | Versão corrigida por mim |
| `tests.py` | 7 casos que expõem os bugs e validam a correção |

## Rodar

```bash
python run.py       # executa tests.py
python tests.py     # equivalente
```

Sem dependências externas (stdlib only). Não precisa de venv.

## O que prova

- **Reconheço bugs** em código gerado por IA (não só aceito o que veio)
- **Sei explicar** cada bug e a correção (documentado abaixo)
- **Escrevo testes** que pegam o bug antes da correção e passam depois
- **Entendo impacto real**: acentos são invisíveis em inglês, explodem em PT-BR
- **Diferencio** o que a IA acertou do que ela errou — não é "IA é ruim", é "IA acertou X, errou Y"

## Output real

```text
INPUT                      | ESPERADO             | GENERATED                 | FIXED               
----------------------------------------------------------------------------------------------------
already-slugified          | already-slugified    | ✓ already-slugified       | ✓ already-slugified 
hello world                | hello-world          | ✓ hello-world             | ✓ hello-world       
Café da Manhã              | cafe-da-manha        | ✗ café-da-manhã           | ✓ cafe-da-manha     
Hello, World!              | hello-world          | ✗ hello,-world!           | ✓ hello-world       
  Multiple   Spaces        | multiple-spaces      | ✗ -multiple-spaces-       | ✓ multiple-spaces   
Ação & Reação              | acao-reacao          | ✗ ação-&-reação           | ✓ acao-reacao       
Já-virou-slug?             | ja-virou-slug        | ✗ já-virou-slug?          | ✓ ja-virou-slug     

generated.py: 2/7 passou (28%)
fixed.py:     7/7 passou (100%)
```

## Análise — o que a IA gerou, o que eu corrigi, e por quê

### O que a IA gerou (`generated.py`)

```python
def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r'\s+', '-', text)
    return text
```

Funciona para casos triviais (`"hello world"` → `"hello-world"`), mas falha em 5 de 7 casos reais.

### Bugs que eu identifiquei

#### Bug 1 — Não remove acentos (crítico para PT-BR)**

- Input: `"Café da Manhã"` → AI: `"café-da-manhã"` (esperado: `"cafe-da-manha"`)
- Impacto: URLs com caracteres não-ASCII quebram em SEO, redirects, alguns CDNs
- Fix: `unicodedata.normalize("NFKD", text)` + remover combining chars

#### Bug 2 — Não remove pontuação**

- Input: `"Hello, World!"` → AI: `"hello,-world!"` (esperado: `"hello-world"`)
- Impacto: slugs com `,-!` são inválidos em muitos contextos
- Fix: `re.sub(r"[^a-z0-9]+", "-", text)` substitui qualquer sequência não-alfanumérica

#### Bug 3 — Não trata múltiplos espaços nem hífens nas pontas

- Input: `"  Multiple   Spaces  "` → AI: `"-multiple-spaces-"` (esperado: `"multiple-spaces"`)
- Impacto: hífens duplicados e nas pontas quebram URLs
- Fix: `text.strip("-")` no final

### Como eu corrigi (`fixed.py`)

```python
def slugify(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in nfkd if not unicodedata.combining(c))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")
```

Cada linha ataca um bug específico. Os testes em `tests.py` validam cada fix.

### Resultado

| Versão | Acurácia |
| --- | --- |
| `generated.py` (IA) | **2/7 (28%)** — só os casos triviais sem acento/pontuação |
| `fixed.py` (corrigido) | **7/7 (100%)** |

A diferença 2/7 → 7/7 é a métrica objetiva de que a revisão funcionou.

### Por que isso importa

Slug é um caso onde **bugs só aparecem em testes com dados do domínio**. Em inglês, o código da IA está 100% correto. Em PT-BR, falha em 5/7 casos. Isso vale para qualquer código gerado por IA: **ela acerta o caminho felizes, mas erra edge cases do seu domínio**.

Se eu não tivesse testado com `"Café da Manhã"`, `"Hello, World!"`, `"  Multiple   Spaces  "`, esse código iria para produção com 3 bugs reais — e ninguém notaria até um usuário reclamar.

## Limitação

- Só cobre slug — para mostrar revisão em outros contextos, seria preciso mais exemplos
- `generated.py` é uma versão simplificada; modelos melhores (Claude, GPT-4) já geram versão mais completa
- Não há teste com `None` ou input não-string — o código da IA crasharia nesses casos (não documentado aqui para manter foco nos 3 bugs)
- Sem cobertura de casos extremos (texto vazio, só símbolos)
- A "ferramenta de IA usada" foi Cursor como exemplo — o prompt está documentado; o mesmo prompt em outra ferramenta pode gerar código diferente

## Estrutura

```text
06-ai-code-review-diff/
├── generated.py     # versão gerada por IA (com bugs)
├── fixed.py         # versão corrigida por mim
├── tests.py         # testes que expõem os bugs e validam a correção
├── .gitignore       # __pycache__/
└── README.md
```
