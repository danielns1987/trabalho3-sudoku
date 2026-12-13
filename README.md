# Trabalho 3 — Raciocínio em NeSy AI: Sudoku 4x4 com LTN, LBM e MaxSAT

**Disciplina:** Inteligência Artificial Neuro-Simbólica
**Professor:** Edjard Mota — ICOMP/UFAM
**Prazo:** 3 semanas (ver ENUNCIADO.pdf)

Este é um template. Faça fork e entregue o link do seu repositório GitHub.

---

## O que é este trabalho

O material da disciplina apresenta o Sudoku como exemplo de raciocínio em
NeSy AI (slides 7–15), mostra que RBM é um modelo generativo (slide 16) e
que LBM estende RBM com restrições lógicas (slides 18–19).

Você deve implementar e comparar **três formas de raciocinar** sobre a
mesma base de conhecimento (as regras do Sudoku):

1. **LTN** — raciocínio por diferenciação (gradiente).
2. **LBM** — raciocínio por amostragem (SA). Como LBM estende um RBM
   (modelo generativo), ele gera soluções.
3. **MaxSAT repair** — raciocínio simbólico sobre a KB: quando LTN ou
   LBM ficam presos, o MaxSAT identifica quais pistas relaxar e
   re-invoca o solver.

---

## Escopo

- Sudoku 4x4 (16 células, 4 blocos 2x2, valores 1–4).
- 64 variáveis proposicionais x[r,c,k].
- KB com 448 cláusulas base (+ uma unitária por célula pré-preenchida).

---

## Instalação

Requer Python 3.10+.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No Windows, o comando de ativação é:

```bash
.venv\Scripts\activate
```

---

## Verificação rápida da instalação

Com o ambiente virtual ativo, execute:

```bash
python -m sudoku.kb
```

Deve aparecer um `NotImplementedError` — **isso é o esperado**, porque as
funções ainda são stubs vazios que você vai implementar. Se aparecer esse
erro, sua instalação está correta.

---

## Estrutura do repositório

```
trabalho3-sudoku/
├── README.md                        ← este arquivo (atualize ao terminar)
├── ENUNCIADO.tex / .pdf             ← enunciado completo
├── requirements.txt
├── .gitignore
├── docs/
│   ├── teoria.md                    ← leitura obrigatória
│   ├── neurosymbolic_resumo.md      ← resumo de NeSy AI
│   └── ANALISE.md                   ← template que você preenche (entrega)
├── sudoku/
│   ├── __init__.py
│   ├── kb.py                        ← cláusulas R1–R5 (TODO)
│   ├── ltn_solver.py                ← solucionador LTN (TODO em R2–R4)
│   ├── lbm_solver.py                ← solucionador LBM (TODO)
│   ├── maxsat_repair.py             ← laço MaxSAT (TODO)
│   ├── experiments.py               ← reprodução dos experimentos (TODO)
│   └── _grader.py                   ← NÃO MODIFICAR (uso do professor)
└── data/
    └── sample_boards.csv            ← 6 tabuleiros de exemplo
```

---

## Validação cruzada com SAT solver (opcional, recomendado)

A função `write_cnf` em `sudoku/kb.py` exporta sua KB para o formato
DIMACS CNF, que qualquer SAT solver entende. Isso serve para **validar
sua KB de forma independente** do `_grader.py`: se o Minisat disser
`SATISFIABLE`, sua KB está correta.

### Como rodar

**Passo 1 — Gerar o arquivo `.cnf` a partir do seu tabuleiro**

Abra o terminal na raiz do projeto e execute:

```bash
python3 -c "
from sudoku.kb import build_kb, write_cnf
board = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]]
kb = build_kb(board)
write_cnf(kb, 'sudoku.cnf')
print(f'KB gerada com {len(kb)} cláusulas')
"
```

Isso cria o arquivo `sudoku.cnf` na raiz do projeto.

**Passo 2 — Instalar um SAT solver (uma vez só)**

No macOS (via Homebrew):

```bash
brew install minisat
```

No Linux (Ubuntu/Debian):

```bash
sudo apt install minisat
```

Alternativa em Python (funciona em qualquer sistema):

```bash
pip install python-sat
```

**Passo 3 — Rodar o solver no arquivo `.cnf`**

Com Minisat:

```bash
minisat sudoku.cnf resultado.txt
```

Saída esperada:

```
SATISFIABLE
```

Ou, se usar `python-sat`:

```bash
python3 -c "
from pysat.solvers import Minisat22
with open('sudoku.cnf') as f:
    lines = [l for l in f if not l.startswith('p') and not l.startswith('c')]
with Minisat22(bootstrap_with=[[int(x) for x in l.split()[:-1]] for l in lines]) as s:
    print('SATISFIABLE' if s.solve() else 'UNSATISFIABLE')
"
```

### Interpretando o resultado

| Resposta | Significado |
|---|---|
| `SATISFIABLE` | Sua KB está correta e o tabuleiro tem solução |
| `UNSATISFIABLE` | Sua KB tem erro (regra mal codificada) OU o tabuleiro é inconsistente |

Se o `_grader.py` disser OK mas o Minisat disser `UNSATISFIABLE`,
há um bug na sua KB.

### Onde encaixar no seu código

Se quiser integrar no `experiments.py`, adicione ao final de `run_one`:

```python
from sudoku.kb import write_cnf
write_cnf(build_kb(board), f"sudoku_{board_idx}.cnf")
```

Isso salva um `.cnf` por instância, útil para debug.

---

## Como rodar os experimentos

Depois de implementar tudo, execute a partir da raiz do projeto:

```bash
python -m sudoku.experiments \
    --benchmark data/sample_boards.csv \
    --out results.csv \
    --methods ltn lbm ltn+maxsat lbm+maxsat \
    --timeout 120
```

Isso gera `results.csv` com uma linha por (tabuleiro × método).

---

## Entregáveis (no seu repositório GitHub)

1. Código com **todos os `TODO`/`NotImplementedError` resolvidos**.
2. `docs/ANALISE.md` preenchido (≥ 1200 palavras).
3. `README.md` **atualizado** com:
   - instruções de reprodução dos seus experimentos;
   - tabela com os resultados obtidos;
   - link para o vídeo de demonstração (opcional).
4. (Opcional, +5%) `relatorio.pdf` ≤ 6 páginas, formato SBC.

---

## Equipes

- **3 a 6 pessoas**.
- Um repositório por equipe.
- O `ANALISE.md` deve indicar **quem escreveu qual seção**.
- Discussão entre equipes é permitida; **compartilhar código é proibido**.

---

## Dúvidas

- Abra uma **issue** no repositório da disciplina.
- Ou mande e-mail para `edjard@icomp.ufam.edu.br`.
