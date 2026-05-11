# -*- coding: utf-8 -*-
"""Version17DD: 17CC を土台に safe planner を強化した短期 eval ノートを生成する。

方針:
- planner は candidate validation helper に限定する
- JSON は template/candidate_values/check_expr を主役にする
- Stage1 の軽量比較（planner と独立な band scan）を限定並列で試す
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import build_version17cc_short_eval_notebook as v17cc  # noqa: E402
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
OUT_EVL_17DD = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version17DD-short-eval.ipynb"
)

CFG_STAGE1_OLD = "CFG.v17_custom_expr_timeout_sec = 5.0\n"
CFG_STAGE1_NEW = """CFG.v17_custom_expr_timeout_sec = 5.0
CFG.v17_stage1_light_parallel = True
CFG.v17_stage1_parallel_timeout_sec = 16.0
"""

PLANNER_SYSTEM_START_OLD = "                'You are a JSON-only planning module for a math competition solver.\\n'\n"
PLANNER_SYSTEM_START_NEW = (
    "                'You are a JSON-only candidate validation helper for integer answer selection.\\n'\n"
)

PLAN_PROMPT_START_OLD = "            'You are planner. Read the problem and output ONE short JSON only.\\n'\n"
PLAN_PROMPT_START_NEW = (
    "            'You are a candidate validation helper. Read the problem and output ONE short JSON only.\\n'\n"
)

SYSTEM_PRIORITIZE_LINE_OLD = (
    "                '- Prioritize custom_check with a short deterministic check_expr for candidate validation.\\n'\n"
)
SYSTEM_PRIORITIZE_LINE_NEW = (
    "                '- Prioritize custom_check with a short deterministic check_expr for candidate validation.\\n'\n"
    "                '- If no safe gain is clear, use none.\\n'\n"
    "                '- If a few explicit integers are natural, use candidate_list first.\\n'\n"
    "                '- If a short boolean check on x is reliable, use custom_check.\\n'\n"
    "                '- If the main risk is off-by-one around current candidates, use neighbor_expand.\\n'\n"
)

USER_PRIORITIZE_LINE_OLD = (
    "            '- Prioritize custom_check with a short deterministic check_expr.\\n'\n"
)
USER_PRIORITIZE_LINE_NEW = (
    "            '- Prioritize custom_check with a short deterministic check_expr.\\n'\n"
    "            '- If no safe gain is clear, use none.\\n'\n"
    "            '- If a few explicit integers are natural, use candidate_list first.\\n'\n"
    "            '- If a short boolean check on x is reliable, use custom_check.\\n'\n"
    "            '- If the main risk is off-by-one around current candidates, use neighbor_expand.\\n'\n"
)

PLAN_PROMPT_HINT_OLD = "            '- \"candidate_hint\": short string\\n'\n"
PLAN_PROMPT_CONS_OLD = "            '- \"constraints\": short string\\n'\n"

RETRY_PROMPT_OLD = (
    "            + '\\nJSON parse failed once. Retry exactly once with strict valid JSON only.'\n"
)
RETRY_PROMPT_NEW = (
    "            + '\\nJSON parse failed once. Retry exactly once with strict valid JSON only. "
    "Use priority: none > candidate_list > custom_check > neighbor_expand.'\n"
)

FINAL_STAGE1_OLD = """    _v17_extra = v17_run_planner_stage(
        run_solver_stage,
        problem_for_model,
        scored_answers,
        top_answer,
        heavy_candidate,
        final_candidate,
        budget,
    )
    _band = int(getattr(self.cfg, 'v17_sandbox_bruteforce_band', 0))
    _tmo = float(getattr(self.cfg, 'v17_sandbox_scan_timeout_sec', 10.0))
    if _band > 0:
        _v17_extra = list(_v17_extra) + v17_sandbox_band_scan(final_candidate, _v14d_cons, _band, _tmo)
"""

FINAL_STAGE1_NEW = """    _band = int(getattr(self.cfg, 'v17_sandbox_bruteforce_band', 0))
    _tmo = float(getattr(self.cfg, 'v17_sandbox_scan_timeout_sec', 10.0))
    _parallel_stage1 = bool(getattr(self.cfg, 'v17_stage1_light_parallel', False))
    _parallel_tmo = float(getattr(self.cfg, 'v17_stage1_parallel_timeout_sec', 16.0))
    _v17_stage1_planner_count = 0
    _v17_stage1_band_count = 0
    _v17_stage1_merged_count = 0
    if _parallel_stage1 and _band > 0:
        print(
            'V17 stage1 light parallel: '
            f'enabled=True | band={_band} | timeout={_parallel_tmo}'
        )
        try:
            import concurrent.futures as _cf

            with _cf.ThreadPoolExecutor(max_workers=2) as _tp:
                _f_planner = _tp.submit(
                    v17_run_planner_stage,
                    run_solver_stage,
                    problem_for_model,
                    scored_answers,
                    top_answer,
                    heavy_candidate,
                    final_candidate,
                    budget,
                )
                _f_band = _tp.submit(
                    v17_sandbox_band_scan,
                    final_candidate,
                    _v14d_cons,
                    _band,
                    _tmo,
                )
                _planner_extra = _f_planner.result(timeout=_parallel_tmo)
                _band_extra = _f_band.result(timeout=_parallel_tmo)
            _v17_extra = list(_planner_extra) + list(_band_extra)
            _v17_stage1_planner_count = len(_planner_extra)
            _v17_stage1_band_count = len(_band_extra)
            _v17_stage1_merged_count = len(_v17_extra)
            print(
                'V17 stage1 light parallel summary: '
                f'planner={len(_planner_extra)} | band={len(_band_extra)} | merged={len(_v17_extra)}'
            )
        except Exception as _exc:
            print(f'V17 stage1 light parallel fallback: {_exc}')
            _v17_extra = v17_run_planner_stage(
                run_solver_stage,
                problem_for_model,
                scored_answers,
                top_answer,
                heavy_candidate,
                final_candidate,
                budget,
            )
            _planner_only = list(_v17_extra)
            _band_only = v17_sandbox_band_scan(final_candidate, _v14d_cons, _band, _tmo)
            _v17_extra = _planner_only + _band_only
            _v17_stage1_planner_count = len(_planner_only)
            _v17_stage1_band_count = len(_band_only)
            _v17_stage1_merged_count = len(_v17_extra)
    else:
        _v17_extra = v17_run_planner_stage(
            run_solver_stage,
            problem_for_model,
            scored_answers,
            top_answer,
            heavy_candidate,
            final_candidate,
            budget,
        )
        if _band > 0:
            _planner_only = list(_v17_extra)
            _band_only = v17_sandbox_band_scan(final_candidate, _v14d_cons, _band, _tmo)
            _v17_extra = _planner_only + _band_only
            _v17_stage1_planner_count = len(_planner_only)
            _v17_stage1_band_count = len(_band_only)
            _v17_stage1_merged_count = len(_v17_extra)
        else:
            _v17_stage1_planner_count = len(_v17_extra)
            _v17_stage1_band_count = 0
            _v17_stage1_merged_count = len(_v17_extra)
    print(
        'V17 stage1 light parallel effect: '
        f'planner={_v17_stage1_planner_count} | '
        f'band={_v17_stage1_band_count} | '
        f'merged={_v17_stage1_merged_count}'
    )
"""

RUNTIME_SNAPSHOT_OLD = "    'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),\n"
RUNTIME_SNAPSHOT_NEW = """    'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),
    'v17_stage1_light_parallel': getattr(CFG, 'v17_stage1_light_parallel', None),
    'v17_stage1_parallel_timeout_sec': getattr(CFG, 'v17_stage1_parallel_timeout_sec', None),
"""


def _replace_once(src: str, old: str, new: str, label: str) -> str:
    if old not in src:
        raise SystemExit(f"{label}: anchor not found")
    return src.replace(old, new, 1)


def _patch_eval_harness_cell(src: str) -> str:
    src = v17cc._patch_eval_harness_cell(src)
    src = src.replace("Version17CC", "Version17DD")
    src = src.replace("_VERSION17CC", "_VERSION17DD")
    src = src.replace("_v17cc_tracking_group_for", "_v17dd_tracking_group_for")
    src = src.replace("version17cc_short_eval_outputs", "version17dd_short_eval_outputs")
    src = src.replace("version17CC-short-eval", "version17DD-short-eval")
    return src


def _patch_guard_for_short_eval(src: str) -> str:
    src = v17cc._patch_guard_for_short_eval(src)
    src = src.replace("V17CC short-eval", "V17DD short-eval")
    src = src.replace("'v17_stage1_light_parallel': getattr(CFG, 'v17_stage1_light_parallel', None),", "")
    src = src.replace(
        "'v17_stage1_parallel_timeout_sec': getattr(CFG, 'v17_stage1_parallel_timeout_sec', None),",
        "",
    )
    src = src.replace("'v16d_score_gap_escalation': getattr(CFG, 'v16d_score_gap_escalation', None),", "")
    src = src.replace(
        "'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),",
        """'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),
    'v17_stage1_light_parallel': getattr(CFG, 'v17_stage1_light_parallel', None),
    'v17_stage1_parallel_timeout_sec': getattr(CFG, 'v17_stage1_parallel_timeout_sec', None),
    'v16d_score_gap_escalation': getattr(CFG, 'v16d_score_gap_escalation', None),""",
    )
    return src


def _patch_solve_for_17dd(src: str) -> str:
    src = v17cc._patch_solve_for_17cc(src)
    src = _replace_once(src, CFG_STAGE1_OLD, CFG_STAGE1_NEW, "17DD stage1 cfg")
    src = _replace_once(src, PLANNER_SYSTEM_START_OLD, PLANNER_SYSTEM_START_NEW, "17DD planner system role")
    src = _replace_once(src, PLAN_PROMPT_START_OLD, PLAN_PROMPT_START_NEW, "17DD planner prompt role")
    src = _replace_once(src, SYSTEM_PRIORITIZE_LINE_OLD, SYSTEM_PRIORITIZE_LINE_NEW, "17DD system if-then")
    src = _replace_once(src, USER_PRIORITIZE_LINE_OLD, USER_PRIORITIZE_LINE_NEW, "17DD prompt if-then")
    src = src.replace(PLAN_PROMPT_HINT_OLD, "", 1)
    src = src.replace(PLAN_PROMPT_CONS_OLD, "", 1)
    src = _replace_once(src, RETRY_PROMPT_OLD, RETRY_PROMPT_NEW, "17DD retry reminder")
    src = _replace_once(src, FINAL_STAGE1_OLD, FINAL_STAGE1_NEW, "17DD stage1 light parallel block")
    if RUNTIME_SNAPSHOT_OLD in src:
        src = src.replace(RUNTIME_SNAPSHOT_OLD, RUNTIME_SNAPSHOT_NEW, 1)
    return src


def _write_short_eval(out_path: Path) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    patch = _patch_solve_for_17dd(patch)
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
        raise SystemExit("eval harness cell not found (17DD short-eval)")

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", "version17dd_short_eval_outputs")
    whole = whole.replace("version17cc_short_eval_outputs", "version17dd_short_eval_outputs")
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version17CC short evaluation run", "Version17DD short evaluation run")
    # eval ハーネス内の run_metadata は元ノートが _v16_runtime_snapshot 参照のままなので、
    # ガードセルと揃えて _v17_runtime_snapshot に統一する（17CC と同じ）。
    whole = whole.replace("_v16_runtime_snapshot", "_v17_runtime_snapshot")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_short_eval(OUT_EVL_17DD)
    print("OK")


if __name__ == "__main__":
    main()
