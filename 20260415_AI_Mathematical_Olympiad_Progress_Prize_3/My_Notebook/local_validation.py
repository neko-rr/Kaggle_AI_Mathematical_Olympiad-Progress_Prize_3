# -*- coding: utf-8 -*-
"""
ローカル検証用: 同一問題に対する複数回推論の一致率・実行時間の集計。
reference 10 問だけに依存せず、自前 JSONL で評価する。

JSONL 各行の例:
  {"id": "x", "problem": "LaTeX...", "answer": 12345}

使い方:
  python local_validation.py --data path/to/val.jsonl --runs 5 --command "python -c \"print(0)\""
  実際には --command の代わりに、このファイルを import して solve_fn を差し込む。
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple


@dataclass
class RowResult:
    problem_id: str
    runs: int
    is_fully_consistent: bool
    majority_correct: Optional[bool]
    wall_times_sec: List[float]
    predictions: List[int]


def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if path is None or not path.is_file():
        raise ValueError("data は既存の JSONL ファイルパスである必要があります")
    rows: List[Dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"行 {line_no}: JSON 解析エラー: {e}") from e
    return rows


def default_stub_solve(problem: str, run_index: int) -> int:
    """
    プレースホルダ: 常に 0 を返す。実検証では独自の solve を渡す。
    """
    if problem is None or not isinstance(problem, str):
        return 0
    _ = run_index
    return 0


def run_validation(
    data_path: Path,
    runs: int,
    solve_fn: Callable[[str, int], int],
    shuffle_order: bool = True,
    seed: int = 42,
) -> Tuple[List[RowResult], Dict[str, float]]:
    """
    各問題について runs 回 solve_fn を呼び、
    - 全 run で同一予測か（match_count == runs）
    - 多数決が正解と一致するか
    を集計する。
    """
    if runs < 1:
        raise ValueError("runs は 1 以上である必要があります")

    rows = _load_jsonl(data_path)
    if not rows:
        raise ValueError("データが空です")

    rng = random.Random(seed)
    order = list(range(len(rows)))
    if shuffle_order:
        rng.shuffle(order)

    results: List[RowResult] = []
    total_majority_correct = 0
    total_fully_consistent = 0
    n_with_gold = 0

    for idx in order:
        row = rows[idx]
        pid = str(row.get("id", idx))
        problem = row.get("problem", "")
        gold = row.get("answer")
        if not isinstance(problem, str):
            problem = str(problem)

        preds: List[int] = []
        times: List[float] = []
        for r in range(runs):
            t0 = time.perf_counter()
            try:
                p = int(solve_fn(problem, r))
            except Exception:
                p = 0
            times.append(time.perf_counter() - t0)
            if p < 0 or p > 99999:
                p = max(0, min(99999, p))
            preds.append(p)

        from answer_utils import majority_vote_int

        majority = majority_vote_int(preds)
        is_fully_consistent = len(set(preds)) == 1
        if is_fully_consistent:
            total_fully_consistent += 1

        maj_ok: Optional[bool] = None
        if gold is not None:
            try:
                g = int(gold)
                n_with_gold += 1
                maj_ok = majority == g
                if maj_ok:
                    total_majority_correct += 1
            except (TypeError, ValueError):
                maj_ok = None

        results.append(
            RowResult(
                problem_id=pid,
                runs=runs,
                is_fully_consistent=is_fully_consistent,
                majority_correct=maj_ok,
                wall_times_sec=times,
                predictions=preds,
            )
        )

    summary = {
        "num_problems": len(results),
        "runs": runs,
        "fully_consistent_rate": total_fully_consistent / len(results) if results else 0.0,
        "majority_accuracy": (
            total_majority_correct / n_with_gold if n_with_gold else float("nan")
        ),
    }
    return results, summary


def _print_report(results: List[RowResult], summary: Dict[str, float]) -> None:
    print("=== summary ===")
    for k, v in summary.items():
        print(f"{k}: {v}")
    print("=== per problem (first 20) ===")
    for r in results[:20]:
        print(
            f"id={r.problem_id} consistent={r.is_fully_consistent} "
            f"majority_ok={r.majority_correct} preds={r.predictions}"
        )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AIMO3 ローカル検証（分散・時間）")
    parser.add_argument("--data", type=Path, required=True, help="JSONL パス")
    parser.add_argument("--runs", type=int, default=5, help="各問題あたりの繰り返し回数")
    parser.add_argument("--no-shuffle", action="store_true", help="問題順を固定")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    try:
        results, summary = run_validation(
            args.data,
            runs=args.runs,
            solve_fn=default_stub_solve,
            shuffle_order=not args.no_shuffle,
            seed=args.seed,
        )
    except ValueError as e:
        print(f"業務エラー: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"システムエラー: {e}", file=sys.stderr)
        raise

    _print_report(results, summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
