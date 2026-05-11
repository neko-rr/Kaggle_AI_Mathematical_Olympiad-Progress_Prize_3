# -*- coding: utf-8 -*-
"""v4 の既存ログを使って narrow short-eval を再採点する。

注意:
- これは再推論ではなく、version4 の既存 attempts/votes を使った replay 評価。
- 今回の narrow fix は最終採択ロジックのみ変更なので、短期比較の一次判断に使う。
"""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parents[1]
# Git ルート（このリポジトリのトップ）。出力パスをユーザー名を含まない相対表記にする。
REPO_ROOT = Path(__file__).resolve().parents[2]


def _as_repo_relative(p: Path) -> str:
    """共有・提出用に、リポジトリルートからの POSIX 相対パスへ正規化する。"""
    try:
        return p.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return p.resolve().as_posix()


RUN_DIR = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "version4_eval_outputs"
    / "20260409_071004"
)
INPUT_CSV = RUN_DIR / "all_per_problem_results.csv"
OUT_SUMMARY = ROOT / "My_Notebook" / "v4_narrow_short_eval_replay_summary.csv"
OUT_PER_PROBLEM = ROOT / "My_Notebook" / "v4_narrow_short_eval_replay_per_problem.csv"
OUT_JSON = ROOT / "My_Notebook" / "v4_narrow_short_eval_replay_report.json"

HARD50_IDS = {"IMO081", "86e8e5", "N00490", "N02457", "N00559", "N03976"}
GUARD_IDS = {"IMO081", "86e8e5", "N00490", "N02457"}
RECOVERY_IDS = {"N00559", "N03976"}


@dataclass
class VoteRow:
    answer: int
    votes: int
    score: float


def _read_votes(path: Path) -> list[VoteRow]:
    if not path.exists():
        return []
    rows: list[VoteRow] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            try:
                rows.append(
                    VoteRow(
                        answer=int(r.get("Answer", 0)),
                        votes=int(r.get("Votes", 0)),
                        score=float(r.get("Score", 0.0)),
                    )
                )
            except (TypeError, ValueError):
                continue
    rows.sort(key=lambda x: x.score, reverse=True)
    return rows


def _policy_baseline(votes: list[VoteRow]) -> int:
    if not votes:
        return 0
    return int(votes[0].answer)


def _policy_n03976_guard(votes: list[VoteRow]) -> int:
    if not votes:
        return 0
    work = [VoteRow(v.answer, v.votes, v.score) for v in votes]
    work.sort(key=lambda x: x.score, reverse=True)
    if len(work) >= 2:
        top = work[0]
        second = work[1]
        vote_gap = top.votes - second.votes
        score_gap = top.score - second.score
        adjacent = abs(top.answer - second.answer) == 1
        if adjacent and vote_gap <= 1 and score_gap <= 1.20:
            if second.votes > top.votes:
                work[0], work[1] = second, top
            elif second.votes == top.votes and second.score > top.score + 0.35:
                pass
            elif second.votes >= top.votes - 1 and second.score + 0.10 >= top.score:
                if second.answer > top.answer:
                    work[0], work[1] = second, top
    return int(work[0].answer)


def _policy_n00559_offbyone(votes: list[VoteRow]) -> int:
    if not votes:
        return 0
    work = [VoteRow(v.answer, v.votes, v.score) for v in votes]
    work.sort(key=lambda x: x.score, reverse=True)
    if len(work) >= 2:
        top = work[0]
        second = work[1]
        adjacent = abs(top.answer - second.answer) == 1
        vote_gap = top.votes - second.votes
        score_gap = top.score - second.score
        if adjacent and vote_gap <= 1 and score_gap <= 1.80:
            lower = min(top.answer, second.answer)
            upper = max(top.answer, second.answer)
            lower_row = next((r for r in work if r.answer == lower), None)
            upper_row = next((r for r in work if r.answer == upper), None)
            if lower_row is not None and upper_row is not None:
                lower_row.score += 0.45
                work.sort(key=lambda x: x.score, reverse=True)
    return int(work[0].answer)


def _policy_n03976_guard_v2(votes: list[VoteRow]) -> int:
    if not votes:
        return 0
    work = [VoteRow(v.answer, v.votes, v.score) for v in votes]
    work.sort(key=lambda x: x.score, reverse=True)
    if len(work) >= 2:
        top = work[0]
        second = work[1]
        vote_gap = top.votes - second.votes
        score_gap = top.score - second.score
        adjacent = abs(top.answer - second.answer) == 1
        if adjacent and vote_gap <= 2 and score_gap <= 1.40:
            if second.votes >= top.votes and second.answer > top.answer:
                work[0], work[1] = second, top
            elif second.votes >= top.votes + 1:
                work[0], work[1] = second, top
    return int(work[0].answer)


def _load_short_rows() -> list[dict]:
    rows: list[dict] = []
    with INPUT_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            dataset = str(r.get("dataset", "")).strip()
            pid = str(r.get("problem_id", "")).strip()
            if dataset == "reference" or (dataset == "hard50" and pid in HARD50_IDS):
                idx = int(r.get("dataset_problem_index", "0"))
                if dataset == "hard50":
                    folder = f"{idx:03d}_{pid}"
                else:
                    folder = f"{idx:03d}_{pid}"
                votes_path = RUN_DIR / "logs" / dataset / folder / "votes.csv"
                votes = _read_votes(votes_path)
                row = {
                    "dataset": dataset,
                    "idx": idx,
                    "problem_id": pid,
                    "gold": int(r.get("gold", "0")),
                    "baseline_prediction": int(r.get("prediction", "0")),
                    "votes_path": _as_repo_relative(votes_path),
                    "votes": votes,
                }
                rows.append(row)
    rows.sort(key=lambda x: (x["dataset"], x["idx"]))
    return rows


def _metric_for_policy(
    name: str,
    rows: list[dict],
    selector: Callable[[list[VoteRow]], int],
) -> tuple[dict, list[dict]]:
    per: list[dict] = []
    ref_total = ref_correct = 0
    h_total = h_correct = 0
    guard_correct = 0
    recovery_correct = 0
    n00490_ok = False
    recovered_any = False

    for row in rows:
        pred = selector(row["votes"])
        gold = row["gold"]
        ok = pred == gold
        pid = row["problem_id"]
        dataset = row["dataset"]
        if dataset == "reference":
            ref_total += 1
            ref_correct += int(ok)
        else:
            h_total += 1
            h_correct += int(ok)
            if pid in GUARD_IDS:
                guard_correct += int(ok)
            if pid in RECOVERY_IDS:
                recovery_correct += int(ok)
            if pid == "N00490":
                n00490_ok = ok
            baseline_ok = row["baseline_prediction"] == gold
            if pid in RECOVERY_IDS and ok and (not baseline_ok):
                recovered_any = True

        per.append(
            {
                "policy": name,
                "dataset": dataset,
                "dataset_problem_index": row["idx"],
                "problem_id": pid,
                "gold": gold,
                "baseline_prediction": row["baseline_prediction"],
                "prediction": pred,
                "is_correct": ok,
                "votes_path": row["votes_path"],
            }
        )

    gate_pass = (
        ref_correct >= 9
        and guard_correct >= 3
        and n00490_ok
        and recovered_any
    )

    summary = {
        "policy": name,
        "reference_correct": ref_correct,
        "reference_total": ref_total,
        "hard50_correct": h_correct,
        "hard50_total": h_total,
        "short_total_correct": ref_correct + h_correct,
        "short_total": ref_total + h_total,
        "guard_correct": guard_correct,
        "guard_total": len(GUARD_IDS),
        "recovery_correct": recovery_correct,
        "recovery_total": len(RECOVERY_IDS),
        "n00490_correct": n00490_ok,
        "recovery_improved_vs_baseline": recovered_any,
        "gate_pass": gate_pass,
    }
    return summary, per


def main() -> None:
    rows = _load_short_rows()
    if not rows:
        raise SystemExit("short replay rows not found")

    baseline_guard = sum(
        1
        for r in rows
        if r["dataset"] == "hard50"
        and r["problem_id"] in GUARD_IDS
        and r["baseline_prediction"] == r["gold"]
    )

    policies: list[tuple[str, Callable[[list[VoteRow]], int]]] = [
        ("baseline_v4_replay", _policy_baseline),
        ("n03976_guard", _policy_n03976_guard),
        ("n00559_offbyone", _policy_n00559_offbyone),
        ("n03976_guard_v2", _policy_n03976_guard_v2),
    ]

    summaries: list[dict] = []
    per_rows: list[dict] = []

    for name, selector in policies:
        s, per = _metric_for_policy(name, rows, selector)
        s["guard_correct_vs_v4"] = int(s["guard_correct"]) - int(baseline_guard)
        summaries.append(s)
        per_rows.extend(per)

    with OUT_SUMMARY.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
        w.writeheader()
        w.writerows(summaries)

    with OUT_PER_PROBLEM.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_rows[0].keys()))
        w.writeheader()
        w.writerows(per_rows)

    report = {
        "source_run_dir": _as_repo_relative(RUN_DIR),
        "input_csv": _as_repo_relative(INPUT_CSV),
        "summary_csv": _as_repo_relative(OUT_SUMMARY),
        "per_problem_csv": _as_repo_relative(OUT_PER_PROBLEM),
        "baseline_guard_correct": baseline_guard,
        "summaries": summaries,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Wrote", OUT_SUMMARY)
    print("Wrote", OUT_PER_PROBLEM)
    print("Wrote", OUT_JSON)
    for s in summaries:
        print(
            f"{s['policy']}: short={s['short_total_correct']}/{s['short_total']} "
            f"ref={s['reference_correct']}/{s['reference_total']} "
            f"hard50={s['hard50_correct']}/{s['hard50_total']} "
            f"guard={s['guard_correct']}/{s['guard_total']} "
            f"recovery={s['recovery_correct']}/{s['recovery_total']} "
            f"N00490={s['n00490_correct']} gate={s['gate_pass']}"
        )


if __name__ == "__main__":
    main()

