"""Solucionador LTN para Sudoku 4x4 (raciocínio por diferenciação)."""
from __future__ import annotations
import torch
import ltn
from typing import List
from .kb import N


class LTNSudoku(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.x_tensor = torch.nn.Parameter(torch.zeros(N, N, N))

    def x(self, r, c, k):
        return torch.sigmoid(self.x_tensor[r.long(), c.long(), k.long()])

    def x_block(self, b, dr, dc, k):
        xb = (self.x_tensor
              .reshape(2, 2, 2, 2, N)
              .permute(0, 2, 1, 3, 4)
              .reshape(4, 2, 2, N))
        return torch.sigmoid(xb[b.long(), dr.long(), dc.long(), k.long()])


def compute_R1(x_fn, r, c, k, k1, k2) -> torch.Tensor:
    """R1: cada célula tem exatamente um número (FORNECIDO como referência)."""
    at_least = ltn.Exists(k, x_fn(r, c, k))
    neq      = ltn.Not(ltn.eq(k1, k2))
    both     = ltn.And(x_fn(r, c, k1), x_fn(r, c, k2))
    at_most  = ltn.Forall(k1, ltn.Forall(k2, ltn.Implies(neq, ltn.Not(both))))
    return ltn.Forall(r, ltn.Forall(c, ltn.And(at_least, at_most)))


def compute_R2(x_fn, r, c, k, c1, c2) -> torch.Tensor:
    """R2: cada número 1x por linha (TODO — mesmo padrão de R1)."""
    # TODO
    raise NotImplementedError


def compute_R3(x_fn, r, c, k, r1, r2) -> torch.Tensor:
    """R3: cada número 1x por coluna (TODO)."""
    # TODO
    raise NotImplementedError


def compute_R4(x_fn_block, b, k, dr, dc, dr1, dc1, dr2, dc2) -> torch.Tensor:
    """R4: cada número 1x por bloco 2x2 (TODO)."""
    # TODO
    raise NotImplementedError


def prefilled_loss(x_tensor, board):
    mask = torch.zeros(N, N, N)
    for r in range(N):
        for c in range(N):
            k = board[r][c]
            if k > 0:
                mask[r, c, k - 1] = 1.0
    probs = torch.sigmoid(x_tensor)
    return ((1.0 - probs) * mask).pow(2).sum()


def ltn_loss(model, board, lambda_prefilled=10.0):
    """L = (1 - SatAgg(R1,R2,R3,R4)) + lambda * prefilled_loss (TODO)."""
    # TODO
    raise NotImplementedError


def solve(board, max_iter=2000, lr=1e-2, lambda_prefilled=10.0, seed=0) -> dict:
    """Loop de treino com Adam. Retorna dict com 'board', 'sat', 'iters',
    'converged', 'trace' (TODO)."""
    # TODO
    raise NotImplementedError


def extract_solution(model, board):
    """argmax_k sigmoid(x_tensor[r,c,k]); preserva fixas (TODO)."""
    # TODO
    raise NotImplementedError
