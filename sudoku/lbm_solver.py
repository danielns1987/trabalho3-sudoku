"""Solucionador LBM para Sudoku 4x4 (raciocínio por amostragem)."""
from __future__ import annotations
import math
import warnings
import numpy as np
from typing import List
from .kb import Clause, var_index, block_of, _cell_value, N

TRACE_EVERY = 100   # a cada quantos passos do SA entra um ponto no trace


class LogicalBoltzmannMachine:
    def __init__(self, clauses: List[Clause], lam: float = 10.0):
        self.clauses = clauses
        self.lam = lam
        self._clause_idx = self._precompute()

    def _precompute(self):
        """Para cada cláusula, lista de (idx0, sign).

        idx0 = var_index(r,c,k) - 1 é a posição (0..63) da variável em x e
        sign é +1 (literal positivo) ou -1 (literal negado).
        """
        idx = []
        for cl in self.clauses:
            lits = [(var_index(r, c, k) - 1, sign) for (r, c, k, sign) in cl]
            if len({i for i, _ in lits}) != len(lits):
                raise ValueError(f"Cláusula com variável repetida: {cl}")
            idx.append(lits)
        return idx

    def clause_violation(self, x: np.ndarray, i: int) -> float:
        """phi_i(x) = PROD (1 - val_x(l)).

        val_x(l) é x[idx] para literal positivo e 1 - x[idx] para negado.
        Com x em {0,1}: phi_i = 0 se a cláusula é satisfeita e 1 se é violada.
        Com x fracionário vale a mesma fórmula, e phi_i fica entre 0 e 1.
        """
        phi = 1.0
        for idx0, sign in self._clause_idx[i]:
            val = x[idx0] if sign == +1 else 1.0 - x[idx0]
            phi *= 1.0 - val
        return float(phi)

    def energy(self, x: np.ndarray) -> float:
        """E(x) = lambda * SUM_i phi_i(x)."""
        total = sum(self.clause_violation(x, i) for i in range(len(self.clauses)))
        return float(self.lam * total)

    def n_violations(self, x: np.ndarray) -> int:
        """Número de cláusulas violadas (phi_i > 0)."""
        return sum(1 for i in range(len(self.clauses))
                   if self.clause_violation(x, i) > 0.0)

    def sample(self, x_init, n_steps=20_000, tau_init=10.0, tau_final=1.0,
               rng=None):
        """SA com Metropolis-Hastings. Retorna (best_x, best_energy, trace).

        A cada passo escolhe-se um bit livre i ao acaso, propõe-se invertê-lo e
        a proposta é aceita com probabilidade min(1, exp(-(E(x')-E(x)) / tau)).
        A temperatura cai de forma geométrica: tau <- max(tau_final, rho * tau),
        com rho = (tau_final / tau_init) ** (1 / n_steps), de modo que chega a
        tau_final no último passo. Para assim que E = 0.

        Evidência: cada cláusula unitária positiva (as pistas, R5) fixa a
        célula inteira: o valor da pista fica ligado, os outros três desligados,
        e esses bits nunca são propostos. É o que se faz numa RBM com as
        unidades observadas, e nenhuma solução se perde, pois toda solução tem
        as pistas. Os bits dessas células em x_init são sobrescritos.

        Temperatura: como E = lam * (nº de cláusulas violadas), só a razão
        lam / tau importa. O template trazia tau_init=5.0 e tau_final=0.05, mas
        com lam=10 isso começa frio demais (aceita +1 violação com 13%) e passa
        a maior parte dos passos congelado (lam/tau = 200). Em 60 tabuleiros
        aleatórios de 4 pistas (3 partidas de 20000 passos, pistas fixas),
        5.0 -> 0.05 resolveu 47 e 10.0 -> 1.0 resolveu os 60. Para voltar aos
        valores do template, passe tau_init=5.0 e tau_final=0.05.

        x é binário, então E = lam * (nº de cláusulas violadas). Para não
        recalcular as ~450 cláusulas a cada proposta, o laço guarda quantos
        literais verdadeiros cada cláusula tem (violada <=> 0) e só olha as
        ~16 cláusulas onde o bit aparece. best_energy confere com energy().

        O trace é lista de (step, energy, n_viol) do estado atual, com um
        ponto a cada TRACE_EVERY passos, mais o passo 0 e o último.
        """
        if tau_init <= 0 or tau_final <= 0:
            raise ValueError("tau_init e tau_final devem ser > 0.")
        rng = rng if rng is not None else np.random.default_rng()
        lam = self.lam
        n_vars = N ** 3

        x = [1 if v > 0.5 else 0 for v in np.asarray(x_init, dtype=float).ravel()]
        if len(x) != n_vars:
            raise ValueError(f"x_init deve ter {n_vars} posições, veio {len(x)}.")

        # Evidência: células com pista ficam fixas e fora das propostas.
        fixed = {}
        for cl in self.clauses:
            if len(cl) == 1 and cl[0][3] == +1:
                r, c, k, _ = cl[0]
                for kk in range(1, N + 1):
                    fixed[var_index(r, c, kk) - 1] = 1 if kk == k else 0
        for i, v in fixed.items():
            x[i] = v
        free = np.array([i for i in range(n_vars) if i not in fixed], dtype=np.int64)
        if len(free) == 0:
            n_steps = 0                         # nada a propor

        # Para cada variável: cláusulas em que ela aparece positiva / negada.
        pos = [[] for _ in range(n_vars)]
        neg = [[] for _ in range(n_vars)]
        for j, lits in enumerate(self._clause_idx):
            for idx0, sign in lits:
                (pos if sign == +1 else neg)[idx0].append(j)
        # nsat[j] = nº de literais verdadeiros da cláusula j.
        nsat = [sum(1 for idx0, sign in lits if (x[idx0] == 1) == (sign == +1))
                for lits in self._clause_idx]
        viol = sum(1 for s in nsat if s == 0)

        rho = (tau_final / tau_init) ** (1.0 / max(n_steps, 1))
        tau = tau_init
        picks = free[rng.integers(0, max(len(free), 1), size=n_steps)].tolist()
        draws = rng.random(n_steps).tolist()

        best_x, best_viol = x[:], viol
        trace = [(0, lam * viol, viol)]
        step = 0
        while step < n_steps and viol > 0:
            i = picks[step]
            u = draws[step]
            step += 1

            # Variação do nº de cláusulas violadas se o bit i for invertido.
            d = 0
            if x[i] == 0:                       # 0 -> 1
                for j in pos[i]:
                    if nsat[j] == 0:
                        d -= 1                  # vira satisfeita
                for j in neg[i]:
                    if nsat[j] == 1:
                        d += 1                  # vira violada
            else:                               # 1 -> 0
                for j in pos[i]:
                    if nsat[j] == 1:
                        d += 1
                for j in neg[i]:
                    if nsat[j] == 0:
                        d -= 1

            # Metropolis: dE = lam * d.
            if d <= 0 or u < math.exp(-lam * d / tau):
                if x[i] == 0:
                    x[i] = 1
                    for j in pos[i]:
                        nsat[j] += 1
                    for j in neg[i]:
                        nsat[j] -= 1
                else:
                    x[i] = 0
                    for j in pos[i]:
                        nsat[j] -= 1
                    for j in neg[i]:
                        nsat[j] += 1
                viol += d
                if viol < best_viol:
                    best_viol, best_x = viol, x[:]

            tau = max(tau_final, tau * rho)
            if step % TRACE_EVERY == 0:
                trace.append((step, lam * viol, viol))

        if trace[-1][0] != step:
            trace.append((step, lam * viol, viol))
        return np.array(best_x, dtype=np.int8), float(lam * best_viol), trace

    def solve(self, board, n_restarts=3, n_steps=20_000, seed=0) -> dict:
        """Roda o SA a partir do tabuleiro + ruído, com até n_restarts partidas.

        As células com pista ficam fixas (ver sample); o ruído age nas outras.
        Retorna dict com:
          'x'         melhor estado binário (64,)
          'board'     x decodificado, com as pistas preservadas (state_to_board)
          'energy'    E(x) do melhor estado
          'n_viol'    cláusulas violadas por x (a energia olha para x, e o
                      tabuleiro decodificado pode ter outro número)
          'trace'     (step, energy, n_viol); o passo é contado ao longo de
                      todas as partidas, e cada nova partida recomeça em E alta
          'iters'     passos de SA gastos, somando as partidas
          'converged' n_viol == 0
        Para ao achar E = 0. A semente fixa o resultado (mesma semente, mesmo
        resultado), o que permite comparar LTN e LBM par a par.

        A KB da LBM deve ser build_kb(board) do mesmo tabuleiro: as pistas
        entram na energia pelas cláusulas unitárias (R5).
        """
        pistas_kb = {(r, c, k) for cl in self.clauses
                     if len(cl) == 1 and cl[0][3] == +1 for (r, c, k, _) in cl}
        pistas_board = {(r + 1, c + 1, _cell_value(board[r][c], r + 1, c + 1))
                        for r in range(N) for c in range(N) if board[r][c]}
        if pistas_kb != pistas_board:
            warnings.warn(
                "As pistas do tabuleiro não batem com as cláusulas unitárias (R5) "
                "da KB desta LBM. Crie a LBM com build_kb(board) do mesmo "
                "tabuleiro; senão a energia puxa para pistas antigas.",
                stacklevel=2)

        rng = np.random.default_rng(seed)
        best_x, best_e = None, math.inf
        trace, offset = [], 0
        for _ in range(max(1, n_restarts)):
            x0 = board_to_state(board, rng=rng)
            bx, be, tr = self.sample(x0, n_steps=n_steps, rng=rng)
            trace.extend((offset + s, e, v) for (s, e, v) in tr)
            offset += tr[-1][0]
            if be < best_e:
                best_x, best_e = bx, be
            if best_e == 0:
                break

        n_viol = self.n_violations(best_x)
        return {'x': best_x, 'board': state_to_board(best_x, board),
                'energy': best_e, 'n_viol': n_viol, 'trace': trace,
                'iters': offset, 'converged': n_viol == 0}


def board_to_state(board, noise=0.1, rng=None):
    """Tabuleiro 4x4 -> x (64,) com ruído Bernoulli.

    x é a codificação one-hot do tabuleiro: x[r,c,k] = 1 se a célula vale k e
    célula vazia = quatro zeros. Depois cada bit é invertido, de forma
    independente, com probabilidade `noise`.
    """
    rng = rng if rng is not None else np.random.default_rng()
    x = np.zeros(N ** 3, dtype=np.int8)
    for r in range(N):
        for c in range(N):
            k = _cell_value(board[r][c], r + 1, c + 1)
            if k:
                x[var_index(r + 1, c + 1, k) - 1] = 1
    if noise > 0:
        x ^= (rng.random(x.shape) < noise).astype(np.int8)
    return x


def _repeticoes(board, r, c, k):
    """Quantas outras células da mesma linha, coluna ou bloco já valem k."""
    b = block_of(r + 1, c + 1)
    return sum(1 for r2 in range(N) for c2 in range(N)
               if (r2, c2) != (r, c) and board[r2][c2] == k
               and (r2 == r or c2 == c or block_of(r2 + 1, c2 + 1) == b))


def state_to_board(x, original):
    """x (64,) -> tabuleiro 4x4 preservando fixas.

    - Célula com pista em `original`: fica a pista, mesmo que x discorde.
    - Célula livre com exatamente um bit ligado: esse é o valor.
    - Célula livre com zero ou vários bits ligados (x não decidiu): entre os
      candidatos (os bits ligados, ou 1..4 se não há nenhum) vale o que menos
      se repete na linha, coluna e bloco já decididos; empate, o menor valor.
    O tabuleiro sai sempre completo, e os conflitos que sobram são conflitos
    reais entre células.
    """
    on = np.asarray(x).ravel() > 0.5
    board = [[_cell_value(original[r][c], r + 1, c + 1) for c in range(N)]
             for r in range(N)]
    pendentes = []
    for r in range(N):
        for c in range(N):
            if board[r][c] == 0:
                cand = [k for k in range(1, N + 1)
                        if on[var_index(r + 1, c + 1, k) - 1]]
                if len(cand) == 1:
                    board[r][c] = cand[0]
                else:
                    pendentes.append((r, c, cand or list(range(1, N + 1))))
    for r, c, cand in pendentes:
        board[r][c] = min(cand, key=lambda k: (_repeticoes(board, r, c, k), k))
    return board

if __name__ == "__main__":
    from .kb import build_kb

    board = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
    print("Tabuleiro de entrada:")
    for row in board:
        print(row)

    clauses = build_kb(board)
    lbm = LogicalBoltzmannMachine(clauses, lam=10.0)
    result = lbm.solve(board, n_restarts=3, n_steps=20_000, seed=0)

    print("\n=== Resultado ===")
    print(f"Energia: {result['energy']}")
    print(f"Violações: {result['n_viol']}")
    print(f"Convergiu: {result['converged']}")
    print(f"Iterações: {result['iters']}")
    print("\nSolução:")
    for row in result['board']:
        print(row) 
 