# -*- coding: utf-8 -*-
"""Version16 を基に Version16E（16D 対照: baseline は素の problem、heavy/verifier/監査のみ constraint 注入）の提出・eval ノートを生成する。"""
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

OUT_SUB_E = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version16E.ipynb"
OUT_EVL_E = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version16e-eval.ipynb"
)

CELL_IDX_SUB = 16
CELL_IDX_EVL_SOLVE = 15
CELL_IDX_EVL_GUARD = 16

ANCHOR_CFG_FALLBACK = "CFG.budget_fallback_attempts = 1\n\n\n"


def _ensure_rescue_reviewer_seed_offset(out: str) -> str:
    """eval 用 solve セル単体実行時も role_config / run_metadata が参照できるようにする。"""
    if "CFG.rescue_reviewer_seed_offset =" in out:
        return out
    anchor = "CFG.rescue_reviewer_max_total_time = 90.0\n"
    if anchor not in out:
        raise SystemExit("CFG.rescue_reviewer_max_total_time anchor missing (rescue seed, 16E)")
    return out.replace(
        anchor,
        anchor + "CFG.rescue_reviewer_seed_offset = 3000\n",
        1,
    )


V14D_CONSTRAINT_HELPERS = r'''_ANSWER_MIN_GLOBAL = 0
_ANSWER_MAX_GLOBAL = 99999


def _v14d_safe_int_from_match(s: str) -> int | None:
    try:
        v = int(s.replace(",", "").strip())
    except ValueError:
        return None
    if 2 <= v <= 10**9:
        return v
    return None


def extract_explicit_answer_constraints(problem_text: str) -> dict:
    """問題文に明示された制約のみ抽出する（過剰推測はしない）。"""
    if not problem_text or not isinstance(problem_text, str):
        return {
            "answer_min": _ANSWER_MIN_GLOBAL,
            "answer_max": _ANSWER_MAX_GLOBAL,
            "modulus": None,
            "parity": None,
            "sign": None,
            "hints": [],
        }
    text = problem_text
    hints: list[str] = []
    modulus = None

    for pat in (
        r"\\pmod\{([0-9][0-9,]*)\}",
        r"\\bmod\s*([0-9][0-9,]*)",
        r"\(mod\s*([0-9][0-9,]*)\)",
        r"\bmodulo\s*([0-9][0-9,]*)",
        r"\bmod\s*([0-9][0-9,]*)\b",
        r"remainder\s+when\s+[^.\n]{0,120}?\s+is\s+divided\s+by\s*([0-9][0-9,]*)",
    ):
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            v = _v14d_safe_int_from_match(m.group(1))
            if v is not None:
                modulus = v
                hints.append(f"modulus_candidate={v}")
                break
        if modulus is not None:
            break

    parity = None
    if re.search(r"\bodd\s+integer\b", text, re.I) or re.search(r"\bmust\s+be\s+odd\b", text, re.I):
        parity = "odd"
        hints.append("parity=odd")
    elif re.search(r"\beven\s+integer\b", text, re.I) or re.search(r"\bmust\s+be\s+even\b", text, re.I):
        parity = "even"
        hints.append("parity=even")

    sign = None
    if re.search(r"\bpositive\s+integer\b", text, re.I):
        sign = "positive"
        hints.append("sign=positive")
    elif re.search(r"\bnon[- ]?negative\b", text, re.I):
        sign = "nonnegative"
        hints.append("sign=nonnegative")

    return {
        "answer_min": _ANSWER_MIN_GLOBAL,
        "answer_max": _ANSWER_MAX_GLOBAL,
        "modulus": modulus,
        "parity": parity,
        "sign": sign,
        "hints": hints,
    }


def format_competition_constraint_block() -> str:
    return (
        "\n\n### Competition output contract (fixed)\n"
        "- The reported final answer MUST be a single integer in [0, 99999] inclusive.\n"
        "- If the problem asks for a remainder modulo m, the final boxed integer must follow that convention.\n"
    )


def format_explicit_constraint_block(c: dict) -> str:
    lines = [
        format_competition_constraint_block().rstrip(),
        "\n### Auto-extracted explicit hints (verify against problem text)\n",
    ]
    if c.get("modulus") is not None:
        lines.append(
            f"- Problem suggests working modulo m = {c['modulus']}. "
            "Align the final boxed answer with this.\n"
        )
    if c.get("parity"):
        lines.append(f"- Parity hint: answer should be {c['parity']}.\n")
    if c.get("sign") == "positive":
        lines.append("- Sign hint: answer should be a positive integer.\n")
    elif c.get("sign") == "nonnegative":
        lines.append("- Sign hint: answer should be nonnegative.\n")
    if len(lines) == 2:
        lines.append("- (No extra modulus/parity/sign patterns detected by simple rules.)\n")
    return "".join(lines)


'''

CFG_V16E_EXTRA = r'''CFG.v16d_score_gap_escalation = 0.09
CFG.v16d_score_gap_tight = 0.065
CFG.v16d_final_audit_max_vote_margin = 2
CFG.v16d_late_stage_problems_cutoff = 3
CFG.v16d_late_stage_safe_left_cutoff = 180.0
CFG.v16d_role_prompt_variant = 'v16d_default'
CFG.v16e_role_prompt_variant = 'v16e_default'


'''

# v16 の v16_need_final_audit 〜 v16_apply_final_audit まで（screening_attempts の直前）
OLD_INNER_AUDIT_FUNCS = """    def v16_need_final_audit(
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

"""

NEW_INNER_V16D_FUNCS = r'''    def v16d_offbyone_deterministic(top_a, heavy_a, scored_answers, baseline_results):
        """heavy と top が隣接整数のときだけ局所比較し、未解決なら narrow audit に渡す。"""
        try:
            ta = int(top_a)
            ha = int(heavy_a)
        except (TypeError, ValueError):
            return None, 'skipped_non_int'
        if abs(ta - ha) != 1:
            return None, 'skipped_not_adjacent'
        items = []
        for it in scored_answers or []:
            try:
                ai = int(it['answer'])
            except (TypeError, ValueError, KeyError):
                continue
            if ai in (ta, ha):
                items.append(it)
        top_present = any(int(it['answer']) == ta for it in items)
        heavy_present = any(int(it['answer']) == ha for it in items)
        if top_present and not heavy_present:
            return None, 'heavy_outside_baseline_pool'
        if len(items) >= 2:
            items.sort(key=lambda x: (x['score'], x['votes']), reverse=True)
            s0, v0 = items[0]['score'], items[0]['votes']
            s1, v1 = items[1]['score'], items[1]['votes']
            if (s0, v0) > (s1, v1):
                return int(items[0]['answer']), 'scored_clear_winner'
            if (s0, v0) == (s1, v1):
                return None, 'tie_scored'
            return int(items[0]['answer']), 'scored_partial_order'
        va = sum(
            1
            for r in baseline_results or []
            if r.get('Answer') is not None and int(r['Answer']) == ta
        )
        vb = sum(
            1
            for r in baseline_results or []
            if r.get('Answer') is not None and int(r['Answer']) == ha
        )
        if vb > va:
            return ha, 'baseline_votes_pref_heavy'
        if va > vb:
            return ta, 'baseline_votes_pref_top'
        return None, 'tie_votes'

    def v16d_need_narrow_final_audit(verifier_uncertain, top_a, heavy_a, vote_margin, offbyone_meta):
        """UNCERTAIN かつ隣接 1 差で、決定論が同率のときだけ狭い final_auditor を許可。"""
        max_margin = int(getattr(self.cfg, 'v16d_final_audit_max_vote_margin', 2))
        if not verifier_uncertain:
            return False, 'not_uncertain'
        if top_a is None or heavy_a is None:
            return False, 'missing_candidate'
        try:
            ta = int(top_a)
            ha = int(heavy_a)
        except (TypeError, ValueError):
            return False, 'non_int'
        if abs(ta - ha) != 1:
            return False, 'not_adjacent'
        if vote_margin > max_margin:
            return False, 'vote_margin_too_large'
        if offbyone_meta in ('tie_scored', 'tie_votes', 'heavy_outside_baseline_pool'):
            return True, 'off_by_one_uncertain_tie'
        return False, f'no_narrow_needed_{offbyone_meta}'

    def v16d_apply_narrow_final_audit(current_pick, top_a, heavy_a, reason_label):
        """2 つの隣接整数だけを対象にした最終監査（広い tight race には使わない）。"""
        if top_a is None or heavy_a is None:
            return current_pick, 'skipped_missing'
        audit_budget = min(
            float(getattr(self.cfg, 'verifier_timeout', 16.0)),
            max(6.0, budget * float(getattr(self.cfg, 'final_auditor_budget_ratio', 0.08))),
        )
        if audit_budget <= 0:
            return current_pick, 'skipped_budget'
        audit_prompt = (
            f'Problem:\\n{problem_for_model}\\n\\n'
            'You must choose exactly one integer for submission. Two plausible answers differ by exactly 1:\\n'
            f'- A = \\\\boxed{{{top_a}}}\\n'
            f'- B = \\\\boxed{{{heavy_a}}}\\n'
            f'Current tentative choice: \\\\boxed{{{current_pick}}}\\n\\n'
            f'Internal context: {reason_label}\\n\\n'
            'Use at most one short exact check (modulus/parity/bounds/off-by-one). '
            'If still unsure, return UNCERTAIN (tentative choice is kept).\\n\\n'
            'Return exactly one verdict line: ACCEPT, REJECT, or UNCERTAIN.\\n'
            'ACCEPT keeps the tentative choice. REJECT must include exactly one corrected integer in \\\\boxed{}.'
        )
        aud_results, _ = run_solver_stage(
            [950],
            audit_budget,
            1,
            role='final_auditor',
            custom_problem=audit_prompt,
        )
        if not aud_results:
            return current_pick, 'no_auditor_output'
        rv = str(aud_results[0].get('ReviewVerdict') or 'uncertain').lower()
        alt = aud_results[0].get('Answer')
        if rv == 'reject' and alt is not None:
            try:
                ai = int(alt)
            except (TypeError, ValueError):
                return current_pick, 'reject_bad_int'
            if ai in (int(top_a), int(heavy_a)) and 0 <= ai <= 99999:
                return ai, 'reject_adopted_adjacent'
        return current_pick, f'kept_{rv}'

'''

OLD_NEED_AUDIT_BLOCK = """    need_audit_baseline, audit_reason_baseline = v16_need_final_audit(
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

"""

OLD_HIGH_CONF = """    if high_confidence:
        if need_audit_baseline:
            audited, audit_meta = v16_apply_final_audit(top_answer, audit_reason_baseline)
            print(
                f'\\nV16 final audit (high_confidence): meta={audit_meta} answer={audited}\\n'
            )
            return finalize_answer(audited)
        print(f'\\nHigh-confidence answer kept: {top_answer}\\n')
        return finalize_answer(top_answer)

"""

NEW_HIGH_CONF = r"""    _pv = getattr(self.cfg, 'v16e_role_prompt_variant', 'v16e_default')

    if high_confidence:
        print(f'\nHigh-confidence answer kept: {top_answer}\n')
        print(
            'V16e heavy gate: '
            'triggered=False | gate_reason=high_confidence | skipped_reason=high_confidence | '
            f'top_votes={top_votes} | vote_margin={vote_margin} | candidate_count={candidate_count} | '
            f'score_gap_ratio={score_gap_ratio:.3f} | python_error_flag={python_error_flag} | '
            f'safe_time_left_at_gate={safe_time_left:.2f} | budget_at_gate={budget:.2f} | '
            f'heavy_budget_sec=0.00 | role_prompt_variant={_pv}'
        )
        print(
            'V16e observability: '
            'heavy_planned=False | heavy_executed=False | heavy_candidate_present=False | '
            'verifier_invoked=False | verifier_switched=False | offbyone_meta=skipped | narrow_audit=False'
        )
        return finalize_answer(top_answer)

"""

OLD_ESCALATION_THROUGH_AUDIT = r"""    escalation_reason = 'stable_majority'
    if top_votes <= 1:
        escalation_reason = 'single_vote_top'
    elif vote_margin <= 0:
        escalation_reason = 'tied_top_candidates'
    elif candidate_count >= 3:
        escalation_reason = 'many_candidates'
    elif score_gap_ratio < 0.08:
        escalation_reason = 'small_score_gap'
    elif python_error_flag and candidate_count >= 2:
        escalation_reason = 'python_errors_with_split_votes'

    should_escalate = (
        not forced_light_mode
        and safe_time_left >= self.cfg.heavy_solver_parallel_min_safe_left
        and budget >= self.cfg.heavy_solver_parallel_min_budget
        and self.problems_remaining >= self.cfg.heavy_solver_parallel_min_problems_remaining
        and (
            top_votes <= 1
            or vote_margin <= 0
            or candidate_count >= 3
            or score_gap_ratio < 0.08
            or (python_error_flag and candidate_count >= 2)
        )
    )

    print(
        'Escalation decision: '
        f'triggered={should_escalate} | '
        f'reason={escalation_reason} | '
        f'candidate_count={candidate_count} | '
        f'top_votes={top_votes} | '
        f'vote_margin={vote_margin} | '
        f'score_gap_ratio={score_gap_ratio:.3f}'
    )

    heavy_candidate = None
    if should_escalate:
        heavy_budget = min(
            max(self.cfg.base_problem_timeout, budget * self.cfg.heavy_solver_budget_ratio),
            max(self.cfg.base_problem_timeout, budget - 20.0),
        )
        heavy_prompt = (
            f'Problem:\n{problem}\n\n'
            f'Baseline top answer: \\boxed{{{top_answer}}}\n\n'
            'Audit the baseline candidate quickly. If it still looks well-supported after a short exact check, you may keep it. '
            'Only switch when you can justify a stronger alternative.'
        )
        heavy_results, _ = run_solver_stage(
            [100],
            heavy_budget,
            1,
            role='heavy_solver',
            custom_problem=heavy_prompt,
        )
        if heavy_results:
            heavy_candidate = heavy_results[0].get('Answer')
            print(f'Heavy candidate: {heavy_candidate}')

    final_candidate = top_answer
    verifier_switched = False
    if heavy_candidate is not None and heavy_candidate != top_answer:
        verifier_budget = min(self.cfg.verifier_timeout, max(8.0, budget * 0.10))
        verify_prompt = (
            f'Problem:\n{problem}\n\n'
            f'Baseline top answer: \\boxed{{{top_answer}}}\n'
            f'Heavy candidate: \\boxed{{{heavy_candidate}}}\n\n'
            'Choose between the baseline top answer and the heavy candidate. Return ACCEPT, REJECT, or UNCERTAIN. '
            'ACCEPT means keep baseline. REJECT means switch to the heavy candidate.'
        )
        verifier_results, _ = run_solver_stage(
            [900],
            verifier_budget,
            1,
            role='candidate_verifier',
            custom_problem=verify_prompt,
        )
        if verifier_results:
            review_verdict = str(verifier_results[0].get('ReviewVerdict') or 'uncertain').lower()
            if review_verdict == 'reject':
                final_candidate = heavy_candidate
                verifier_switched = True
                print(f'Candidate verifier switched to: {final_candidate}')
            elif review_verdict == 'accept':
                print(f'Candidate verifier kept baseline: {top_answer}')
            else:
                print(f'Candidate verifier was uncertain, kept baseline: {top_answer}')

    if need_audit_baseline and not verifier_switched:
        audited, audit_meta = v16_apply_final_audit(final_candidate, audit_reason_baseline)
        print(
            f'\nV16 final audit (pre_submit): meta={audit_meta} answer={audited}\n'
        )
        final_candidate = audited

"""

NEW_ESCALATION_THROUGH_AUDIT = r"""    score_gap_threshold = float(getattr(self.cfg, 'v16d_score_gap_escalation', 0.09))
    tight_gap = float(getattr(self.cfg, 'v16d_score_gap_tight', 0.065))
    adj_disagree = False
    if candidate_count >= 2 and scored_answers:
        try:
            a0 = int(scored_answers[0]['answer'])
            a1 = int(scored_answers[1]['answer'])
            adj_disagree = abs(a0 - a1) == 1 and vote_margin <= 1
        except (TypeError, ValueError, KeyError):
            adj_disagree = False

    many_candidates_compound = candidate_count >= 3 and (
        top_votes <= 1 or vote_margin <= 0 or score_gap_ratio < tight_gap
    )
    uncertainty_escalation = (
        top_votes <= 1
        or vote_margin <= 0
        or score_gap_ratio < score_gap_threshold
        or (python_error_flag and candidate_count >= 2)
        or many_candidates_compound
        or adj_disagree
    )

    gate_reason = 'stable_majority'
    if uncertainty_escalation:
        if top_votes <= 1:
            gate_reason = 'single_vote_top'
        elif vote_margin <= 0:
            gate_reason = 'tied_top_candidates'
        elif python_error_flag and candidate_count >= 2:
            gate_reason = 'python_errors_with_split_votes'
        elif many_candidates_compound:
            gate_reason = 'many_candidates_compound'
        elif adj_disagree:
            gate_reason = 'adjacent_top_two_disagree'
        elif score_gap_ratio < score_gap_threshold:
            gate_reason = 'small_score_gap'

    resource_ok = (
        safe_time_left >= self.cfg.heavy_solver_parallel_min_safe_left
        and budget >= self.cfg.heavy_solver_parallel_min_budget
        and self.problems_remaining >= self.cfg.heavy_solver_parallel_min_problems_remaining
    )

    late_n = int(getattr(self.cfg, 'v16d_late_stage_problems_cutoff', 3))
    late_sl = float(getattr(self.cfg, 'v16d_late_stage_safe_left_cutoff', 180.0))
    extreme_uncertainty = top_votes <= 1 and candidate_count >= 3
    late_stage_block = (
        self.problems_remaining <= late_n
        and safe_time_left < late_sl
        and not extreme_uncertainty
    )

    gate_open_for_heavy = uncertainty_escalation and not forced_light_mode

    skipped_reason = 'none'
    if forced_light_mode:
        skipped_reason = 'forced_light_mode'
    elif not uncertainty_escalation:
        skipped_reason = 'no_uncertainty_signal'
    elif not resource_ok:
        if safe_time_left < self.cfg.heavy_solver_parallel_min_safe_left:
            skipped_reason = 'insufficient_safe_time'
        elif budget < self.cfg.heavy_solver_parallel_min_budget:
            skipped_reason = 'insufficient_budget'
        else:
            skipped_reason = 'insufficient_problems_remaining_buffer'
    elif late_stage_block:
        skipped_reason = 'late_stage_stability'

    should_run_heavy = gate_open_for_heavy and resource_ok and not late_stage_block

    uncertainty_depth = 0
    if top_votes <= 1:
        uncertainty_depth += 1
    if vote_margin <= 0:
        uncertainty_depth += 1
    if many_candidates_compound:
        uncertainty_depth += 1
    if score_gap_ratio < score_gap_threshold:
        uncertainty_depth += 1
    if python_error_flag and candidate_count >= 2:
        uncertainty_depth += 1
    if adj_disagree:
        uncertainty_depth += 1

    ratio = float(self.cfg.heavy_solver_budget_ratio)
    if uncertainty_depth >= 4:
        ratio = min(0.50, ratio * 1.22)
    elif uncertainty_depth >= 3:
        ratio = min(0.48, ratio * 1.12)
    elif uncertainty_depth >= 2:
        ratio = min(0.45, ratio * 1.06)

    planned_heavy_budget = 0.0
    if should_run_heavy:
        planned_heavy_budget = min(
            max(self.cfg.base_problem_timeout, budget * ratio),
            max(self.cfg.base_problem_timeout, budget - 20.0),
        )
        planned_heavy_budget = max(planned_heavy_budget, min(budget * 0.18, 55.0))

    print(
        'V16e heavy gate: '
        f'triggered={gate_open_for_heavy} | gate_reason={gate_reason} | skipped_reason={skipped_reason} | '
        f'top_votes={top_votes} | vote_margin={vote_margin} | candidate_count={candidate_count} | '
        f'score_gap_ratio={score_gap_ratio:.3f} | python_error_flag={python_error_flag} | '
        f'adj_disagree={adj_disagree} | '
        f'safe_time_left_at_gate={safe_time_left:.2f} | budget_at_gate={budget:.2f} | '
        f'heavy_budget_sec={planned_heavy_budget:.2f} | role_prompt_variant={_pv}'
    )

    heavy_executed = False
    heavy_candidate = None
    if should_run_heavy:
        heavy_budget = planned_heavy_budget
        heavy_prompt = (
            f'Problem:\n{problem_for_model}\n\n'
            f'Baseline top answer: \\boxed{{{top_answer}}}\n\n'
            'Audit the baseline and try a different natural method. If it yields another integer, output that '
            '\\boxed{} for comparison. If the baseline survives short exact checks, repeat the same \\boxed{}.\n'
            'Keep the writeup short; avoid a full restart from scratch.'
        )
        heavy_results, _ = run_solver_stage(
            [100],
            heavy_budget,
            1,
            role='heavy_solver',
            custom_problem=heavy_prompt,
        )
        heavy_executed = bool(heavy_results)
        if heavy_results:
            heavy_candidate = heavy_results[0].get('Answer')
            print(f'Heavy candidate: {heavy_candidate}')

    final_candidate = top_answer
    verifier_switched = False
    verifier_uncertain = False
    offbyone_meta = 'skipped'
    narrow_audit_fired = False

    verifier_invoked = heavy_candidate is not None and heavy_candidate != top_answer
    if verifier_invoked:
        verifier_budget = min(self.cfg.verifier_timeout, max(8.0, budget * 0.10))
        verify_prompt = (
            f'Problem:\n{problem_for_model}\n\n'
            f'Baseline top answer: \\boxed{{{top_answer}}}\n'
            f'Heavy candidate: \\boxed{{{heavy_candidate}}}\n\n'
            'The problem text may include appended explicit hints (modulus/parity/range). Verify them against the wording.\n\n'
            'Choose between the baseline top answer and the heavy candidate. Return ACCEPT, REJECT, or UNCERTAIN. '
            'ACCEPT means keep baseline. REJECT means switch to the heavy candidate.'
        )
        verifier_results, _ = run_solver_stage(
            [900],
            verifier_budget,
            1,
            role='candidate_verifier',
            custom_problem=verify_prompt,
        )
        if verifier_results:
            review_verdict = str(verifier_results[0].get('ReviewVerdict') or 'uncertain').lower()
            if review_verdict == 'reject':
                final_candidate = heavy_candidate
                verifier_switched = True
                print(f'Candidate verifier switched to: {final_candidate}')
            elif review_verdict == 'accept':
                print(f'Candidate verifier kept baseline: {top_answer}')
            else:
                verifier_uncertain = True
                print(f'Candidate verifier was uncertain, kept baseline: {top_answer}')

    if (
        heavy_candidate is not None
        and top_answer is not None
        and verifier_uncertain
        and not verifier_switched
    ):
        try:
            if abs(int(top_answer) - int(heavy_candidate)) == 1:
                pick, offbyone_meta = v16d_offbyone_deterministic(
                    top_answer,
                    heavy_candidate,
                    scored_answers,
                    baseline_results,
                )
                if pick is not None:
                    print(
                        f'\nV16e off_by_one_resolve: meta={offbyone_meta} '
                        f'top={top_answer} heavy={heavy_candidate} -> {pick}\n'
                    )
                    final_candidate = pick
        except (TypeError, ValueError) as exc:
            offbyone_meta = f'offbyone_error:{exc}'

    need_narrow, narrow_reason = v16d_need_narrow_final_audit(
        verifier_uncertain,
        top_answer,
        heavy_candidate,
        vote_margin,
        offbyone_meta,
    )
    if need_narrow and not verifier_switched and heavy_candidate is not None:
        narrow_audit_fired = True
        audited, audit_meta = v16d_apply_narrow_final_audit(
            final_candidate,
            top_answer,
            heavy_candidate,
            narrow_reason,
        )
        print(
            f'\nV16e narrow final audit: meta={audit_meta} answer={audited} reason={narrow_reason}\n'
        )
        final_candidate = audited

    print(
        'V16e observability: '
        f'heavy_planned={gate_open_for_heavy} | heavy_executed={heavy_executed} | '
        f'heavy_candidate_present={heavy_candidate is not None} | '
        f'verifier_invoked={verifier_invoked} | verifier_switched={verifier_switched} | '
        f'offbyone_meta={offbyone_meta} | narrow_audit={narrow_audit_fired}'
    )

"""

SOLVE_PROBLEM_HEAD = """def _version16_solve_problem(self, problem: str) -> int:
    print(f'\\nProblem: {problem}\\n')
"""

SOLVE_PROBLEM_HEAD_NEW_E = """def _version16e_solve_problem(self, problem: str) -> int:
    print(f'\\nProblem: {problem}\\n')

    _v14d_cons = extract_explicit_answer_constraints(problem)
    _v14d_extra = format_explicit_constraint_block(_v14d_cons)
    problem_for_model = problem + _v14d_extra
    if _v14d_cons.get('hints'):
        print(
            'V16e explicit hints (for heavy/verifier/narrow_audit only; baseline solver uses raw problem): '
            f'{_v14d_cons.get("hints")!r}'
        )
"""

OLD_EFFECTIVE = """        effective_problem = problem if custom_problem is None else custom_problem
"""

NEW_EFFECTIVE_16E = """        effective_problem = (
            problem
            if custom_problem is None and role == 'solver'
            else (problem_for_model if custom_problem is None else custom_problem)
        )
"""


def _strip_solver_suffix(src: str) -> str:
    suffix = "\n\nsolver = AIMO3Solver(CFG)\n"
    if src.endswith(suffix):
        src = src[: -len(suffix)]
    if src.endswith("\nsolver = AIMO3Solver(CFG)\n"):
        src = src[: -len("\nsolver = AIMO3Solver(CFG)\n")]
    return src


def _patch_solve_cell_e(src: str) -> str:
    out = src
    if ANCHOR_CFG_FALLBACK not in out:
        raise SystemExit("anchor CFG.budget_fallback_attempts not found (16E)")
    out = out.replace(ANCHOR_CFG_FALLBACK, ANCHOR_CFG_FALLBACK + CFG_V16E_EXTRA, 1)
    anchor_role = "def _version16_get_role_config(self, role: str) -> dict:\n"
    if anchor_role not in out:
        raise SystemExit("def _version16_get_role_config not found (16E)")
    out = out.replace(anchor_role, V14D_CONSTRAINT_HELPERS + anchor_role, 1)

    if SOLVE_PROBLEM_HEAD not in out:
        raise SystemExit("solve_problem head anchor not found (16E)")
    out = out.replace(SOLVE_PROBLEM_HEAD, SOLVE_PROBLEM_HEAD_NEW_E, 1)

    if OLD_EFFECTIVE not in out:
        raise SystemExit("effective_problem anchor not found (16E)")
    out = out.replace(OLD_EFFECTIVE, NEW_EFFECTIVE_16E, 1)

    if OLD_INNER_AUDIT_FUNCS not in out:
        raise SystemExit("old inner audit funcs not found (16E)")
    out = out.replace(OLD_INNER_AUDIT_FUNCS, NEW_INNER_V16D_FUNCS, 1)

    if OLD_NEED_AUDIT_BLOCK not in out:
        raise SystemExit("need_audit block not found (16E)")
    out = out.replace(OLD_NEED_AUDIT_BLOCK, "", 1)

    if OLD_HIGH_CONF not in out:
        raise SystemExit("high_confidence block not found (16E)")
    out = out.replace(OLD_HIGH_CONF, NEW_HIGH_CONF, 1)

    if OLD_ESCALATION_THROUGH_AUDIT not in out:
        raise SystemExit("escalation through audit block not found (16E)")
    out = out.replace(OLD_ESCALATION_THROUGH_AUDIT, NEW_ESCALATION_THROUGH_AUDIT, 1)

    out = out.replace("_version16_", "_version16e_")
    return out


def _guard_cell_e() -> str:
    return """solver = AIMO3Solver(CFG)

# Version16E 経路で動いているかを評価前に確認する。
_v16e_runtime_snapshot = {
    'solve_problem': getattr(AIMO3Solver.solve_problem, '__name__', None),
    'role_config': getattr(AIMO3Solver._get_role_config, '__name__', None),
    'verifier_dual_timeout': CFG.verifier_dual_timeout,
    'enable_parallel_verifier': CFG.enable_parallel_verifier,
    'select_answer_min_votes': CFG.select_answer_min_votes,
    'select_answer_min_answers': CFG.select_answer_min_answers,
    'final_auditor_turns': getattr(CFG, 'final_auditor_turns', None),
    'final_auditor_min_safe_left': getattr(CFG, 'final_auditor_min_safe_left', None),
    'v16d_score_gap_escalation': getattr(CFG, 'v16d_score_gap_escalation', None),
}
print('V16E runtime guard:', _v16e_runtime_snapshot)
assert _v16e_runtime_snapshot['solve_problem'] == '_version16e_solve_problem', _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['role_config'] == '_version16e_get_role_config', _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['verifier_dual_timeout'] == 0.0, _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['enable_parallel_verifier'] is False, _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['select_answer_min_votes'] == 1, _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['select_answer_min_answers'] == 1, _v16e_runtime_snapshot
assert _v16e_runtime_snapshot['final_auditor_turns'] == 14, _v16e_runtime_snapshot
print('V16E runtime guard passed.')
"""


def _write_submit(out_path: Path) -> None:
    nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    src = "".join(nb["cells"][CELL_IDX_SUB]["source"])
    new_src = _ensure_rescue_reviewer_seed_offset(_patch_solve_cell_e(_strip_solver_suffix(src)))
    new_src = new_src.rstrip() + "\n\nsolver = AIMO3Solver(CFG)\n"
    nb["cells"][CELL_IDX_SUB]["source"] = [new_src]
    out_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", out_path)


def _write_eval(out_path: Path, output_subdir: str, title: str) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _ensure_rescue_reviewer_seed_offset(_patch_solve_cell_e(patch))
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_guard_cell_e()]

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", output_subdir)
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version16 evaluation run", title)
    whole = whole.replace("_v16_runtime_snapshot", "_v16e_runtime_snapshot")
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_submit(OUT_SUB_E)
    _write_eval(OUT_EVL_E, "version16e_eval_outputs", "Version16E evaluation run")
    print("OK")


if __name__ == "__main__":
    main()
