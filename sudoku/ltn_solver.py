"""Solucionador LTN para Sudoku 4x4 (raciocínio por diferenciação)."""
from __future__ import annotations
import time
import torch
import ltn
from typing import List
from .kb import N, build_kb, rule_of_clause, _cell_value

# --- Operadores fuzzy (LTNtorch) ---------------------------------------------
# O LTNtorch não expõe ltn.Not / ltn.And / ... prontos: é preciso embrulhar os
# operadores de ltn.fuzzy_ops em ltn.Connective / ltn.Quantifier.
#   Not      : 1 - a                         (negação padrão)
#   And      : a * b                         (t-norma produto)
#   Implies  : 1 - a + a*b                   (Reichenbach, diferenciável)
#   Exists   : pMean(p=2)                    (generalização suave do "max")
#   Forall   : pMeanError(p=2)               (generalização suave do "min")
#   eq       : predicado de igualdade entre índices (1.0 se iguais, senão 0.0)
Not = ltn.Connective(ltn.fuzzy_ops.NotStandard())
And = ltn.Connective(ltn.fuzzy_ops.AndProd())
Implies = ltn.Connective(ltn.fuzzy_ops.ImpliesReichenbach())
_Exists = ltn.Quantifier(ltn.fuzzy_ops.AggregPMean(), quantifier="e")
_Forall = ltn.Quantifier(ltn.fuzzy_ops.AggregPMeanError(), quantifier="f")
P = {"e": 2, "f": 2}      # p atual dos quantificadores; o treino faz o "p-schedule"


def Exists(*a, **k):
    return _Exists(*a, p=P["e"], **k)


def Forall(*a, **k):
    return _Forall(*a, p=P["f"], **k)
eq = ltn.Predicate(func=lambda a, b: (a == b).float().squeeze(-1))
SatAgg = ltn.fuzzy_ops.SatAgg()


class LTNSudoku(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.x_tensor = torch.nn.Parameter(torch.zeros(N, N, N))

    def x(self, r, c, k):
        return torch.sigmoid(self.x_tensor[r.long().squeeze(-1),
                                           c.long().squeeze(-1),
                                           k.long().squeeze(-1)])

    def x_block(self, b, dr, dc, k):
        xb = (self.x_tensor
              .reshape(2, 2, 2, 2, N)
              .permute(0, 2, 1, 3, 4)
              .reshape(4, 2, 2, N))
        return torch.sigmoid(xb[b.long().squeeze(-1), dr.long().squeeze(-1),
                                dc.long().squeeze(-1), k.long().squeeze(-1)])


def compute_R1(x_fn, r, c, k, k1, k2) -> torch.Tensor:
    """R1: cada célula tem exatamente um número (FORNECIDO como referência)."""
    at_least = Exists(k, x_fn(r, c, k))
    neq      = Not(eq(k1, k2))
    both     = And(x_fn(r, c, k1), x_fn(r, c, k2))
    at_most  = Forall(k1, Forall(k2, Implies(neq, Not(both))))
    return Forall(r, Forall(c, And(at_least, at_most)))


def compute_R2(x_fn, r, c, k, c1, c2) -> torch.Tensor:
    """R2: cada número 1x por linha. Mesmo padrão de R1, com (r,k) fixos e a
    coluna variando."""
    at_least = Exists(c, x_fn(r, c, k))
    neq      = Not(eq(c1, c2))
    both     = And(x_fn(r, c1, k), x_fn(r, c2, k))
    at_most  = Forall(c1, Forall(c2, Implies(neq, Not(both))))
    return Forall(r, Forall(k, And(at_least, at_most)))


def compute_R3(x_fn, r, c, k, r1, r2) -> torch.Tensor:
    """R3: cada número 1x por coluna (linhas variando, c e k fixos)."""
    at_least = Exists(r, x_fn(r, c, k))
    neq      = Not(eq(r1, r2))
    both     = And(x_fn(r1, c, k), x_fn(r2, c, k))
    at_most  = Forall(r1, Forall(r2, Implies(neq, Not(both))))
    return Forall(c, Forall(k, And(at_least, at_most)))


def compute_R4(x_fn_block, b, k, dr, dc, dr1, dc1, dr2, dc2) -> torch.Tensor:
    """R4: cada número 1x por bloco 2x2. A posição dentro do bloco é o par
    (dr, dc); duas posições são diferentes se dr OU dc diferem."""
    at_least = Exists([dr, dc], x_fn_block(b, dr, dc, k))
    mesma    = And(eq(dr1, dr2), eq(dc1, dc2))
    both     = And(x_fn_block(b, dr1, dc1, k), x_fn_block(b, dr2, dc2, k))
    at_most  = Forall([dr1, dc1, dr2, dc2], Implies(Not(mesma), Not(both)))
    return Forall(b, Forall(k, And(at_least, at_most)))


def prefilled_loss(x_tensor, board):
    mask = torch.zeros(N, N, N)
    for r in range(N):
        for c in range(N):
            k = board[r][c]
            if k > 0:
                mask[r, c, k - 1] = 1.0
    probs = torch.sigmoid(x_tensor)
    return ((1.0 - probs) * mask).pow(2).sum()


def _formulas(model):
    """Constrói R1..R4 avaliadas no estado atual do modelo."""
    V = lambda nome, n=N: ltn.Variable(nome, torch.arange(n))
    r, c, k, k1, k2 = V("r"), V("c"), V("k"), V("k1"), V("k2")
    c1, c2, r1, r2 = V("c1"), V("c2"), V("r1"), V("r2")
    b = V("b", 4)
    dr, dc, dr1, dc1, dr2, dc2 = (V(n, 2) for n in ("dr", "dc", "dr1", "dc1", "dr2", "dc2"))
    x_fn = ltn.Predicate(func=lambda r, c, k: model.x(r, c, k))
    xb_fn = ltn.Predicate(func=lambda b, dr, dc, k: model.x_block(b, dr, dc, k))
    return [compute_R1(x_fn, r, c, k, k1, k2),
            compute_R2(x_fn, r, c, k, c1, c2),
            compute_R3(x_fn, r, c, k, r1, r2),
            compute_R4(xb_fn, b, k, dr, dc, dr1, dc1, dr2, dc2)]


def ltn_loss(model, board, lambda_prefilled=10.0):
    """L = (1 - SatAgg(R1,R2,R3,R4)) + lambda * prefilled_loss.

    Retorna (loss, sat) para o laço de treino poder registrar a satisfação.
    """
    sat = SatAgg(*_formulas(model))
    loss = (1.0 - sat) + lambda_prefilled * prefilled_loss(model.x_tensor, board)
    return loss, sat


def extract_solution(model, board):
    """argmax_k sigmoid(x_tensor[r,c,k]); preserva fixas."""
    with torch.no_grad():
        arg = (torch.sigmoid(model.x_tensor).argmax(dim=-1) + 1).tolist()
    return [[_cell_value(board[r][c], r + 1, c + 1) or arg[r][c]
             for c in range(N)] for r in range(N)]


def _violations(board):
    """Cláusulas R1..R4 violadas por um tabuleiro completo (one-hot).

    Devolve (n_viol, {'R1': .., ..., 'R4': ..}); R5 não conta, pois as pistas
    são preservadas pela extração."""
    on = {(r + 1, c + 1, board[r][c]) for r in range(N) for c in range(N)}
    kb = build_kb([[0] * N for _ in range(N)])
    por_regra = {f"R{i}": 0 for i in range(1, 5)}
    for i, cl in enumerate(kb):
        if not any(((r, c, k) in on) == (s == +1) for (r, c, k, s) in cl):
            por_regra[rule_of_clause(i)] += 1
    return sum(por_regra.values()), por_regra


def solve(board, max_iter=2000, lr=0.1, lambda_prefilled=10.0, seed=0,
          check_every=25, p_forall=4, p_exists=2, n_restarts=3) -> dict:
    """Loop de treino com Adam. Retorna dict com 'board', 'sat', 'iters',
    'converged', 'trace' (+ 'n_viol', 'viol_by_rule', 'time', 'restarts').

    Cada tentativa para assim que o tabuleiro decodificado (argmax) viola 0
    cláusulas; se não convergir em max_iter, recomeça com a semente seguinte
    (até n_restarts tentativas) e devolve a melhor. 'iters' soma todas as
    tentativas. trace = lista de (iter, loss, sat, n_viol), com iter contado ao
    longo das tentativas.

    Escolhas que NÃO são as do template (medidas em tabuleiros aleatórios):
      * lr = 0.1 em vez de 1e-2: com 1e-2 o Adam mal sai do lugar.
      * p do Forall (pMeanError) = 4 em vez de 2: com p=2 o treino trava num
        mínimo local (R1 satisfeita, R2-R4 violadas), pois a média quase não
        pune poucas violações entre muitas cláusulas satisfeitas. Um p maior
        aproxima o "min" e põe o gradiente nas piores violações. Mas p grande
        demais (>= 6) volta a travar com poucas pistas.
      * p do Exists (pMean) = 2.
    """
    for r in range(N):
        for c in range(N):
            _cell_value(board[r][c], r + 1, c + 1)     # valida a entrada
    P["e"], P["f"] = p_exists, p_forall

    t0 = time.perf_counter()
    best, trace, offset = None, [], 0
    for rep in range(max(1, n_restarts)):
        torch.manual_seed(seed + rep)
        model = LTNSudoku()
        with torch.no_grad():                           # quebra a simetria
            model.x_tensor.normal_(0.0, 0.1)
        opt = torch.optim.Adam(model.parameters(), lr=lr)
        sat, it = torch.tensor(0.0), 0
        cand, nv, vr = None, None, None
        for it in range(1, max_iter + 1):
            opt.zero_grad()
            loss, sat = ltn_loss(model, board, lambda_prefilled)
            loss.backward()
            opt.step()
            if not torch.isfinite(model.x_tensor).all():
                break                                    # divergiu: reinicia
            if it % check_every == 0 or it == 1 or it == max_iter:
                cand = extract_solution(model, board)
                nv, vr = _violations(cand)
                trace.append((offset + it, float(loss), float(sat), nv))
                if nv == 0:
                    break
        offset += it
        if cand is not None and (best is None or nv < best['n_viol']):
            best = {'board': cand, 'sat': float(sat), 'n_viol': nv,
                    'viol_by_rule': vr, 'restarts': rep}
        if best is not None and best['n_viol'] == 0:
            break
    best.update(iters=offset, converged=best['n_viol'] == 0, trace=trace,
                time=time.perf_counter() - t0)
    return best


if __name__ == "__main__":
    board = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
    res = solve(board)
    print(f"Convergiu: {res['converged']}  iters: {res['iters']}  "
          f"sat: {res['sat']:.4f}  viol: {res['n_viol']}  tempo: {res['time']:.2f}s")
    for row in res['board']:
        print(row)
