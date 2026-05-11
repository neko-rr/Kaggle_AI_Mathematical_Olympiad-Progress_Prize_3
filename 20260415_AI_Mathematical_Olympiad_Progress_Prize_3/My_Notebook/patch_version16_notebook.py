# -*- coding: utf-8 -*-
"""version14B 提出ノートを version16 に変換（ワンショット用スクリプト）。final_auditor 文言は v15 より強化版。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB = next(ROOT.rglob("44-50-let-me-over-cook-8de041-version16.ipynb"))


def main() -> None:
    nb = json.loads(NB.read_text(encoding="utf-8"))
    cell = nb["cells"][16]
    src = "".join(cell["source"])

    src = src.replace("_version14b_", "_version16_")

    cfg_insert = r'''CFG.candidate_verifier_preference_prompt = (
    'You must choose between the baseline top answer and the heavy candidate. If the comparison is inconclusive, keep the baseline.'
)

CFG.final_auditor_system_prompt = (
    'You are a final answer auditor for a competition submission. You receive one proposed integer answer.\n'
    'Your job is not to re-solve the whole problem, but to check the proposed answer with at most one short exact test '
    '(modular arithmetic, parity, bounds, inclusive/exclusive endpoints, double counting, necessary conditions, or a tiny brute force).\n'
    'First restate in one line what quantity the problem asks for, then verify the proposed integer matches that target exactly.\n'
    'If two nearby integers look equally plausible, focus on off-by-one: compare remainder/modulus wording and counting constraints before changing the answer.\n\n'
    'Return exactly one verdict token on its own line: ACCEPT, REJECT, or UNCERTAIN.\n'
    'ACCEPT: the proposed answer is consistent with the problem; keep it.\n'
    'REJECT: the proposed answer is decisively wrong; put exactly one corrected integer in \\boxed{}.\n'
    'UNCERTAIN: you cannot justify changing the answer; keep the proposed answer.'
)

CFG.final_auditor_tool_prompt = (
    'Use Python only for a single targeted check that compares the proposed answer against a necessary condition '
    '(e.g. a modulus check, parity, a small finite case split, or a bound). Do not search the entire answer space.'
)

CFG.final_auditor_preference_prompt = (
    'Be brief. If the issue is not decisive with one short check, output UNCERTAIN and keep the proposed answer.'
)

CFG.final_auditor_seed_offset = 700
CFG.final_auditor_turns = 14
CFG.final_auditor_min_safe_left = 1800.0
CFG.final_auditor_budget_ratio = 0.08

'''

    old_cfg_anchor = """CFG.candidate_verifier_preference_prompt = (
    'You must choose between the baseline top answer and the heavy candidate. If the comparison is inconclusive, keep the baseline.'
)

"""
    if old_cfg_anchor not in src:
        raise SystemExit("anchor cfg not found")
    src = src.replace(old_cfg_anchor, cfg_insert, 1)

    role_anchor = """    if role == 'rescue_reviewer':
        return {
            'system_prompt': self.cfg.rescue_reviewer_system_prompt,
"""
    role_insert = """    if role == 'final_auditor':
        return {
            'system_prompt': self.cfg.final_auditor_system_prompt,
            'tool_prompt': self.cfg.final_auditor_tool_prompt,
            'preference_prompt': self.cfg.final_auditor_preference_prompt,
            'turns': int(getattr(self.cfg, 'final_auditor_turns', 14)),
            'allow_python': True,
            'seed_offset': self.cfg.final_auditor_seed_offset,
        }

"""
    if role_anchor not in src:
        raise SystemExit("role anchor not found")
    src = src.replace(role_anchor, role_insert + role_anchor, 1)

    sum_end = """        return scored, top_answer, top_votes, vote_margin, score_gap_ratio

    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)
"""
    helpers = """        return scored, top_answer, top_votes, vote_margin, score_gap_ratio

    def v16_need_final_audit(
        scored_answers,
        safe_time_left,
        forced_light_mode,
        top_votes,
        vote_margin,
        candidate_count,
        score_gap_ratio,
        python_error_flag,
        screening_attempts,
    ):
        min_safe = float(getattr(self.cfg, 'final_auditor_min_safe_left', 1800.0))
        if forced_light_mode or safe_time_left < min_safe:
            return False, 'blocked_late_or_light'
        if not scored_answers:
            return False, 'no_scored'
        if candidate_count >= 2:
            top_a = int(scored_answers[0]['answer'])
            second_a = int(scored_answers[1]['answer'])
            if abs(top_a - second_a) == 1 and vote_margin <= 2:
                return True, 'off_by_one_race'
        if candidate_count >= 2 and vote_margin <= 1 and score_gap_ratio < 0.20:
            return True, 'tight_race'
        if python_error_flag and top_votes >= max(2, screening_attempts - 2) and candidate_count >= 2:
            return True, 'python_error_high_vote'
        return False, 'no_signal'

    def v16_apply_final_audit(proposed, reason_label):
        if proposed is None:
            return proposed, 'skipped_none'
        audit_budget = min(
            float(getattr(self.cfg, 'verifier_timeout', 16.0)),
            max(6.0, budget * float(getattr(self.cfg, 'final_auditor_budget_ratio', 0.08))),
        )
        if audit_budget <= 0:
            return proposed, 'skipped_budget'
        audit_prompt = (
            f'Problem:\\n{problem}\\n\\n'
            f'Proposed final integer answer: \\\\boxed{{{proposed}}}\\n\\n'
            f'Audit context (internal): {reason_label}\\n\\n'
            'Decide if this integer should be submitted. Use at most one short exact check; if still unsure, keep it.\\n\\n'
            'Return exactly one verdict line: ACCEPT, REJECT, or UNCERTAIN.\\n'
            'If REJECT, put exactly one corrected integer in \\\\boxed{}.'
        )
        aud_results, _ = run_solver_stage(
            [950],
            audit_budget,
            1,
            role='final_auditor',
            custom_problem=audit_prompt,
        )
        if not aud_results:
            return proposed, 'no_auditor_output'
        rv = str(aud_results[0].get('ReviewVerdict') or 'uncertain').lower()
        alt = aud_results[0].get('Answer')
        if rv == 'reject' and alt is not None:
            try:
                ai = int(alt)
            except (TypeError, ValueError):
                return proposed, 'reject_bad_int'
            if ai != int(proposed) and 0 <= ai <= 99999:
                return ai, 'reject_adopted'
        return proposed, f'kept_{rv}'

    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)
"""
    if sum_end not in src:
        raise SystemExit("summarize end anchor not found")
    src = src.replace(sum_end, helpers, 1)

    anchor_audit = """    if top_answer is None:
        print('\\nResult: 0\\n')
        return finalize_answer(0)

    high_confidence = (
"""
    audit_block = """    need_audit_baseline, audit_reason_baseline = v16_need_final_audit(
        scored_answers,
        safe_time_left,
        forced_light_mode,
        top_votes,
        vote_margin,
        candidate_count,
        score_gap_ratio,
        python_error_flag,
        screening_attempts,
    )
    print(
        'V16 StageB: '
        f'need_final_audit={need_audit_baseline} | reason={audit_reason_baseline}'
    )

    if top_answer is None:
        print('\\nResult: 0\\n')
        return finalize_answer(0)

    high_confidence = (
"""
    if anchor_audit not in src:
        raise SystemExit("anchor_audit not found")
    src = src.replace(anchor_audit, audit_block, 1)

    old_hi = """    if high_confidence:
        print(f'\\nHigh-confidence answer kept: {top_answer}\\n')
        return finalize_answer(top_answer)
"""
    new_hi = """    if high_confidence:
        if need_audit_baseline:
            audited, audit_meta = v16_apply_final_audit(top_answer, audit_reason_baseline)
            print(
                f'\\nV16 final audit (high_confidence): meta={audit_meta} answer={audited}\\n'
            )
            return finalize_answer(audited)
        print(f'\\nHigh-confidence answer kept: {top_answer}\\n')
        return finalize_answer(top_answer)
"""
    if old_hi not in src:
        raise SystemExit("high_confidence block not found")
    src = src.replace(old_hi, new_hi, 1)

    old_fc = """    final_candidate = top_answer
    if heavy_candidate is not None and heavy_candidate != top_answer:
"""
    new_fc = """    final_candidate = top_answer
    verifier_switched = False
    if heavy_candidate is not None and heavy_candidate != top_answer:
"""
    if old_fc not in src:
        raise SystemExit("final_candidate anchor not found")
    src = src.replace(old_fc, new_fc, 1)

    old_rej = """            if review_verdict == 'reject':
                final_candidate = heavy_candidate
                print(f'Candidate verifier switched to: {final_candidate}')
"""
    new_rej = """            if review_verdict == 'reject':
                final_candidate = heavy_candidate
                verifier_switched = True
                print(f'Candidate verifier switched to: {final_candidate}')
"""
    if old_rej not in src:
        raise SystemExit("reject block not found")
    src = src.replace(old_rej, new_rej, 1)

    old_z = """    if final_candidate == 0 and top_answer is not None:
        print(f'\\nSelect-answer fallback after zero: {top_answer}\\n')
        final_candidate = top_answer
"""
    new_z = """    if need_audit_baseline and not verifier_switched:
        audited, audit_meta = v16_apply_final_audit(final_candidate, audit_reason_baseline)
        print(
            f'\\nV16 final audit (pre_submit): meta={audit_meta} answer={audited}\\n'
        )
        final_candidate = audited

    if final_candidate == 0 and top_answer is not None:
        print(f'\\nSelect-answer fallback after zero: {top_answer}\\n')
        final_candidate = top_answer
"""
    if old_z not in src:
        raise SystemExit("zero fallback block not found")
    src = src.replace(old_z, new_z, 1)

    # ノートブック JSON 上は \\boxed が二重エスケープされるため実体は \\\\boxed
    old_pref = """CFG.solver_preference_prompt = (
    'You have access to `math`, `numpy`, and `sympy`. Be concise. Before giving the final \\\\boxed{} answer, '
    'do one short self-check.'
)
"""
    new_pref = """CFG.solver_preference_prompt = (
    'You have access to `math`, `numpy`, and `sympy`. Be concise. Before giving the final \\\\boxed{} answer, '
    'do a short self-check: restate the target quantity, verify modulus or remainder wording, check parity and bounds, '
    'and scan for off-by-one or missed cases.'
)
"""
    if old_pref not in src:
        raise SystemExit("solver_preference not found")
    src = src.replace(old_pref, new_pref, 1)

    # 結合後は \\n がリテラル（バックスラッシュ+n）として入っている
    old_sys = (
        "    '4. Before the final answer, do one short sanity check for off-by-one, modulus, parity, bounds, "
        "or missed cases.\\n\\n'\n"
    )
    new_sys = (
        "    '4. Before the final answer, redo a focused sanity pass: off-by-one, modulus or remainder, parity, "
        "bounds, double counting, and whether the final integer matches the problem\\'s exact target quantity.\\n\\n'\n"
    )
    if old_sys not in src:
        raise SystemExit("solver_system step4 not found")
    src = src.replace(old_sys, new_sys, 1)

    compile(src, "<cell>", "exec")

    lines = src.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    cell["source"] = lines
    nb["cells"][16] = cell
    NB.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("OK", NB)


if __name__ == "__main__":
    main()
