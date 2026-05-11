# -*- coding: utf-8 -*-
"""Version18 short-eval 4 変種（A/B/C/D）を一括生成する。

方針:
- A: 17CC + Stage1 軽量並列のみ
- B: 17CC + planner helper / JSON 縮約のみ
- C: 17CC + candidate_list 加点抑制（N03976 ガード）
- D: 17CC + baseline 維持ガード（N00490 守り優先）
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import build_version17cc_short_eval_notebook as v17cc  # noqa: E402
import build_version17dd_short_eval_notebook as v17dd  # noqa: E402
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
OUT_EVL_18A = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version18A-short-eval.ipynb"
)
OUT_EVL_18B = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version18B-short-eval.ipynb"
)
OUT_EVL_18C = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version18C-short-eval.ipynb"
)
OUT_EVL_18D = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version18D-short-eval.ipynb"
)

C_SMALL_SINGLE_OLD = "            return 0.9 if x == vals[0] else 0.0\n"
C_SMALL_SINGLE_NEW = "            return 0.35 if x == vals[0] else 0.0\n"
C_SMALL_MULTI_OLD = "            return 0.55 if x in vals else 0.0\n"
C_SMALL_MULTI_NEW = "            return 0.15 if x in vals else 0.0\n"
C_B5_OLD = "            b5 = v17_small_candidate_bonus(x, planner_meta)\n"
C_B5_NEW = "            b5 = v17_small_candidate_bonus(x, planner_meta) if expr_supported else 0.0\n"

D_SORT_OLD = """        scored_rows.sort(key=lambda t: t[1], reverse=True)
        top_rows = scored_rows[:5]
"""
D_SORT_NEW = """        scored_rows.sort(key=lambda t: t[1], reverse=True)
        if ref_x is not None and best_x != ref_x:
            try:
                vote0 = int((scored_answers or [])[0].get('votes', 0)) if (scored_answers or []) else 0
                vote1 = int((scored_answers or [])[1].get('votes', 0)) if len(scored_answers or []) > 1 else 0
            except (TypeError, ValueError, AttributeError):
                vote0 = 0
                vote1 = 0
            vote_gap_for_lock = vote0 - vote1
            expr_allows_ref = (not expr_supported) or (ref_x in expr_supported)
            if vote0 >= 4 and vote_gap_for_lock >= 2 and expr_allows_ref:
                ref_row = next((r for r in scored_rows if r[0] == ref_x), None)
                if ref_row is not None and (best_s - ref_row[1]) < 1.25:
                    print(
                        'V18D baseline lock: '
                        f'keep={ref_x} | picked={best_x} | vote_gap={vote_gap_for_lock} | '
                        f'score_gap={best_s - ref_row[1]:.3f}'
                    )
                    best_x = ref_x
                    best_s = ref_row[1]
        top_rows = scored_rows[:5]
"""


def _replace_once(src: str, old: str, new: str, label: str) -> str:
    if old not in src:
        raise SystemExit(f"{label}: anchor not found")
    return src.replace(old, new, 1)


def _patch_eval_harness_variant(src: str, variant_label: str, output_subdir: str, notebook_stem: str) -> str:
    src = v17cc._patch_eval_harness_cell(src)
    src = src.replace("Version17CC", variant_label)
    src = src.replace("_VERSION17CC", "_" + variant_label.upper())
    src = src.replace("_v17cc_tracking_group_for", "_v" + variant_label.lower().replace("version", "") + "_tracking_group_for")
    src = src.replace("version17cc_short_eval_outputs", output_subdir)
    src = src.replace("version17CC-short-eval", notebook_stem)
    return src


def _patch_guard_variant(src: str, guard_label: str, include_stage1_fields: bool) -> str:
    if include_stage1_fields:
        src = v17dd._patch_guard_for_short_eval(src)
        src = src.replace("V17DD short-eval", guard_label)
    else:
        src = v17cc._patch_guard_for_short_eval(src)
        src = src.replace("V17CC short-eval", guard_label)
    return src


def _patch_solve_18a(src: str) -> str:
    src = v17cc._patch_solve_for_17cc(src)
    src = _replace_once(src, v17dd.CFG_STAGE1_OLD, v17dd.CFG_STAGE1_NEW, "18A stage1 cfg")
    src = _replace_once(src, v17dd.FINAL_STAGE1_OLD, v17dd.FINAL_STAGE1_NEW, "18A stage1 light parallel block")
    if v17dd.RUNTIME_SNAPSHOT_OLD in src:
        src = src.replace(v17dd.RUNTIME_SNAPSHOT_OLD, v17dd.RUNTIME_SNAPSHOT_NEW, 1)
    return src


def _patch_solve_18b(src: str) -> str:
    src = v17cc._patch_solve_for_17cc(src)
    src = _replace_once(src, v17dd.PLANNER_SYSTEM_START_OLD, v17dd.PLANNER_SYSTEM_START_NEW, "18B planner system role")
    src = _replace_once(src, v17dd.PLAN_PROMPT_START_OLD, v17dd.PLAN_PROMPT_START_NEW, "18B planner prompt role")
    src = _replace_once(src, v17dd.SYSTEM_PRIORITIZE_LINE_OLD, v17dd.SYSTEM_PRIORITIZE_LINE_NEW, "18B system if-then")
    src = _replace_once(src, v17dd.USER_PRIORITIZE_LINE_OLD, v17dd.USER_PRIORITIZE_LINE_NEW, "18B prompt if-then")
    src = src.replace(v17dd.PLAN_PROMPT_HINT_OLD, "", 1)
    src = src.replace(v17dd.PLAN_PROMPT_CONS_OLD, "", 1)
    src = _replace_once(src, v17dd.RETRY_PROMPT_OLD, v17dd.RETRY_PROMPT_NEW, "18B retry rule")
    return src


def _patch_solve_18c(src: str) -> str:
    src = v17cc._patch_solve_for_17cc(src)
    src = _replace_once(src, C_SMALL_SINGLE_OLD, C_SMALL_SINGLE_NEW, "18C small single candidate bonus")
    src = _replace_once(src, C_SMALL_MULTI_OLD, C_SMALL_MULTI_NEW, "18C small multi candidate bonus")
    src = _replace_once(src, C_B5_OLD, C_B5_NEW, "18C expr-gated candidate bonus")
    return src


def _patch_solve_18d(src: str) -> str:
    src = v17cc._patch_solve_for_17cc(src)
    src = _replace_once(src, D_SORT_OLD, D_SORT_NEW, "18D baseline lock insertion")
    return src


def _write_short_eval(
    out_path: Path,
    output_subdir: str,
    title: str,
    variant_label: str,
    guard_label: str,
    solve_patcher: Callable[[str], str],
    include_stage1_fields: bool = False,
) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    patch = solve_patcher(patch)
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_patch_guard_variant(_guard_cell_v17(), guard_label, include_stage1_fields)]

    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        if "EVAL_DATASET_ORDER = " not in src or "OUTPUT_ROOT = Path(" not in src:
            continue
        cell["source"] = [
            _patch_eval_harness_variant(
                src=src,
                variant_label=variant_label,
                output_subdir=output_subdir,
                notebook_stem=out_path.name.replace(".ipynb", ""),
            )
        ]
        break
    else:
        raise SystemExit(f"eval harness cell not found ({variant_label})")

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", output_subdir)
    whole = whole.replace("version17cc_short_eval_outputs", output_subdir)
    whole = whole.replace("version17dd_short_eval_outputs", output_subdir)
    whole = whole.replace("44-50-let-me-over-cook-8de041-version16-eval.ipynb", out_path.name)
    whole = whole.replace("44-50-let-me-over-cook-8de041-version17CC-short-eval.ipynb", out_path.name)
    whole = whole.replace("44-50-let-me-over-cook-8de041-version17DD-short-eval.ipynb", out_path.name)
    whole = whole.replace("Version16 evaluation run", title)
    whole = whole.replace("Version17CC short evaluation run", title)
    whole = whole.replace("Version17DD short evaluation run", title)
    whole = whole.replace("_v16_runtime_snapshot", "_v17_runtime_snapshot")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_short_eval(
        out_path=OUT_EVL_18A,
        output_subdir="version18a_short_eval_outputs",
        title="Version18A short evaluation run",
        variant_label="Version18A",
        guard_label="V18A short-eval",
        solve_patcher=_patch_solve_18a,
        include_stage1_fields=True,
    )
    _write_short_eval(
        out_path=OUT_EVL_18B,
        output_subdir="version18b_short_eval_outputs",
        title="Version18B short evaluation run",
        variant_label="Version18B",
        guard_label="V18B short-eval",
        solve_patcher=_patch_solve_18b,
        include_stage1_fields=False,
    )
    _write_short_eval(
        out_path=OUT_EVL_18C,
        output_subdir="version18c_short_eval_outputs",
        title="Version18C short evaluation run",
        variant_label="Version18C",
        guard_label="V18C short-eval",
        solve_patcher=_patch_solve_18c,
        include_stage1_fields=False,
    )
    _write_short_eval(
        out_path=OUT_EVL_18D,
        output_subdir="version18d_short_eval_outputs",
        title="Version18D short evaluation run",
        variant_label="Version18D",
        guard_label="V18D short-eval",
        solve_patcher=_patch_solve_18d,
        include_stage1_fields=False,
    )
    print("OK")


if __name__ == "__main__":
    main()
