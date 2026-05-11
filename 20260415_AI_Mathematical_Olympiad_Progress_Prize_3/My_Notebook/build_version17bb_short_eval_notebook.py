# -*- coding: utf-8 -*-
"""Version17BB: 短期ローカル検証専用 eval ノート（reference 全問 + 追跡 hard50 のみ）を生成する。

提出用の Version17 / 17B 本体は汚さず、診断用に `version17bb_short_eval_outputs` へログを出す。
planner ON/OFF は solve セル先頭の `CFG.v17_enable_planner` を手で切替可能（既定は OFF）。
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
    SUB_V16,
    EVL_V16,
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
OUT_EVL_17BB = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb"
)

# eval セル内で DATASET_ROWS 構築直後に挿入する hard50 絞り込み（reference は全行）
ANCHOR_BEFORE_TOTAL_EVAL = """    DATASET_ROWS[dataset_name] = rows

TOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())
"""

# hard50 追跡 id はビルダーにハードコード（変更時はここと再生成のみ）
HARD50_FILTER_BLOCK = """    DATASET_ROWS[dataset_name] = rows

# Version17BB short-eval: hard50 は追跡対象 id のみ（reference は全問のまま）
_VERSION17BB_HARD50_IDS = frozenset({
    'IMO081',
    'N00490',
    'N02457',
    '86e8e5',
    'dd7f5e',
    'N00559',
    'N03976',
})
_h50_rows = DATASET_ROWS.get('hard50')
if _h50_rows is not None:
    DATASET_ROWS['hard50'] = [
        r for r in _h50_rows if str(r.get('id', '')).strip() in _VERSION17BB_HARD50_IDS
    ]
    _ids_kept = sorted({str(r.get('id', '')).strip() for r in DATASET_ROWS['hard50']})
    print(
        'Version17BB short-eval: hard50 filtered to',
        len(DATASET_ROWS['hard50']),
        'rows | ids=',
        _ids_kept,
    )

TOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())
"""


def _patch_eval_harness_cell(src: str) -> str:
    if ANCHOR_BEFORE_TOTAL_EVAL not in src:
        raise SystemExit('anchor DATASET_ROWS / TOTAL_EVAL_PROBLEMS not found (17BB short-eval)')
    src = src.replace(ANCHOR_BEFORE_TOTAL_EVAL, HARD50_FILTER_BLOCK, 1)
    src = src.replace("=== Version16 evaluation run ===", "=== Version17BB short evaluation run ===", 1)
    src = src.replace(
        "'source_notebook': '44-50-let-me-over-cook-8de041-version16-eval.ipynb'",
        "'source_notebook': '44-50-let-me-over-cook-8de041-version17BB-short-eval.ipynb'",
        1,
    )
    return src


def _patch_solve_planner_default_off(src: str) -> str:
    """診断の既定は planner OFF（ON にしたい場合は True へ）。"""
    old = "CFG.v17_enable_planner = True\n"
    new = "CFG.v17_enable_planner = False  # 17BB 診断既定 OFF（ON に切替可）\n"
    if old not in src:
        raise SystemExit('CFG.v17_enable_planner = True anchor not found (17BB short-eval)')
    return src.replace(old, new, 1)


def _patch_guard_for_short_eval(src: str) -> str:
    """短縮セットでも solve/role は Version17 のまま。"""
    src = src.replace("V17 runtime guard:", "V17BB short-eval runtime guard:", 1)
    src = src.replace("V17 runtime guard passed.", "V17BB short-eval runtime guard passed.", 1)
    return src


def _write_short_eval(out_path: Path) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    patch = _patch_solve_planner_default_off(patch)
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
        raise SystemExit('eval harness cell not found (17BB short-eval)')

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", "version17bb_short_eval_outputs")
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version16 evaluation run", "Version17BB short evaluation run")
    whole = whole.replace("_v16_runtime_snapshot", "_v17_runtime_snapshot")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_short_eval(OUT_EVL_17BB)
    print("OK")


if __name__ == "__main__":
    main()
