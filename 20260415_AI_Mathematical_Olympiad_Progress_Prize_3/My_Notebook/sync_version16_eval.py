# -*- coding: utf-8 -*-
"""提出用 version16 セルを eval ノートへ同期し、ガード・出力パスを V16 用に差し替える。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB = next(ROOT.rglob("44-50-let-me-over-cook-8de041-version16.ipynb"))
EVL = ROOT / "My_Notebook" / "44-50-let-me-over-cook-8de041-version16-eval.ipynb"

GUARD_CELL = """solver = AIMO3Solver(CFG)

# Version16 経路で動いているかを評価前に確認する。
_v16_runtime_snapshot = {
    'solve_problem': getattr(AIMO3Solver.solve_problem, '__name__', None),
    'role_config': getattr(AIMO3Solver._get_role_config, '__name__', None),
    'verifier_dual_timeout': CFG.verifier_dual_timeout,
    'enable_parallel_verifier': CFG.enable_parallel_verifier,
    'select_answer_min_votes': CFG.select_answer_min_votes,
    'select_answer_min_answers': CFG.select_answer_min_answers,
    'final_auditor_turns': getattr(CFG, 'final_auditor_turns', None),
    'final_auditor_min_safe_left': getattr(CFG, 'final_auditor_min_safe_left', None),
}
print('V16 runtime guard:', _v16_runtime_snapshot)
assert _v16_runtime_snapshot['solve_problem'] == '_version16_solve_problem', _v16_runtime_snapshot
assert _v16_runtime_snapshot['role_config'] == '_version16_get_role_config', _v16_runtime_snapshot
assert _v16_runtime_snapshot['verifier_dual_timeout'] == 0.0, _v16_runtime_snapshot
assert _v16_runtime_snapshot['enable_parallel_verifier'] is False, _v16_runtime_snapshot
assert _v16_runtime_snapshot['select_answer_min_votes'] == 1, _v16_runtime_snapshot
assert _v16_runtime_snapshot['select_answer_min_answers'] == 1, _v16_runtime_snapshot
assert _v16_runtime_snapshot['final_auditor_turns'] == 14, _v16_runtime_snapshot
print('V16 runtime guard passed.')
"""


def main() -> None:
    sub_nb = json.loads(SUB.read_text(encoding="utf-8"))
    evl_nb = json.loads(EVL.read_text(encoding="utf-8"))

    patch = "".join(sub_nb["cells"][16]["source"])
    suffix = "\n\nsolver = AIMO3Solver(CFG)\n"
    if patch.endswith(suffix):
        patch = patch[: -len(suffix)]
    if not patch.endswith("\n"):
        patch += "\n"

    lines = patch.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    evl_nb["cells"][15]["source"] = lines

    evl_nb["cells"][16]["source"] = [GUARD_CELL]

    whole = json.dumps(evl_nb, ensure_ascii=False, indent=1)
    whole = whole.replace("version14d_eval_outputs", "version16_eval_outputs")
    whole = whole.replace(
        "44-50-let-me-over-cook-8de041-version14d-eval.ipynb",
        "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
    )
    whole = whole.replace("Version14D evaluation run", "Version16 evaluation run")
    whole = whole.replace("_v14d_runtime_snapshot", "_v16_runtime_snapshot")

    EVL.write_text(whole, encoding="utf-8")
    print("OK", EVL)


if __name__ == "__main__":
    main()
