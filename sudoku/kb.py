"""Geração programática da KB do Sudoku 4x4."""
from __future__ import annotations
from itertools import combinations
from math import comb
from typing import List, Tuple

N = 4
BLOCK = 2
N_BLOCKS = (N // BLOCK) ** 2   # derivado de N e BLOCK (4 no 4x4, 9 no 9x9)
# Literal = (r, c, k, sinal), com r, c, k em 1..4.
#   sinal = +1  ->  x_{r,c,k}
#   sinal = -1  ->  NOT x_{r,c,k}
# Clause = lista de literais ligados por OR.
Literal = Tuple[int, int, int, int]
Clause  = List[Literal]


def block_cells(b: int) -> List[Tuple[int, int]]:
    """Retorna as 4 células do bloco b (1..4)."""
    r0 = ((b - 1) // BLOCK) * BLOCK
    c0 = ((b - 1) % BLOCK) * BLOCK
    return [(r0 + dr, c0 + dc) for dr in range(1, BLOCK + 1)
                                 for dc in range(1, BLOCK + 1)]


def block_of(r: int, c: int) -> int:
    """Bloco b (1..4) que contém a célula (r, c)."""
    return ((r - 1) // BLOCK) * BLOCK + ((c - 1) // BLOCK) + 1


# R1 — cada célula tem exatamente um número
def clause_cell_has_value(r: int, c: int) -> Clause:
    """R1a: x_{r,c,1} OR x_{r,c,2} OR x_{r,c,3} OR x_{r,c,4}."""
    return [(r, c, k, +1) for k in range(1, N + 1)]


def clause_cell_unique(r: int, c: int) -> List[Clause]:
    """R1b: C(4,2) = 6 cláusulas binárias NOT(x_{r,c,k1} AND x_{r,c,k2})."""
    # De Morgan: NOT(a AND b) == (NOT a) OR (NOT b)
    return [[(r, c, k1, -1), (r, c, k2, -1)]
            for k1, k2 in combinations(range(1, N + 1), 2)]


# R2 — cada número 1x por linha
def clause_row_has_value(r: int, k: int) -> Clause:
    """R2a: x_{r,1,k} OR x_{r,2,k} OR x_{r,3,k} OR x_{r,4,k}."""
    return [(r, c, k, +1) for c in range(1, N + 1)]


def clause_row_unique(r: int, k: int) -> List[Clause]:
    """R2b: 6 cláusulas binárias sobre pares de colunas."""
    return [[(r, c1, k, -1), (r, c2, k, -1)]
            for c1, c2 in combinations(range(1, N + 1), 2)]


# R3 — cada número 1x por coluna
def clause_col_has_value(c: int, k: int) -> Clause:
    """R3a: x_{1,c,k} OR x_{2,c,k} OR x_{3,c,k} OR x_{4,c,k}."""
    return [(r, c, k, +1) for r in range(1, N + 1)]


def clause_col_unique(c: int, k: int) -> List[Clause]:
    """R3b: 6 cláusulas binárias sobre pares de linhas."""
    return [[(r1, c, k, -1), (r2, c, k, -1)]
            for r1, r2 in combinations(range(1, N + 1), 2)]


# R4 — cada número 1x por bloco 2x2
def clause_block_has_value(b: int, k: int) -> Clause:
    """R4a: OR_{(r,c) em block(b)} x_{r,c,k}."""
    return [(r, c, k, +1) for (r, c) in block_cells(b)]


def clause_block_unique(b: int, k: int) -> List[Clause]:
    """R4b: 6 cláusulas binárias para pares distintos do bloco."""
    return [[(r1, c1, k, -1), (r2, c2, k, -1)]
            for (r1, c1), (r2, c2) in combinations(block_cells(b), 2)]


# R5 — células pré-preenchidas
def _cell_value(v, r: int, c: int) -> int:
    """Valor (0..N) da célula (r,c), recusando o que int() truncaria em silêncio:
    bool, float não inteiro (inclui NaN), texto, None e valores fora de 0..N."""
    k = None
    try:
        if int(v) == v:          # 3 e 3.0 passam; 2.7, NaN e "3" não
            k = int(v)
    except (TypeError, ValueError, OverflowError):
        pass
    eh_bool = isinstance(v, bool) or getattr(getattr(v, "dtype", None), "kind", "") == "b"
    if k is None or eh_bool or not 0 <= k <= N:
        raise ValueError(
            f"Valor {v!r} inválido na célula ({r},{c}): use 0 (vazio) ou um inteiro de 1 a {N}.")
    return k


def clause_prefilled(board: List[List[int]]) -> List[Clause]:
    """R5: para cada (r,c) com board[r-1][c-1] = k != 0, emite [(r,c,k,+1)]."""
    if len(board) != N or any(len(row) != N for row in board):
        raise ValueError(f"O tabuleiro deve ser {N}x{N}.")
    clauses: List[Clause] = []
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            k = _cell_value(board[r - 1][c - 1], r, c)
            if k != 0:
                clauses.append([(r, c, k, +1)])
    return clauses


# KB completa
def build_kb(board: List[List[int]]) -> List[Clause]:
    """KB = R1 U R2 U R3 U R4 U R5. Contagem esperada: 448 + p.

    As cláusulas saem NESSA ORDEM: R1, R2, R3, R4 e por último R5. Cada uma de
    R1..R4 ocupa RULE_SIZE (=112) posições seguidas, então o índice de uma
    cláusula diz de qual regra ela veio (ver rule_of_clause). Nada é removido,
    nem as cláusulas repetidas: as binárias de linha/coluna dentro de um bloco
    aparecem em R2/R3 e de novo em R4, e a contagem 448 do enunciado as inclui.
    """
    kb: List[Clause] = []

    # R1: 16 células x (1 "tem valor" + 6 "único") = 112
    for r in range(1, N + 1):
        for c in range(1, N + 1):
            kb.append(clause_cell_has_value(r, c))
            kb.extend(clause_cell_unique(r, c))

    # R2: 4 linhas x 4 valores x 7 = 112
    for r in range(1, N + 1):
        for k in range(1, N + 1):
            kb.append(clause_row_has_value(r, k))
            kb.extend(clause_row_unique(r, k))

    # R3: 4 colunas x 4 valores x 7 = 112
    for c in range(1, N + 1):
        for k in range(1, N + 1):
            kb.append(clause_col_has_value(c, k))
            kb.extend(clause_col_unique(c, k))

    # R4: 4 blocos x 4 valores x 7 = 112
    for b in range(1, N_BLOCKS + 1):
        for k in range(1, N + 1):
            kb.append(clause_block_has_value(b, k))
            kb.extend(clause_block_unique(b, k))

    # R5: uma unitária por pista (p cláusulas)
    kb.extend(clause_prefilled(board))
    return kb


# Posição de cada regra dentro de build_kb (útil para contar violações por regra)
RULE_SIZE = N * N * (1 + comb(N, 2))   # 16 x (1 + 6) = 112 cláusulas por regra
N_BASE = 4 * RULE_SIZE                 # 448 = R1..R4 (sem R5)


def rule_of_clause(i: int, n_clauses: int | None = None) -> str:
    """Rótulo da regra ('R1'..'R5') da i-ésima cláusula (0-indexada) de build_kb.

    Índices 0..111 -> R1, 112..223 -> R2, 224..335 -> R3, 336..447 -> R4 e
    448 em diante -> R5. Serve para separar as violações por regra na análise.
    Índice fora da KB dá IndexError (em vez de virar 'R5' em silêncio): passe
    n_clauses=len(kb) para o limite exato; sem ele vale o máximo possível,
    448 + 16 pistas.
    """
    limite = N_BASE + N * N if n_clauses is None else n_clauses
    if not 0 <= i < limite:
        raise IndexError(f"Índice de cláusula {i} fora de 0..{limite - 1}.")
    return f"R{min(i // RULE_SIZE, 4) + 1}"


# DIMACS
def var_index(r: int, c: int, k: int) -> int:
    """(r,c,k) 1-indexado -> inteiro 1..64 para DIMACS."""
    return (r - 1) * (N * N) + (c - 1) * N + k

def write_cnf(clauses: List[Clause], path: str) -> None:
    """Exporta a KB para o formato DIMACS CNF.

    Formato de cada linha do arquivo:
        <lit1> <lit2> ... <litn> 0
    onde lit > 0 codifica x_{r,c,k} e lit < 0 codifica NOT x_{r,c,k}.

    Uso típico (validação cruzada com SAT solver externo):
        from sudoku.kb import build_kb, write_cnf
        kb = build_kb(board)
        write_cnf(kb, "sudoku.cnf")
        # depois: minisat sudoku.cnf resultado.txt

    Compatível com Minisat, Glucose, CryptoMiniSat e pySAT.
    """
    n_vars = N * N * N
    with open(path, "w") as f:
        f.write(f"p cnf {n_vars} {len(clauses)}\n")
        for cl in clauses:
            lits = []
            for (r, c, k, sign) in cl:
                idx = var_index(r, c, k)
                lits.append(idx if sign == +1 else -idx)
            f.write(" ".join(map(str, lits)) + " 0\n")


if __name__ == "__main__":
    # Autoverificação rápida:  python -m sudoku.kb
    from collections import Counter

    vazio = [[0] * N for _ in range(N)]
    exemplo = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]  # 4 pistas
    kb0, kb1 = build_kb(vazio), build_kb(exemplo)

    n4 = sum(len(cl) == 4 for cl in kb0)
    n2 = sum(len(cl) == 2 for cl in kb0)
    assert len(kb0) == 448 and (n4, n2) == (64, 384), "R1-R4 devem somar 448"
    assert len(kb1) == 448 + 4, "R5 deve acrescentar uma unitária por pista"
    por_regra = Counter(rule_of_clause(i) for i in range(len(kb1)))
    assert por_regra == {"R1": 112, "R2": 112, "R3": 112, "R4": 112, "R5": 4}

    print(f"KB sem pistas : {len(kb0)} cláusulas ({n4} de tamanho 4 + {n2} binárias)  OK")
    print(f"KB com 4 pistas: {len(kb1)} cláusulas "
          + ", ".join(f"{r}={por_regra[r]}" for r in sorted(por_regra)) + "  OK")
