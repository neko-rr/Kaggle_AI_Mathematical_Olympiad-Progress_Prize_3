# -*- coding: utf-8 -*-
"""元 Notebook から提出用 Notebook を生成する。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "My _submitted_notebook" / "44-50-let-me-over-cook-8de041_Version2.ipynb"
DST = ROOT / "My _submitted_notebook" / "AIMO3_submit_strategy_H100_20260330.ipynb"

HELPERS = """
# --- AIMO3 戦略: 回答整形（answer_utils 相当・提出用インライン） ---
_AMIN, _AMAX = 0, 99999
_INT_TOKEN_PATTERN = re.compile(r"(?<![0-9])(-?\d{1,5})(?![0-9])")


def _aimo_clamp_answer(value: int) -> int:
    if value < _AMIN:
        return _AMIN
    if value > _AMAX:
        return _AMAX
    return value


def _aimo_extract_last_int(text: str):
    if text is None or not isinstance(text, str) or not text.strip():
        return None
    candidates = []
    for m in _INT_TOKEN_PATTERN.finditer(text):
        try:
            n = int(m.group(1))
        except ValueError:
            continue
        if _AMIN <= n <= _AMAX:
            candidates.append(n)
    return candidates[-1] if candidates else None

"""

OLD_CFG_TAIL = "    temperature = 1.0\n    min_p = 0.02"
NEW_CFG_TAIL = (
    "    # 戦略: 分散低減（H100 主戦・attempts は据え置き）\n"
    "    temperature = 0.1\n"
    "    top_p = 1.0\n"
    "    min_p = 0.0"
)

OLD_SCAN_TAIL = (
    "            except ValueError:\n"
    "                pass\n"
    "    \n"
    "        return None\n"
    "    \n"
    "    def _compute_mean_entropy(self, logprobs_buffer: list) -> float:"
)

NEW_SCAN_TAIL = (
    "            except ValueError:\n"
    "                pass\n"
    "    \n"
    "        fallback = _aimo_extract_last_int(text)\n"
    "        if fallback is not None:\n"
    "            return fallback\n"
    "    \n"
    "        return None\n"
    "    \n"
    "    def _compute_mean_entropy(self, logprobs_buffer: list) -> float:"
)

OLD_COMPLETION = (
    "                stream = self.client.completions.create(\n"
    "                    model=self.cfg.served_model_name, \n"
    "                    temperature=self.cfg.temperature, \n"
    "                    logprobs=self.cfg.top_logprobs,"
)

NEW_COMPLETION = (
    "                stream = self.client.completions.create(\n"
    "                    model=self.cfg.served_model_name, \n"
    "                    temperature=self.cfg.temperature, \n"
    "                    top_p=self.cfg.top_p,\n"
    "                    logprobs=self.cfg.top_logprobs,"
)

OLD_PREDICT = (
    "def predict(id_: pl.DataFrame, question: pl.DataFrame, answer: Optional[pl.DataFrame] = None) -> pl.DataFrame:\n"
    "    \n"
    "    id_value = id_.item(0)\n"
    "    question_text = question.item(0)\n"
    "    \n"
    "    gc.disable()\n"
    "    \n"
    "    final_answer = solver.solve_problem(question_text)\n"
    "    \n"
    "    gc.enable()\n"
    "    gc.collect()\n"
    "    \n"
    "    return pl.DataFrame({'id': id_value, 'answer': final_answer})"
)

NEW_PREDICT = (
    "def predict(id_: pl.DataFrame, question: pl.DataFrame, answer: Optional[pl.DataFrame] = None) -> pl.DataFrame:\n"
    "    id_value = id_.item(0)\n"
    "    question_text = question.item(0)\n"
    "    gc.disable()\n"
    "    final_answer = 0\n"
    "    try:\n"
    "        final_answer = solver.solve_problem(question_text)\n"
    "    except Exception:\n"
    "        final_answer = 0\n"
    "    finally:\n"
    "        if not isinstance(final_answer, int):\n"
    "            final_answer = 0\n"
    "        final_answer = _aimo_clamp_answer(final_answer)\n"
    "    gc.enable()\n"
    "    gc.collect()\n"
    "    return pl.DataFrame({'id': id_value, 'answer': final_answer})"
)


def _new_select_answer_method() -> str:
    return (
        "    def _select_answer(self, detailed_results: list) -> int:\n"
        "        # 戦略: 最頻値を優先し、同票のみエントロピー重みでタイブレーク\n"
        "        entropy_sum = defaultdict(float)\n"
        "        vote_count = defaultdict(int)\n"
        "\n"
        "        for result in detailed_results:\n"
        "            answer = result['Answer']\n"
        "            entropy = result['Entropy']\n"
        "            if answer is not None:\n"
        "                vote_count[answer] += 1\n"
        "                entropy_sum[answer] += 1.0 / max(entropy, 1e-9)\n"
        "\n"
        "        if not vote_count:\n"
        "            print('\\nFinal Answer: 0\\n')\n"
        "            return 0\n"
        "\n"
        "        max_votes = max(vote_count.values())\n"
        "        candidates = [a for a, v in vote_count.items() if v == max_votes]\n"
        "        if len(candidates) == 1:\n"
        "            final_answer = candidates[0]\n"
        "        else:\n"
        "            final_answer = max(candidates, key=lambda a: entropy_sum[a])\n"
        "\n"
        "        rows = [\n"
        "            (a, vote_count[a], round(entropy_sum[a], 3))\n"
        "            for a in sorted(vote_count.keys(), key=lambda x: (-vote_count[x], -entropy_sum[x]))\n"
        "        ]\n"
        "        vote_dataframe = pd.DataFrame(rows, columns=['Answer', 'Votes', 'EntropyWeightSum'])\n"
        "        display(vote_dataframe)\n"
        "\n"
        "        print(f'\\nFinal Answer: {final_answer}\\n')\n"
        "        return int(final_answer)\n"
    )


def _replace_select_answer(s: str) -> str:
    start = s.find("    def _select_answer(self, detailed_results: list) -> int:")
    if start < 0:
        raise RuntimeError("_select_answer not found")
    end = s.find("\n    def solve_problem(self, problem: str) -> int:", start)
    if end < 0:
        raise RuntimeError("solve_problem not found after _select_answer")
    return s[:start] + _new_select_answer_method() + s[end + 1 :]


def _strip_outputs(nb: dict) -> None:
    for cell in nb.get("cells", []):
        cell["outputs"] = []
        cell["execution_count"] = None


def main() -> None:
    nb = json.loads(SRC.read_text(encoding="utf-8"))
    cells = nb["cells"]

    # インデックスは元 Notebook 固定（markdown 挿入前にパッチ）
    idx_imports = 7
    idx_cfg = 8
    idx_solver = 13
    idx_predict = 15

    s7 = "".join(cells[idx_imports].get("source", []))
    if "_aimo_clamp_answer" not in s7:
        s7 = s7.replace(
            "import kaggle_evaluation.aimo_3_inference_server",
            "import kaggle_evaluation.aimo_3_inference_server" + HELPERS,
            1,
        )
        cells[idx_imports]["source"] = [s7]

    s8 = "".join(cells[idx_cfg].get("source", []))
    if OLD_CFG_TAIL not in s8:
        raise RuntimeError("CFG tail not found")
    s8 = s8.replace(OLD_CFG_TAIL, NEW_CFG_TAIL, 1)
    cells[idx_cfg]["source"] = [s8]

    s13 = "".join(cells[idx_solver].get("source", []))
    if OLD_SCAN_TAIL not in s13:
        raise RuntimeError("scan tail not found")
    s13 = s13.replace(OLD_SCAN_TAIL, NEW_SCAN_TAIL, 1)
    if OLD_COMPLETION not in s13:
        raise RuntimeError("completions.create block not found")
    s13 = s13.replace(OLD_COMPLETION, NEW_COMPLETION, 1)
    s13 = _replace_select_answer(s13)
    cells[idx_solver]["source"] = [s13]

    s15 = "".join(cells[idx_predict].get("source", []))
    if OLD_PREDICT not in s15:
        raise RuntimeError("predict block not found")
    s15 = s15.replace(OLD_PREDICT, NEW_PREDICT, 1)
    cells[idx_predict]["source"] = [s15]

    md = {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# AIMO3 提出 Notebook（戦略反映版）\n",
            "\n",
            "- **Accelerator**: Kaggle で **H100** を選択すること（チーム主戦方針）。\n",
            "- 変更点: 低 `temperature`・`top_p`・回答の整数フォールバック抽出・**票の多数決優先**の集約・`predict` の try/except とクランプ。\n",
            "- ベース: `44-50-let-me-over-cook-8de041_Version2.ipynb`\n",
        ],
    }
    nb["cells"] = [md] + cells

    _strip_outputs(nb)
    DST.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", DST)


if __name__ == "__main__":
    main()
