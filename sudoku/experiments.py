"""Experimentos do Trabalho 3.

Uso:
    python -m sudoku.experiments --benchmark data/sample_boards.csv --out out.csv
"""
from __future__ import annotations
import argparse, time
from pathlib import Path
import pandas as pd
from .kb import build_kb
from .ltn_solver import solve as solve_ltn
from .lbm_solver import LogicalBoltzmannMachine
from .maxsat_repair import repair


def load_benchmark(path: Path) -> pd.DataFrame:
    """CSV com 16 inteiros + rótulo de dificuldade. Retorna DataFrame (TODO)."""
    # TODO
    raise NotImplementedError


def run_one(board, method, timeout=120.0, seed=0) -> dict:
    """Roda um método ('ltn'|'lbm'|'ltn+maxsat'|'lbm+maxsat').
    Retorna dict: method, solved, time, n_viol (TODO)."""
    # TODO
    raise NotImplementedError


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por (method, difficulty) e calcula médias (TODO)."""
    # TODO
    raise NotImplementedError


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--methods", nargs="+",
                    default=["ltn", "lbm", "ltn+maxsat", "lbm+maxsat"])
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    bench = load_benchmark(args.benchmark)
    rows = []
    for i, row in bench.iterrows():
        for m in args.methods:
            r = run_one(row["board"], m, timeout=args.timeout, seed=args.seed)
            r["difficulty"] = row["difficulty"]
            r["board_idx"] = i
            rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(args.out, index=False)
    print("\n=== Resumo ===")
    print(summarize(df).to_string())


if __name__ == "__main__":
    main()
