# -*- coding: utf-8 -*-
"""version15 提出・eval ノートを version16 に複製し、final_auditor 文言を最小強化する。"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB15 = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version15.ipynb"
EVL15 = ROOT / "My_Notebook" / "44-50-let-me-over-cook-8de041-version15-eval.ipynb"
SUB16 = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version16.ipynb"
EVL16 = ROOT / "My_Notebook" / "44-50-let-me-over-cook-8de041-version16-eval.ipynb"

NEW_FINAL_AUDITOR_BLOCK = """CFG.final_auditor_system_prompt = (
    'You are a final answer auditor for a competition submission. You receive one proposed integer answer.\\n'
    'Your job is not to re-solve the whole problem, but to check the proposed answer with at most one short exact test '
    '(modular arithmetic, parity, bounds, inclusive/exclusive endpoints, double counting, necessary conditions, or a tiny brute force).\\n'
    'First restate in one line what quantity the problem asks for, then verify the proposed integer matches that target exactly.\\n'
    'If two nearby integers look equally plausible, focus on off-by-one: compare remainder/modulus wording and counting constraints before changing the answer.\\n\\n'
    'Return exactly one verdict token on its own line: ACCEPT, REJECT, or UNCERTAIN.\\n'
    'ACCEPT: the proposed answer is consistent with the problem; keep it.\\n'
    'REJECT: the proposed answer is decisively wrong; put exactly one corrected integer in \\\\boxed{}.\\n'
    'UNCERTAIN: you cannot justify changing the answer; keep the proposed answer.'
)

CFG.final_auditor_tool_prompt = (
    'Use Python only for a single targeted check that compares the proposed answer against a necessary condition '
    '(e.g. a modulus check, parity, a small finite case split, or a bound). Do not search the entire answer space.'
)

CFG.final_auditor_preference_prompt = (
    'Be brief. If the issue is not decisive with one short check, output UNCERTAIN and keep the proposed answer.'
)


"""

OLD_AUDIT_LINE = (
    "'Decide if this integer should be submitted. Use at most one short exact check.\\n\\n'"
)
NEW_AUDIT_LINE = (
    "'Decide if this integer should be submitted. Use at most one short exact check; if still unsure, keep it.\\n\\n'"
)


def patch_v15_to_v16_text(src: str) -> str:
    reps = [
        ("version15_eval_outputs", "version16_eval_outputs"),
        (
            "44-50-let-me-over-cook-8de041-version15-eval.ipynb",
            "44-50-let-me-over-cook-8de041-version16-eval.ipynb",
        ),
        (
            "44-50-let-me-over-cook-8de041-version15.ipynb",
            "44-50-let-me-over-cook-8de041-version16.ipynb",
        ),
        ("Version15 evaluation run", "Version16 evaluation run"),
        ("'V15 StageB: '", "'V16 StageB: '"),
        ("'\\nV15 final audit", "'\\nV16 final audit"),
        ("print('V15 runtime guard:", "print('V16 runtime guard:"),
        ("_v15_runtime_snapshot", "_v16_runtime_snapshot"),
        ("Version15 経路", "Version16 経路"),
        ("# Version15", "# Version16"),
        ("v15_need_final_audit", "v16_need_final_audit"),
        ("v15_apply_final_audit", "v16_apply_final_audit"),
        ("_version15_", "_version16_"),
        (
            "'source_notebook': '44-50-let-me-over-cook-8de041-version15-eval.ipynb'",
            "'source_notebook': '44-50-let-me-over-cook-8de041-version16-eval.ipynb'",
        ),
    ]
    for a, b in reps:
        src = src.replace(a, b)
    return src


def replace_final_auditor_cfg(src: str) -> str:
    """CFG.final_auditor_* 3 つをまとめて差し替え（セル原文から切り出して置換）。"""
    a = src.find("CFG.final_auditor_system_prompt = (")
    b = src.find("CFG.final_auditor_seed_offset", a)
    if a < 0 or b < 0:
        raise SystemExit("final_auditor cfg anchor not found")
    old = src[a:b]
    if "CFG.final_auditor_preference_prompt" not in old:
        raise SystemExit("unexpected final_auditor block")
    return src[:a] + NEW_FINAL_AUDITOR_BLOCK + src[b:]


def patch_audit_prompt_line(src: str) -> str:
    if OLD_AUDIT_LINE not in src:
        raise SystemExit("OLD_AUDIT_LINE not found")
    return src.replace(OLD_AUDIT_LINE, NEW_AUDIT_LINE, 1)


def patch_notebook(path: Path) -> None:
    nb = json.loads(path.read_text(encoding="utf-8"))
    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        if "_version15_" in src or "version15" in src or "_v15_" in src:
            src = patch_v15_to_v16_text(src)
        if "CFG.final_auditor_system_prompt" in src and "CFG.final_auditor_seed_offset" in src:
            src = replace_final_auditor_cfg(src)
            src = patch_audit_prompt_line(src)
        lines = src.splitlines(keepends=True)
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        cell["source"] = lines
    path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    if not SUB15.is_file() or not EVL15.is_file():
        raise SystemExit("source notebooks missing")
    shutil.copy2(SUB15, SUB16)
    shutil.copy2(EVL15, EVL16)
    patch_notebook(SUB16)
    patch_notebook(EVL16)
    print("OK", SUB16)
    print("OK", EVL16)


if __name__ == "__main__":
    main()
