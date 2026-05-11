# -*- coding: utf-8 -*-
"""Version16 を基に Version16B / Version16C の提出ノートと eval ノートを生成する。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB_V16 = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version16.ipynb"
EVL_V16 = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version16-eval.ipynb"
)

OUT_SUB_B = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version16B.ipynb"
OUT_EVL_B = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version16b-eval.ipynb"
)
OUT_SUB_C = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version16C.ipynb"
OUT_EVL_C = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version16c-eval.ipynb"
)

CELL_IDX_SUB = 16
CELL_IDX_EVL_SOLVE = 15
CELL_IDX_EVL_GUARD = 16

# v16_apply_final_audit の直後〜 screening_attempts の直前に挿入
ANCHOR_AFTER_AUDIT = (
    "        return proposed, f'kept_{rv}'\n\n"
    "    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)\n"
)

ANCHOR_BEFORE_AUDIT = """    if need_audit_baseline and not verifier_switched:
        audited, audit_meta = v16_apply_final_audit(final_candidate, audit_reason_baseline)
"""

ANCHOR_NEED_AUDIT = (
    "    need_audit_baseline, audit_reason_baseline = v16_need_final_audit(\n"
)

V16C_RERANK_BLOCK = r'''    constraint_audit_skip = False
    constraint_rerank_meta = ''
    cons_snap = v16c_extract_constraints(problem)
    orig_top_before_rerank = scored_answers[0]['answer'] if scored_answers else None
    orig_pen = (
        v16c_constraint_penalty(int(orig_top_before_rerank), cons_snap)
        if orig_top_before_rerank is not None
        else 0
    )
    scored_answers, constraint_rerank_meta = v16c_rerank_scored_answers(scored_answers, problem)
    top_answer, top_votes, vote_margin, score_gap_ratio = v16c_recompute_top_stats(scored_answers)
    candidate_count = len(scored_answers)
    new_top = scored_answers[0]['answer'] if scored_answers else None
    new_pen = (
        v16c_constraint_penalty(int(new_top), cons_snap)
        if new_top is not None
        else 0
    )
    if constraint_rerank_meta:
        print(f'V16C constraint_rerank: {constraint_rerank_meta}')
    if (
        orig_top_before_rerank is not None
        and new_top is not None
        and int(orig_top_before_rerank) != int(new_top)
        and orig_pen > 0
        and new_pen == 0
    ):
        constraint_audit_skip = True
        print('V16C constraint_audit_skip: replaced violating top with clean candidate')

'''

V16B_HELPERS = r'''    def v16b_neighbor_tiebreak(
        scored_answers,
        final_candidate,
        top_answer,
        top_votes,
        vote_margin,
        score_gap_ratio,
        candidate_count,
        python_error_flag,
    ):
        """近傍 {top, second, top±1} に票のある候補だけで (score,votes) を再比較する。"""
        if final_candidate != top_answer:
            return None, 'skipped_not_baseline_top'
        if not scored_answers or candidate_count < 2:
            return None, 'skipped_few_candidates'
        if python_error_flag:
            return None, 'skipped_python_errors'
        try:
            ta = int(top_answer)
            sa = int(scored_answers[1]['answer'])
        except (TypeError, ValueError):
            return None, 'skipped_non_int'
        one_apart = abs(ta - sa) == 1
        cond_tight = one_apart and vote_margin <= 2 and score_gap_ratio < 0.30
        cond_sparse = one_apart and top_votes <= 2 and candidate_count >= 3
        if not (cond_tight or cond_sparse):
            return None, 'skipped_gate'
        neighbors = {ta, sa}
        if one_apart:
            neighbors.add(ta - 1)
            neighbors.add(ta + 1)
        filtered = []
        for item in scored_answers:
            try:
                a = int(item['answer'])
            except (TypeError, ValueError):
                continue
            if a in neighbors and 0 <= a <= 99999:
                filtered.append(item)
        if not filtered:
            return None, 'skipped_empty_filter'
        filtered.sort(key=lambda it: (it['score'], it['votes']), reverse=True)
        best = int(filtered[0]['answer'])
        if best == ta:
            return None, 'kept_top'
        return best, (
            f'rerank_neighbor best_votes={filtered[0]["votes"]} '
            f'best_score={filtered[0]["score"]:.4f}'
        )

'''

V16C_HELPERS_AFTER_SUMMARIZE = r'''    def v16c_extract_constraints(problem_text: str):
        """問題文から決定論的に使える制約だけを拾う（誤検出を避けて最小限）。"""
        cons = {'mod_pairs': [], 'parity': None}
        for mo in re.finditer(
            r'(?i)remainder\s+(?:when\s+(?:it\s+is\s+)?)?'
            r'(?:divided\s+by|upon\s+division\s+by)\s+(\d+)\s+is\s+(\d+)',
            problem_text,
        ):
            cons['mod_pairs'].append((int(mo.group(1)), int(mo.group(2))))
        if re.search(r'(?i)\bodd\s+integer', problem_text):
            cons['parity'] = 1
        elif re.search(r'(?i)\beven\s+integer', problem_text):
            cons['parity'] = 0
        return cons

    def v16c_constraint_penalty(answer: int, cons: dict) -> int:
        p = 0
        for mod, rem in cons.get('mod_pairs', []):
            if mod <= 0:
                continue
            if answer % mod != rem % mod:
                p += 1
        par = cons.get('parity')
        if par is not None and (answer % 2) != par:
            p += 1
        return p

    def v16c_rerank_scored_answers(scored_answers, problem_text: str):
        """制約違反が少ない候補を優先して並べ替え（同率は元の score,votes 順を維持）。"""
        cons = v16c_extract_constraints(problem_text)
        if not cons['mod_pairs'] and cons.get('parity') is None:
            return scored_answers, ''
        decorated = []
        for idx, item in enumerate(scored_answers):
            try:
                a = int(item['answer'])
            except (TypeError, ValueError):
                continue
            pen = v16c_constraint_penalty(a, cons)
            decorated.append(
                (pen, -item['score'], -item['votes'], idx, item),
            )
        if not decorated:
            return scored_answers, ''
        decorated.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
        new_list = [t[4] for t in decorated]
        meta = f'v16c_rerank mod_pairs={cons["mod_pairs"]!r} parity={cons["parity"]!r}'
        return new_list, meta

    def v16c_recompute_top_stats(scored_answers):
        if not scored_answers:
            return None, 0, 0, 0.0
        top_answer = scored_answers[0]['answer']
        top_votes = scored_answers[0]['votes']
        second_votes = scored_answers[1]['votes'] if len(scored_answers) > 1 else 0
        vote_margin = top_votes - second_votes
        top_score = scored_answers[0]['score']
        second_score = scored_answers[1]['score'] if len(scored_answers) > 1 else 0.0
        score_gap_ratio = (top_score - second_score) / max(top_score, 1e-9)
        return top_answer, top_votes, vote_margin, score_gap_ratio

'''

# summarize_candidates の return の直後（v16_need_final_audit の前）に v16c ヘルパを入れる
ANCHOR_AFTER_SUMMARIZE = (
    "        return scored, top_answer, top_votes, vote_margin, score_gap_ratio\n\n"
    "    def v16_need_final_audit(\n"
)

V16C_NEIGHBOR_FN = r'''    def v16c_neighbor_tiebreak(
        scored_answers,
        final_candidate,
        top_answer,
        top_votes,
        vote_margin,
        score_gap_ratio,
        candidate_count,
        python_error_flag,
    ):
        """16B 近傍再比較 + 2 候補隣接ならゲート緩和。"""
        if final_candidate != top_answer:
            return None, 'skipped_not_baseline_top'
        if not scored_answers or candidate_count < 2:
            return None, 'skipped_few_candidates'
        if python_error_flag:
            return None, 'skipped_python_errors'
        try:
            ta = int(top_answer)
            sa = int(scored_answers[1]['answer'])
        except (TypeError, ValueError):
            return None, 'skipped_non_int'
        one_apart = abs(ta - sa) == 1
        cond_tight = one_apart and vote_margin <= 2 and score_gap_ratio < 0.30
        cond_sparse = one_apart and top_votes <= 2 and candidate_count >= 3
        cond_pair = candidate_count == 2 and one_apart and vote_margin <= 2
        if not (cond_tight or cond_sparse or cond_pair):
            return None, 'skipped_gate'
        neighbors = {ta, sa}
        if one_apart:
            neighbors.add(ta - 1)
            neighbors.add(ta + 1)
        filtered = []
        for item in scored_answers:
            try:
                a = int(item['answer'])
            except (TypeError, ValueError):
                continue
            if a in neighbors and 0 <= a <= 99999:
                filtered.append(item)
        if not filtered:
            return None, 'skipped_empty_filter'
        filtered.sort(key=lambda it: (it['score'], it['votes']), reverse=True)
        best = int(filtered[0]['answer'])
        if best == ta:
            return None, 'kept_top'
        return best, (
            f'v16c_neighbor best_votes={filtered[0]["votes"]} '
            f'best_score={filtered[0]["score"]:.4f}'
        )

'''

INSERT_NEIGHBOR_BLOCK_B = r'''    neighbor_adjust, neighbor_reason = None, 'skipped'
    if final_candidate == top_answer:
        neighbor_adjust, neighbor_reason = v16b_neighbor_tiebreak(
            scored_answers,
            final_candidate,
            top_answer,
            top_votes,
            vote_margin,
            score_gap_ratio,
            candidate_count,
            python_error_flag,
        )
    if neighbor_adjust is not None:
        final_candidate = neighbor_adjust
        print(f'\nV16B neighbor_tiebreak: {neighbor_reason} -> {final_candidate}\n')
    elif neighbor_reason not in ('skipped', 'skipped_not_baseline_top'):
        print(f'\nV16B neighbor_tiebreak: {neighbor_reason}\n')

    deterministic_supersedes_audit = neighbor_adjust is not None

'''

INSERT_NEIGHBOR_BLOCK_C = r'''    neighbor_adjust, neighbor_reason = None, 'skipped'
    if final_candidate == top_answer:
        neighbor_adjust, neighbor_reason = v16c_neighbor_tiebreak(
            scored_answers,
            final_candidate,
            top_answer,
            top_votes,
            vote_margin,
            score_gap_ratio,
            candidate_count,
            python_error_flag,
        )
    if neighbor_adjust is not None:
        final_candidate = neighbor_adjust
        print(f'\nV16C neighbor_tiebreak: {neighbor_reason} -> {final_candidate}\n')
    elif neighbor_reason not in ('skipped', 'skipped_not_baseline_top'):
        print(f'\nV16C neighbor_tiebreak: {neighbor_reason}\n')

    deterministic_supersedes_audit = (
        neighbor_adjust is not None or constraint_audit_skip
    )

'''

INSERT_AUDIT_GUARD_B = """    if need_audit_baseline and not verifier_switched and not deterministic_supersedes_audit:
        audited, audit_meta = v16_apply_final_audit(final_candidate, audit_reason_baseline)
"""

INSERT_AUDIT_GUARD_C = """    if need_audit_baseline and not verifier_switched and not deterministic_supersedes_audit:
        audited, audit_meta = v16_apply_final_audit(final_candidate, audit_reason_baseline)
"""


def _ensure_rescue_reviewer_seed_offset(out: str) -> str:
    """eval 用 solve セル単体実行時も role_config / run_metadata が参照できるようにする。"""
    if "CFG.rescue_reviewer_seed_offset =" in out:
        return out
    anchor = "CFG.rescue_reviewer_max_total_time = 90.0\n"
    if anchor not in out:
        raise SystemExit("CFG.rescue_reviewer_max_total_time anchor missing (rescue seed)")
    return out.replace(
        anchor,
        anchor + "CFG.rescue_reviewer_seed_offset = 3000\n",
        1,
    )


def _strip_solver_suffix(src: str) -> str:
    suffix = "\n\nsolver = AIMO3Solver(CFG)\n"
    if src.endswith(suffix):
        src = src[: -len(suffix)]
    if src.endswith("\nsolver = AIMO3Solver(CFG)\n"):
        src = src[: -len("\nsolver = AIMO3Solver(CFG)\n")]
    return src


def _patch_solve_cell(src: str, variant: str) -> str:
    if variant == "b":
        out = src.replace("_version16_", "_version16b_")
        if ANCHOR_AFTER_AUDIT not in out:
            raise SystemExit("anchor after audit not found (16B)")
        new_after_audit_b = (
            "        return proposed, f'kept_{rv}'\n\n"
            + V16B_HELPERS
            + "    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)\n"
        )
        out = out.replace(ANCHOR_AFTER_AUDIT, new_after_audit_b, 1)
        if ANCHOR_BEFORE_AUDIT not in out:
            raise SystemExit("anchor before audit not found (16B)")
        out = out.replace(
            ANCHOR_BEFORE_AUDIT,
            INSERT_NEIGHBOR_BLOCK_B + INSERT_AUDIT_GUARD_B,
            1,
        )
        return _ensure_rescue_reviewer_seed_offset(out)
    if variant == "c":
        out = src.replace("_version16_", "_version16c_")
        if ANCHOR_AFTER_SUMMARIZE not in out:
            raise SystemExit("anchor after summarize not found (16C)")
        out = out.replace(
            ANCHOR_AFTER_SUMMARIZE,
            ANCHOR_AFTER_SUMMARIZE.replace(
                "\n\n    def v16_need_final_audit(",
                "\n\n" + V16C_HELPERS_AFTER_SUMMARIZE + "    def v16_need_final_audit(",
                1,
            ),
        )
        if ANCHOR_NEED_AUDIT not in out:
            raise SystemExit("anchor need_audit not found (16C)")
        out = out.replace(ANCHOR_NEED_AUDIT, V16C_RERANK_BLOCK + ANCHOR_NEED_AUDIT, 1)
        if ANCHOR_AFTER_AUDIT not in out:
            raise SystemExit("anchor after audit not found (16C)")
        new_after_audit_c = (
            "        return proposed, f'kept_{rv}'\n\n"
            + V16C_NEIGHBOR_FN
            + "    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)\n"
        )
        out = out.replace(ANCHOR_AFTER_AUDIT, new_after_audit_c, 1)
        if ANCHOR_BEFORE_AUDIT not in out:
            raise SystemExit("anchor before audit not found (16C)")
        out = out.replace(
            ANCHOR_BEFORE_AUDIT,
            INSERT_NEIGHBOR_BLOCK_C + INSERT_AUDIT_GUARD_C,
            1,
        )
        out = out.replace(
            "def _version16c_solve_problem(self, problem: str) -> int:\n"
            "    print(f'\\nProblem: {problem}\\n')\n",
            "def _version16c_solve_problem(self, problem: str) -> int:\n"
            "    import re\n\n"
            "    print(f'\\nProblem: {problem}\\n')\n",
            1,
        )
        return _ensure_rescue_reviewer_seed_offset(out)
    raise ValueError(variant)


def _guard_cell(variant: str) -> str:
    if variant == "b":
        name = "16B"
        snap = "_v16b_runtime_snapshot"
        fn = "_version16b_solve_problem"
        role = "_version16b_get_role_config"
    else:
        name = "16C"
        snap = "_v16c_runtime_snapshot"
        fn = "_version16c_solve_problem"
        role = "_version16c_get_role_config"
    return f"""solver = AIMO3Solver(CFG)

# Version{name} 経路で動いているかを評価前に確認する。
{snap} = {{
    'solve_problem': getattr(AIMO3Solver.solve_problem, '__name__', None),
    'role_config': getattr(AIMO3Solver._get_role_config, '__name__', None),
    'verifier_dual_timeout': CFG.verifier_dual_timeout,
    'enable_parallel_verifier': CFG.enable_parallel_verifier,
    'select_answer_min_votes': CFG.select_answer_min_votes,
    'select_answer_min_answers': CFG.select_answer_min_answers,
    'final_auditor_turns': getattr(CFG, 'final_auditor_turns', None),
    'final_auditor_min_safe_left': getattr(CFG, 'final_auditor_min_safe_left', None),
}}
print('V{name} runtime guard:', {snap})
assert {snap}['solve_problem'] == '{fn}', {snap}
assert {snap}['role_config'] == '{role}', {snap}
assert {snap}['verifier_dual_timeout'] == 0.0, {snap}
assert {snap}['enable_parallel_verifier'] is False, {snap}
assert {snap}['select_answer_min_votes'] == 1, {snap}
assert {snap}['select_answer_min_answers'] == 1, {snap}
assert {snap}['final_auditor_turns'] == 14, {snap}
print('V{name} runtime guard passed.')
"""


def _write_submit(variant: str, out_path: Path) -> None:
    nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    src = "".join(nb["cells"][CELL_IDX_SUB]["source"])
    new_src = _patch_solve_cell(_strip_solver_suffix(src), variant)
    new_src = new_src.rstrip() + "\n\nsolver = AIMO3Solver(CFG)\n"
    nb["cells"][CELL_IDX_SUB]["source"] = [new_src]
    out_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", out_path)


def _write_eval(variant: str, out_path: Path, output_subdir: str, title: str) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _patch_solve_cell(patch, variant)
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_guard_cell(variant)]

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", output_subdir)
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version16 evaluation run", title)
    whole = whole.replace("_v16_runtime_snapshot", f"_v16{variant}_runtime_snapshot")
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_submit("b", OUT_SUB_B)
    _write_submit("c", OUT_SUB_C)
    _write_eval("b", OUT_EVL_B, "version16b_eval_outputs", "Version16B evaluation run")
    _write_eval("c", OUT_EVL_C, "version16c_eval_outputs", "Version16C evaluation run")
    print("OK")


if __name__ == "__main__":
    main()
