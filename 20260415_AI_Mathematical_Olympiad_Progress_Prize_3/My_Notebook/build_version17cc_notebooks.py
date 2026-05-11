# -*- coding: utf-8 -*-
"""Version16 を 16D 化したうえで Version17CC（safe planner + 17CC スコア補助）の提出・eval ノートを生成する。

short-eval 専用の `build_version17cc_short_eval_notebook.py` と同じ 17CC 本体パッチを、提出用 solve セルにも適用する。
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
    _patch_process_attempt_cell,
    _patch_v17_on_16d_fixed,
)
from build_version17cc_short_eval_notebook import _patch_solve_for_17cc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT_SUB_17CC = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version17CC.ipynb"
OUT_EVL_17CC = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version17cc-eval.ipynb"
)


def _guard_cell_v17cc() -> str:
    return """solver = AIMO3Solver(CFG)

# Version17CC 経路で動いているかを評価前に確認する。
_v17_runtime_snapshot = {
    'solve_problem': getattr(AIMO3Solver.solve_problem, '__name__', None),
    'role_config': getattr(AIMO3Solver._get_role_config, '__name__', None),
    'v17_enable_planner': getattr(CFG, 'v17_enable_planner', None),
    'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),
    'v16d_score_gap_escalation': getattr(CFG, 'v16d_score_gap_escalation', None),
}
print('V17CC runtime guard:', _v17_runtime_snapshot)
assert _v17_runtime_snapshot['solve_problem'] == '_version17_solve_problem', _v17_runtime_snapshot
assert _v17_runtime_snapshot['role_config'] == '_version17_get_role_config', _v17_runtime_snapshot
assert _v17_runtime_snapshot['v17_enable_planner'] is True, _v17_runtime_snapshot
print('V17CC runtime guard passed.')
"""


def _write_submit(out_path: Path) -> None:
    nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    src = "".join(nb["cells"][CELL_IDX_SUB]["source"])
    new_src = _patch_solve_for_17cc(
        _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(_strip_solver_suffix(src))))
    )
    new_src = new_src.rstrip() + "\n\nsolver = AIMO3Solver(CFG)\n"
    nb["cells"][CELL_IDX_SUB]["source"] = [new_src]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", out_path)


def _write_eval(out_path: Path, output_subdir: str, title: str) -> None:
    nb = json.loads(EVL_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    sub_nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    patch = _strip_solver_suffix("".join(sub_nb["cells"][CELL_IDX_SUB]["source"]))
    patch = _patch_solve_for_17cc(
        _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    )
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_guard_cell_v17cc()]

    whole = json.dumps(nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version16_eval_outputs", output_subdir)
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        out_path.name,
    )
    whole = whole.replace("Version16 evaluation run", title)
    whole = whole.replace("_v16_runtime_snapshot", "_v17_runtime_snapshot")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(whole, encoding="utf-8")
    print("Wrote", out_path)


def main() -> None:
    _write_submit(OUT_SUB_17CC)
    _write_eval(OUT_EVL_17CC, "version17cc_eval_outputs", "Version17CC evaluation run")
    print("OK")


if __name__ == "__main__":
    main()
