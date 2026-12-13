"""Laço de reparo inspirado em MaxSAT (raciocínio simbólico sobre a KB).

Uso:
    from .maxsat_repair import repair
    result = repair(
        board     = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]],
        solver_fn = lambda b: ltn_solve(b, max_iter=500),
        clauses   = build_kb(board),
        heuristic = 'degree',    # 'degree' | 'random' | 'greedy'
        max_iter  = 10,
    )
"""
from __future__ import annotations
import copy
import random
from typing import Callable, Dict, List, Tuple
from .kb import Clause, build_kb, N


def _eval_literal(board, lit):
    r, c, k, sign = lit
    cell = board[r - 1][c - 1]
    if cell == 0:
        return 0
    is_true = (cell == k)
    return int(is_true) if sign == +1 else int(not is_true)


def clause_satisfied(board, clause) -> bool:
    return any(_eval_literal(board, lit) for lit in clause)


def count_violations(board, clauses) -> int:
    return sum(1 for cl in clauses if not clause_satisfied(board, cl))


def violated_clauses(board, clauses) -> List[int]:
    return [i for i, cl in enumerate(clauses)
            if not clause_satisfied(board, cl)]


def _cells_of_clause(clause):
    seen = set()
    cells = []
    for (r, c, _, _) in clause:
        if (r, c) not in seen:
            seen.add((r, c))
            cells.append((r, c))
    return cells


# Heurísticas (TODO)
def heuristic_degree(board, clauses, violadas, k=1):
    """Reseta as k células em mais cláusulas violadas (TODO)."""
    # TODO
    raise NotImplementedError


def heuristic_random(board, clauses, violadas, k=1, rng=None):
    """Escolhe k células aleatórias entre as violadas (TODO)."""
    # TODO
    raise NotImplementedError


def heuristic_greedy(board, clauses, violadas, k=1):
    """Para cada célula candidata, testa reset e conta violações restantes;
    escolhe as k que mais reduzem (TODO)."""
    # TODO
    raise NotImplementedError


HEURISTICS = {
    'degree': heuristic_degree,
    'random': heuristic_random,
    'greedy': heuristic_greedy,
}


# Laço principal (TODO)
def repair(board, solver_fn, clauses=None, heuristic="degree",
           max_iter=10, k_reset=1, seed=0, verbose=True) -> Dict:
    """Laço de reparo estilo MaxSAT (TODO).

    Retorna dict: 'solved', 'board', 'n_repairs', 'history'.
    O 'history' é lista de dicts com 'iter', 'n_viol', 'reset_cells',
    'board'. Deve ser mostrado no relatório.
    """
    # TODO
    raise NotImplementedError
