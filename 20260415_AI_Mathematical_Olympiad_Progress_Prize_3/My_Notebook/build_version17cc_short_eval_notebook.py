# -*- coding: utf-8 -*-
"""Version17CC: 短期ローカル検証専用 eval ノート（reference 全問 + 追跡 hard50 のみ）を生成する。

Version17BB の診断用構成を引き継ぎつつ、以下を追加する。
- safe planner（neighbor_expand / candidate_list / custom_check 優先）
- check_expr と逆向き確かめ算のスコア補助
- short-eval の出力を short_eval_result.json 1ファイルへ集約
- tracking group（guard / bridge / recovery）の明示付与
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from build_version16d_notebooks import (  # noqa: E402
    CELL_IDX_EVL_GUARD,
    CELL_IDX_EVL_SOLVE,
    CELL_IDX_SUB,
    EVL_V16,
    SUB_V16,
    _ensure_rescue_reviewer_seed_offset,
    _patch_solve_cell_d,
    _strip_solver_suffix,
)
from build_version17_notebooks import (  # noqa: E402
    _guard_cell_v17,
    _patch_process_attempt_cell,
    _patch_v17_on_16d_fixed,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_EVL_17CC = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb"
)

# eval セル内で DATASET_ROWS 構築直後に挿入する hard50 絞り込み（reference は全行）
ANCHOR_BEFORE_TOTAL_EVAL = """    DATASET_ROWS[dataset_name] = rows

TOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())
"""

# hard50 追跡 id はビルダーにハードコード（変更時はここと再生成のみ）
HARD50_FILTER_BLOCK = """    DATASET_ROWS[dataset_name] = rows

# Version17CC short-eval: hard50 は追跡対象 id のみ（reference は全問のまま）
_VERSION17CC_HARD50_IDS = frozenset({
    'IMO081',
    'N00490',
    'N02457',
    '86e8e5',
    'N00559',
    'N03976',
})
_VERSION17CC_TRACKING_GROUPS = {
    'IMO081': 'guard',
    'N00490': 'guard',
    'N02457': 'guard',
    '86e8e5': 'bridge',
    'dd7f5e': 'bridge',
    'N00559': 'recovery',
    'N03976': 'recovery',
}
_VERSION17CC_TRACKING_LABELS = {
    'guard': '守る問題',
    'bridge': '橋渡し問題',
    'recovery': '回収問題',
    'other': 'その他',
}
_VERSION17CC_BRIDGE_REFERENCE_IDS = frozenset({'dd7f5e'})

def _v17cc_tracking_group_for(problem_id: str) -> str:
    return _VERSION17CC_TRACKING_GROUPS.get(str(problem_id).strip(), 'other')

_h50_rows = DATASET_ROWS.get('hard50')
if _h50_rows is not None:
    DATASET_ROWS['hard50'] = [
        r for r in _h50_rows if str(r.get('id', '')).strip() in _VERSION17CC_HARD50_IDS
    ]
    _ids_kept = sorted({str(r.get('id', '')).strip() for r in DATASET_ROWS['hard50']})
    print(
        'Version17CC short-eval: hard50 filtered to',
        len(DATASET_ROWS['hard50']),
        'rows | ids=',
        _ids_kept,
    )
    _missing = sorted(_VERSION17CC_HARD50_IDS - set(_ids_kept))
    if _missing:
        print('Version17CC short-eval: requested hard50 ids not present in source CSV:', _missing)

_ref_rows = DATASET_ROWS.get('reference') or []
_ref_ids = {str(r.get('id', '')).strip() for r in _ref_rows}
_bridge_ref_present = sorted(_ref_ids & _VERSION17CC_BRIDGE_REFERENCE_IDS)
if _bridge_ref_present:
    print('Version17CC short-eval: bridge ids present on reference side:', _bridge_ref_present)

TOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())
"""

EVAL_FILE_BLOCK_OLD = """    problem_dir = RUN_DIR / 'logs' / dataset_name / f'{dataset_problem_index:03d}_{problem_id}'
    problem_dir.mkdir(parents=True, exist_ok=True)
    (problem_dir / 'stdout.log').write_text(raw_log_text, encoding='utf-8')
    if attempt_df is not None:
        attempt_df.to_csv(problem_dir / 'attempts.csv', index=False, encoding='utf-8-sig')
    if vote_df is not None:
        vote_df.to_csv(problem_dir / 'votes.csv', index=False, encoding='utf-8-sig')
"""

EVAL_FILE_BLOCK_NEW = """    problem_log_key = f'{dataset_name}/{dataset_problem_index:03d}_{problem_id}'
"""

EVAL_TRACKING_HEADER_OLD = """    problem_id = str(row.get('id', dataset_problem_index))
    problem_text = str(row.get('problem', ''))
    gold = int(row['answer']) if row.get('answer') not in (None, '') else None
"""

EVAL_TRACKING_HEADER_NEW = """    problem_id = str(row.get('id', dataset_problem_index))
    problem_text = str(row.get('problem', ''))
    gold = int(row['answer']) if row.get('answer') not in (None, '') else None
    tracking_group = _v17cc_tracking_group_for(problem_id)
    tracking_label = _VERSION17CC_TRACKING_LABELS.get(tracking_group, _VERSION17CC_TRACKING_LABELS['other'])
"""

TRACKING_FIELDS_OLD = """        'problem_id': problem_id,
        'gold': gold,
"""

TRACKING_FIELDS_NEW = """        'problem_id': problem_id,
        'tracking_group': tracking_group,
        'tracking_group_label': tracking_label,
        'is_guard_problem': tracking_group == 'guard',
        'is_bridge_problem': tracking_group == 'bridge',
        'is_recovery_problem': tracking_group == 'recovery',
        'gold': gold,
"""

RAW_LOG_FIELD_OLD = """        'raw_log_dir': str(problem_dir),
        'error_message': error_message,
"""

RAW_LOG_FIELD_NEW = """        'raw_log_dir': str(SINGLE_REPORT_PATH),
        'problem_log_key': problem_log_key,
        'error_message': error_message,
"""

AFTER_ATTEMPT_INFO_OLD = """    concise_result.update(attempt_info)

    obs = {
"""

AFTER_ATTEMPT_INFO_NEW = """    concise_result.update(attempt_info)

    def _df_records(frame):
        if frame is None or frame.empty:
            return []
        tmp = frame.where(pd.notna(frame), None)
        return tmp.to_dict(orient='records')

    PER_PROBLEM_DIAGNOSTICS.append({
        'dataset': dataset_name,
        'dataset_problem_index': dataset_problem_index,
        'problem_id': problem_id,
        'tracking_group': tracking_group,
        'tracking_group_label': tracking_label,
        'gold': gold,
        'prediction': prediction,
        'is_correct': is_correct,
        'elapsed_sec': elapsed_sec,
        'problem_log_key': problem_log_key,
        'raw_stdout': raw_log_text,
        'attempt_rows': _df_records(attempt_df),
        'vote_rows': _df_records(vote_df),
        'budget_info': budget_info,
        'summary_info': summary_info,
        'arbitration_info': arbitration_info,
        'arbitration_inputs': arbitration_inputs,
        'verifier_info': verifier_info,
        'attempt_info': attempt_info,
    })

    obs = {
"""

RUN_METADATA_EXTRA_OLD = """    'global_stop_margin_sec': GLOBAL_STOP_MARGIN_SEC,
    'problems_remaining_mode': 'reset_per_dataset',
"""

RUN_METADATA_EXTRA_NEW = """    'global_stop_margin_sec': GLOBAL_STOP_MARGIN_SEC,
    'problems_remaining_mode': 'reset_per_dataset',
    'hard50_tracking_ids': sorted(_VERSION17CC_HARD50_IDS),
    'tracking_groups': dict(_VERSION17CC_TRACKING_GROUPS),
    'tracking_group_labels': dict(_VERSION17CC_TRACKING_LABELS),
    'bridge_reference_ids': sorted(_VERSION17CC_BRIDGE_REFERENCE_IDS),
"""

RUN_METADATA_WRITE_OLD = """(RUN_DIR / 'run_metadata.json').write_text(json.dumps(run_metadata, indent=2, ensure_ascii=False), encoding='utf-8')
"""

RUN_METADATA_WRITE_NEW = """SINGLE_REPORT_PATH = RUN_DIR / 'short_eval_result.json'
PER_PROBLEM_DIAGNOSTICS = []
"""

DATASET_PER_PROBLEM_CSV_OLD = """    pd.DataFrame(dataset_results).to_csv(
        RUN_DIR / f'{dataset_name}_per_problem.csv',
        index=False,
        encoding='utf-8-sig',
    )
"""

INSERT_DIAGNOSTICS_WRITE_OLD = """final_status = {
"""

INSERT_DIAGNOSTICS_WRITE_NEW = """final_status = {
"""

FINAL_STATUS_EXTRA_OLD = """    'num_problem_results': len(all_problem_results),
}
"""

FINAL_STATUS_EXTRA_NEW = """    'num_problem_results': len(all_problem_results),
    'single_report_json': str(SINGLE_REPORT_PATH),
}
"""

ALL_RESULTS_CSV_WRITE_OLD = """problem_df.to_csv(RUN_DIR / 'all_per_problem_results.csv', index=False, encoding='utf-8-sig')
"""

SUMMARY_CSV_WRITE_OLD = """summary_df.to_csv(RUN_DIR / 'dataset_summary.csv', index=False, encoding='utf-8-sig')
"""

FINAL_STATUS_WRITE_OLD = """(RUN_DIR / 'final_status.json').write_text(json.dumps(final_status, indent=2, ensure_ascii=False), encoding='utf-8')
"""

FINAL_STATUS_WRITE_NEW = """_report_problem_rows = problem_df.where(pd.notna(problem_df), None).to_dict(orient='records')
_report_summary_rows = summary_df.where(pd.notna(summary_df), None).to_dict(orient='records')
single_report = {
    'run_metadata': run_metadata,
    'final_status': final_status,
    'dataset_summary': _report_summary_rows,
    'all_problem_results': _report_problem_rows,
    'per_problem_diagnostics': PER_PROBLEM_DIAGNOSTICS,
}
SINGLE_REPORT_PATH.write_text(json.dumps(single_report, indent=2, ensure_ascii=False), encoding='utf-8')
print(f'SINGLE_REPORT={SINGLE_REPORT_PATH}')
"""

SAFE_TEMPLATE_LIST_OLD = '["none","neighbor_expand","brute_local","step_scan","bounded_fullscan","candidate_list","custom_check"]'
SAFE_TEMPLATE_LIST_NEW = '["none","neighbor_expand","candidate_list","custom_check"]'

CHECK_EXPR_LINE_OLD_1 = '                \'  "check_expr": python boolean expression using variable x, or null\\n\'\n'
CHECK_EXPR_LINE_NEW_1 = (
    '                \'  "check_expr": python boolean expression using variable x, or null\\n\'\n'
    '                \'- Prioritize custom_check with a short deterministic check_expr for candidate validation.\\n\'\n'
)

CHECK_EXPR_LINE_OLD_2 = '            \'- "check_expr": python boolean expression using x, or null\\n\'\n'
CHECK_EXPR_LINE_NEW_2 = (
    '            \'- "check_expr": python boolean expression using x, or null\\n\'\n'
    '            \'- Prioritize custom_check with a short deterministic check_expr.\\n\'\n'
)

PLANNER_GUARD_OLD = """        tpl = str(plan.get('template') or 'none').lower()
        rad = int(plan.get('radius') or 0)
"""

PLANNER_GUARD_NEW = """        tpl = str(plan.get('template') or 'none').lower()
        allowed_tpl = {'none', 'neighbor_expand', 'candidate_list', 'custom_check'}
        if tpl not in allowed_tpl:
            print(f'V17 planner template blocked by safe policy: {tpl}')
            tpl = 'none'
        rad = int(plan.get('radius') or 0)
"""

PARSE_INIT_OLD = """    def v17_parse_planner_extra(text, scored_answers, top_a, heavy_a, final_a):
        if not text or not getattr(self.cfg, 'v17_enable_planner', False):
            print('V17 planner parse skipped: empty text or disabled')
            return []
"""

PARSE_INIT_NEW = """    def v17_parse_planner_extra(text, scored_answers, top_a, heavy_a, final_a):
        self._v17_last_planner_meta = {
            'template': 'none',
            'has_expr': False,
            'candidate_list': [],
            'candidate_list_small': [],
            'expr_status': 'not_run',
            'expr_pass_count': 0,
        }
        if not text or not getattr(self.cfg, 'v17_enable_planner', False):
            print('V17 planner parse skipped: empty text or disabled')
            return []
"""

PLANNER_JSON_PRINT_OLD = """        print(
            'V17 planner json: '
            f'template={tpl} | radius={rad} | lo={lo} | hi={hi} | '
            f'step={st} | has_expr={bool(expr)}'
        )
"""

PLANNER_JSON_PRINT_NEW = """        print(
            'V17 planner json: '
            f'template={tpl} | radius={rad} | lo={lo} | hi={hi} | '
            f'step={st} | has_expr={bool(expr)}'
        )
        planner_meta = {
            'template': tpl,
            'has_expr': bool(expr),
            'candidate_list': [],
            'candidate_list_small': [],
            'expr_status': 'missing' if not expr else 'not_run',
            'expr_pass_count': 0,
        }
        self._v17_last_planner_meta = planner_meta
"""

LISTED_BLOCK_OLD = """        listed = _parse_vals(raw_vals, list_lim)
        out.extend(listed)
        if listed:
            print(f'V17 candidate_list accepted: {len(listed)} values')
"""

LISTED_BLOCK_NEW = """        listed = _parse_vals(raw_vals, list_lim)
        planner_meta['candidate_list'] = list(listed)
        if 0 < len(listed) <= 3:
            planner_meta['candidate_list_small'] = list(listed)
            print(f'V17 small candidate_list detected: {listed}')
        out.extend(listed)
        if listed:
            print(f'V17 candidate_list accepted: {len(listed)} values')
        if listed and not expr:
            print(
                'V17 planner verification gap: '
                f'template={tpl} | candidate_list={len(listed)} | missing_check_expr=True'
            )
"""

CUSTOM_CHECK_BLOCK_OLD = """        elif tpl == 'custom_check':
            cands = _parse_vals(raw_vals, max(80, list_lim))
            if not cands:
                cands = v17_candidate_pool(
                    scored_answers,
                    top_a,
                    heavy_a,
                    final_a,
                    int(getattr(self.cfg, 'v17_candidate_cap', 36)),
                )[:220]
            if lo is not None and hi is not None:
                try:
                    a0 = max(0, int(lo))
                    a1 = min(99999, int(hi))
                    if a1 - a0 <= partial_lim:
                        cands = list(cands) + list(range(a0, a1 + 1))
                except (TypeError, ValueError):
                    pass
            out.extend(_sandbox_expr_filter(cands, expr, expr_tmo))
"""

CUSTOM_CHECK_BLOCK_NEW = """        elif tpl == 'custom_check':
            cands = _parse_vals(raw_vals, max(80, list_lim))
            if not cands:
                cands = v17_candidate_pool(
                    scored_answers,
                    top_a,
                    heavy_a,
                    final_a,
                    int(getattr(self.cfg, 'v17_candidate_cap', 36)),
                )[:220]
            if lo is not None and hi is not None:
                try:
                    a0 = max(0, int(lo))
                    a1 = min(99999, int(hi))
                    if a1 - a0 <= partial_lim:
                        cands = list(cands) + list(range(a0, a1 + 1))
                except (TypeError, ValueError):
                    pass
            if not expr:
                planner_meta['expr_status'] = 'missing'
                print(
                    'V17 custom_check unavailable: '
                    f'input={len(cands)} | reason=missing_check_expr'
                )
            else:
                passed_expr = _sandbox_expr_filter(cands, expr, expr_tmo)
                planner_meta['expr_pass_count'] = len(passed_expr)
                planner_meta['expr_status'] = 'ok' if passed_expr else 'no_pass'
                print(
                    'V17 planner check_expr result: '
                    f'input={len(cands)} | passed={len(passed_expr)} | expr_status={planner_meta["expr_status"]}'
                )
                out.extend(passed_expr)
"""

INSERT_RECHECK_HELPERS_ANCHOR = "    def v17_candidate_pool(scored_answers, top_a, heavy_a, final_a, cap, extra_ints=None):\n"
RECHECK_HELPERS_BLOCK = """    def v17_expr_support_bonus(x, expr_supported_set):
        if not expr_supported_set:
            return 0.0
        return 2.2 if x in expr_supported_set else -0.4

    def v17_small_candidate_bonus(x, planner_meta):
        if not isinstance(planner_meta, dict):
            return 0.0
        vals = planner_meta.get('candidate_list_small') or []
        if not vals:
            return 0.0
        if len(vals) == 1:
            return 0.9 if x == vals[0] else 0.0
        if len(vals) <= 3:
            return 0.55 if x in vals else 0.0
        return 0.0

    def v17_expr_pass_window(ref_x, pool, expr_supported_set, radius=2):
        if ref_x is None:
            return [], []
        checked = []
        for v in pool or []:
            try:
                vi = int(v)
            except (TypeError, ValueError):
                continue
            if abs(vi - ref_x) <= radius and vi not in checked:
                checked.append(vi)
        if not checked:
            lo = max(0, ref_x - radius)
            hi = min(99999, ref_x + radius)
            checked = list(range(lo, hi + 1))
        passed = [v for v in checked if v in expr_supported_set]
        return checked, passed

    def v17_reverse_neighbor_bonus(x, ref_x, scored_answers):
        if ref_x is None:
            return 0.0
        if x == ref_x:
            return 0.3
        if abs(x - ref_x) > 1:
            return 0.0
        ref_votes = 0
        cand_votes = 0
        for it in scored_answers or []:
            try:
                ai = int(it['answer'])
                vv = int(it.get('votes', 0))
            except (TypeError, ValueError, KeyError):
                continue
            if ai == ref_x:
                ref_votes = vv
            if ai == x:
                cand_votes = vv
        if cand_votes > ref_votes:
            return 1.4
        if cand_votes < ref_votes:
            return -0.8
        return 0.0

"""

V17_PICK_BEST_OLD = """    def v17_pick_best(scored_answers, top_a, heavy_a, final_a, cons, log_tag, extra_ints=None):
        cap = int(getattr(self.cfg, 'v17_candidate_cap', 14))
        pool = v17_candidate_pool(scored_answers, top_a, heavy_a, final_a, cap, extra_ints=extra_ints)
        if not pool:
            return None
        ref_x = None
        if top_a is not None:
            try:
                ref_x = int(top_a)
            except (TypeError, ValueError):
                ref_x = None
        best_x = pool[0]
        best_s = -1e18
        scored_rows = []
        for x in pool:
            b0 = v17_baseline_weight(x, scored_answers)
            b1 = v17_constraint_bonus(x, cons)
            b2 = v17_mod_consistency_bonus(x, ref_x, cons)
            s = b0 + b1 + b2
            scored_rows.append((x, s, b0, b1, b2))
            if s > best_s:
                best_s = s
                best_x = x
        scored_rows.sort(key=lambda t: t[1], reverse=True)
        top_rows = scored_rows[:5]
        top_dump = '; '.join(
            f'{r[0]}:total={r[1]:.3f}(base={r[2]:.3f},cons={r[3]:.3f},mod={r[4]:.3f})' for r in top_rows
        )
        print(f'V17 scoring [{log_tag}]: pool={len(pool)} pick={best_x} score={best_s:.4f}')
        print(f'V17 scoring detail [{log_tag}]: {top_dump}')
        return int(best_x)
"""

V17_PICK_BEST_NEW = """    def v17_pick_best(scored_answers, top_a, heavy_a, final_a, cons, log_tag, extra_ints=None):
        cap = int(getattr(self.cfg, 'v17_candidate_cap', 14))
        pool = v17_candidate_pool(scored_answers, top_a, heavy_a, final_a, cap, extra_ints=extra_ints)
        if not pool:
            return None
        ref_x = None
        if top_a is not None:
            try:
                ref_x = int(top_a)
            except (TypeError, ValueError):
                ref_x = None
        planner_meta = getattr(self, '_v17_last_planner_meta', {})
        if not isinstance(planner_meta, dict):
            planner_meta = {}
        small_list = planner_meta.get('candidate_list_small') or []
        expr_supported = set()
        for v in (extra_ints or []):
            try:
                vi = int(v)
            except (TypeError, ValueError):
                continue
            if 0 <= vi <= 99999:
                expr_supported.add(vi)
        if planner_meta:
            print(
                'V17 planner scoring context: '
                f'template={planner_meta.get("template")} | '
                f'expr_status={planner_meta.get("expr_status")} | '
                f'expr_pass_count={planner_meta.get("expr_pass_count", 0)} | '
                f'small_candidate_list={small_list}'
            )
            if planner_meta.get('has_expr') and not expr_supported:
                print(
                    'V17 check_expr gap: '
                    f'template={planner_meta.get("template")} | '
                    f'expr_status={planner_meta.get("expr_status")} | '
                    'scoring falls back to baseline/constraints'
                )
        if expr_supported:
            print(
                'V17 reverse-check context: '
                f'ref={ref_x} | expr_supported={len(expr_supported)}'
            )
        if expr_supported and ref_x is not None:
            checked, passed = v17_expr_pass_window(ref_x, pool, expr_supported, radius=2)
            print(
                'V17 expr pass set: '
                f'center={ref_x} | checked={checked} | passed={passed}'
            )
        best_x = pool[0]
        best_s = -1e18
        scored_rows = []
        for x in pool:
            b0 = v17_baseline_weight(x, scored_answers)
            b1 = v17_constraint_bonus(x, cons)
            b2 = v17_mod_consistency_bonus(x, ref_x, cons)
            b3 = v17_expr_support_bonus(x, expr_supported)
            b4 = v17_reverse_neighbor_bonus(x, ref_x, scored_answers)
            b5 = v17_small_candidate_bonus(x, planner_meta)
            hard_pen = 0.0
            if expr_supported and ref_x is not None and abs(x - ref_x) <= 1 and x not in expr_supported:
                agree = sum(1 for y in (ref_x - 1, ref_x, ref_x + 1) if y in expr_supported)
                if agree >= 2:
                    hard_pen = -7.5
                elif x != ref_x and ref_x in expr_supported:
                    hard_pen = -2.4
            s = b0 + b1 + b2 + b3 + b4 + b5 + hard_pen
            scored_rows.append((x, s, b0, b1, b2, b3, b4, b5, hard_pen))
            if s > best_s:
                best_s = s
                best_x = x
        scored_rows.sort(key=lambda t: t[1], reverse=True)
        top_rows = scored_rows[:5]
        top_dump = '; '.join(
            f'{r[0]}:total={r[1]:.3f}(base={r[2]:.3f},cons={r[3]:.3f},mod={r[4]:.3f},expr={r[5]:.3f},rev={r[6]:.3f},cand={r[7]:.3f},hard={r[8]:.3f})'
            for r in top_rows
        )
        best_row = next((r for r in scored_rows if r[0] == best_x), None)
        print(f'V17 scoring [{log_tag}]: pool={len(pool)} pick={best_x} score={best_s:.4f}')
        print(f'V17 scoring detail [{log_tag}]: {top_dump}')
        if best_row is not None:
            changed_by = []
            if abs(best_row[3]) > 1e-9:
                changed_by.append('cons')
            if abs(best_row[4]) > 1e-9:
                changed_by.append('mod')
            if abs(best_row[5]) > 1e-9:
                changed_by.append('expr')
            if abs(best_row[6]) > 1e-9:
                changed_by.append('rev')
            if abs(best_row[7]) > 1e-9:
                changed_by.append('cand')
            if abs(best_row[8]) > 1e-9:
                changed_by.append('hard')
            if not changed_by:
                changed_by.append('baseline_hold' if ref_x == best_x else 'base_only_switch')
            print(
                'V17 final constraint effect: '
                f'pick={best_x} | baseline_top={ref_x} | changed_by={"+".join(changed_by)}'
            )
            if ref_x is not None and abs(best_x - ref_x) <= 1:
                expr_state = 'pass' if best_x in expr_supported else 'fail'
                if best_row[6] > 0:
                    neighbor_state = 'better_than_ref'
                elif best_row[6] < 0:
                    neighbor_state = 'worse_than_ref'
                else:
                    neighbor_state = 'neutral'
                print(
                    'V17 reverse-check delta: '
                    f'candidate={best_x} | expr={expr_state} | neighbor={neighbor_state} | small_candidate={best_x in small_list}'
                )
        return int(best_x)
"""


def _replace_once(src: str, old: str, new: str, label: str) -> str:
    if old not in src:
        raise SystemExit(f"{label}: anchor not found")
    return src.replace(old, new, 1)


def _patch_eval_harness_cell(src: str) -> str:
    src = _replace_once(
        src,
        ANCHOR_BEFORE_TOTAL_EVAL,
        HARD50_FILTER_BLOCK,
        "17CC hard50 filter anchor",
    )
    src = _replace_once(src, EVAL_FILE_BLOCK_OLD, EVAL_FILE_BLOCK_NEW, "17CC diagnostics bundle block")
    src = _replace_once(src, EVAL_TRACKING_HEADER_OLD, EVAL_TRACKING_HEADER_NEW, "17CC tracking header")
    src = _replace_once(src, TRACKING_FIELDS_OLD, TRACKING_FIELDS_NEW, "17CC tracking fields")
    src = _replace_once(src, RAW_LOG_FIELD_OLD, RAW_LOG_FIELD_NEW, "17CC diagnostics path field")
    src = _replace_once(src, AFTER_ATTEMPT_INFO_OLD, AFTER_ATTEMPT_INFO_NEW, "17CC diagnostics append")
    src = _replace_once(src, RUN_METADATA_EXTRA_OLD, RUN_METADATA_EXTRA_NEW, "17CC run metadata groups")
    src = _replace_once(src, RUN_METADATA_WRITE_OLD, RUN_METADATA_WRITE_NEW, "17CC diagnostics globals")
    if DATASET_PER_PROBLEM_CSV_OLD in src:
        src = src.replace(DATASET_PER_PROBLEM_CSV_OLD, "", 1)
    src = _replace_once(src, INSERT_DIAGNOSTICS_WRITE_OLD, INSERT_DIAGNOSTICS_WRITE_NEW, "17CC diagnostics write")
    src = _replace_once(src, FINAL_STATUS_EXTRA_OLD, FINAL_STATUS_EXTRA_NEW, "17CC final status")
    src = _replace_once(src, ALL_RESULTS_CSV_WRITE_OLD, "", "17CC remove all_per_problem csv")
    src = _replace_once(src, SUMMARY_CSV_WRITE_OLD, "", "17CC remove dataset_summary csv")
    src = _replace_once(src, FINAL_STATUS_WRITE_OLD, FINAL_STATUS_WRITE_NEW, "17CC single report write")
    src = src.replace("=== Version16 evaluation run ===", "=== Version17CC short evaluation run ===", 1)
    src = src.replace(
        "'source_notebook': '44-50-let-me-over-cook-8de041-version16-eval.ipynb'",
        "'source_notebook': '44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb'",
        1,
    )
    return src


def _patch_guard_for_short_eval(src: str) -> str:
    src = src.replace("V17 runtime guard:", "V17CC short-eval runtime guard:", 1)
    src = src.replace("V17 runtime guard passed.", "V17CC short-eval runtime guard passed.", 1)
    return src


def _patch_solve_for_17cc(src: str) -> str:
    src = src.replace(SAFE_TEMPLATE_LIST_OLD, SAFE_TEMPLATE_LIST_NEW)
    src = src.replace(CHECK_EXPR_LINE_OLD_1, CHECK_EXPR_LINE_NEW_1, 1)
    src = src.replace(CHECK_EXPR_LINE_OLD_2, CHECK_EXPR_LINE_NEW_2, 1)
    src = _replace_once(src, PARSE_INIT_OLD, PARSE_INIT_NEW, "17CC planner meta init")
    src = _replace_once(src, PLANNER_JSON_PRINT_OLD, PLANNER_JSON_PRINT_NEW, "17CC planner meta capture")
    src = _replace_once(src, LISTED_BLOCK_OLD, LISTED_BLOCK_NEW, "17CC candidate list logging")
    src = _replace_once(src, CUSTOM_CHECK_BLOCK_OLD, CUSTOM_CHECK_BLOCK_NEW, "17CC custom check logging")
    src = src.replace(
        "- brute_local: partial scan in [local_low, local_high], small width only.\\n",
        "",
    )
    src = src.replace(
        "- step_scan: partial scan in [local_low, local_high] by step.\\n",
        "",
    )
    src = src.replace(
        "- bounded_fullscan: exhaustive scan in a bounded interval only.\\n",
        "",
    )
    src = _replace_once(src, PLANNER_GUARD_OLD, PLANNER_GUARD_NEW, "17CC planner safe template guard")
    src = _replace_once(
        src,
        INSERT_RECHECK_HELPERS_ANCHOR,
        RECHECK_HELPERS_BLOCK + INSERT_RECHECK_HELPERS_ANCHOR,
        "17CC recheck helper insertion",
    )
    src = _replace_once(src, V17_PICK_BEST_OLD, V17_PICK_BEST_NEW, "17CC scoring replacement")
    return src


def _write_short_eval(out_path: Path) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    patch = _patch_solve_for_17cc(patch)
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_patch_guard_for_short_eval(_guard_cell_v17())]

    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        if "EVAL_DATASET_ORDER = " not in src or "OUTPUT_ROOT = Path(" not in src:
            continue
        cell["source"] = [_patch_eval_harness_cell(src)]
        break
    else:
        raise SystemExit("eval harness cell not found (17CC short-eval)")

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", "version17cc_short_eval_outputs")
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version16 evaluation run", "Version17CC short evaluation run")
    whole = whole.replace("_v16_runtime_snapshot", "_v17_runtime_snapshot")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_short_eval(OUT_EVL_17CC)
    print("OK")


if __name__ == "__main__":
    main()
