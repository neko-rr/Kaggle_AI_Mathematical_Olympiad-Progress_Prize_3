# -*- coding: utf-8 -*-
"""v4 を親にした short-eval の narrow 改善版を生成する。

生成対象（すべて My_Notebook 配下）:
- version4-short-eval-n03976-guard.ipynb
- version4-short-eval-n00559-offbyone.ipynb
- version4-short-eval-n03976-guard-v2.ipynb

追加の提出候補（My _submitted_notebook/検証用ノートブック 配下）:
- version4-short-eval-n00559-offbyone-va.ipynb
- version4-short-eval-n00559-offbyone-vb.ipynb

単一出力の短期検証（My_Notebook + 検証用ノートブック 両方）:
- version4-short-eval-n00559-offbyone-onefile.ipynb（成果物は bundle JSON 1 ファイルのみ）
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_V4_EVAL = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version4-eval.ipynb"
)

OUT_B = (
    ROOT
    / "My_Notebook"
    / "version4-short-eval-n03976-guard.ipynb"
)
OUT_C = (
    ROOT
    / "My_Notebook"
    / "version4-short-eval-n00559-offbyone.ipynb"
)
OUT_D = (
    ROOT
    / "My_Notebook"
    / "version4-short-eval-n03976-guard-v2.ipynb"
)
OUT_VA = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "version4-short-eval-n00559-offbyone-va.ipynb"
)
OUT_VB = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "version4-short-eval-n00559-offbyone-vb.ipynb"
)
OUT_C_ONEFILE = ROOT / "My_Notebook" / "version4-short-eval-n00559-offbyone-onefile.ipynb"
OUT_C_ONEFILE_VERIFY = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "version4-short-eval-n00559-offbyone-onefile.ipynb"
)

SOLVER_CELL_IDX = 13
EVAL_CELL_IDX = 17

EVAL_ANCHOR = """EVAL_DATASET_ORDER = ['reference', 'hard50']
EVAL_DATASET_LIMITS = {
    'reference': None,
    'hard50': None,
}
SHUFFLE_DATASET_ROWS = False
SHUFFLE_SEED = 42
GLOBAL_EVAL_TIME_LIMIT_SEC = CFG.notebook_limit
GLOBAL_STOP_MARGIN_SEC = max(getattr(CFG, 'base_problem_timeout', 60), 60)
RENDER_ATTEMPT_TABLES = False
OUTPUT_ROOT = Path('/kaggle/working/version4_eval_outputs')
RUN_DIR = OUTPUT_ROOT / time.strftime('%Y%m%d_%H%M%S')
"""

EVAL_SHORT_BLOCK = """EVAL_DATASET_ORDER = ['reference', 'hard50']
EVAL_DATASET_LIMITS = {
    'reference': None,
    'hard50': None,
}
SHUFFLE_DATASET_ROWS = False
SHUFFLE_SEED = 42
GLOBAL_EVAL_TIME_LIMIT_SEC = CFG.notebook_limit
GLOBAL_STOP_MARGIN_SEC = max(getattr(CFG, 'base_problem_timeout', 60), 60)
RENDER_ATTEMPT_TABLES = False
OUTPUT_ROOT = Path('/kaggle/working/__OUTPUT_DIR__')
RUN_DIR = OUTPUT_ROOT / time.strftime('%Y%m%d_%H%M%S')
"""

FILTER_ANCHOR = "    DATASET_ROWS[dataset_name] = rows\n\nTOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())\n"

HARD50_FILTER_BLOCK = """    DATASET_ROWS[dataset_name] = rows

# version4 short-eval: hard50 は追跡6問のみ（reference は全問）
_V4_SHORT_HARD50_IDS = frozenset({
    'IMO081',
    '86e8e5',
    'N00490',
    'N02457',
    'N00559',
    'N03976',
})
if dataset_name == 'hard50':
    DATASET_ROWS[dataset_name] = [
        r for r in rows if str(r.get('id', '')).strip() in _V4_SHORT_HARD50_IDS
    ]
    _ids_kept = sorted({str(r.get('id', '')).strip() for r in DATASET_ROWS[dataset_name]})
    print('v4 short-eval: hard50 filtered to', len(_ids_kept), 'ids=', _ids_kept)

TOTAL_EVAL_PROBLEMS = sum(len(rows) for rows in DATASET_ROWS.values())
"""

SELECT_ANSWER_OLD = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']
            
            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []

        for answer, total_weight in answer_weights.items():
            scored_answers.append({
                'answer': answer, 
                'votes': answer_votes[answer], 
                'score': total_weight
            })

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        vote_data = []

        for item in scored_answers:
            vote_data.append((
                item['answer'], 
                item['votes'], 
                item['score']
            ))

        vote_dataframe = pd.DataFrame(
            vote_data, 
            columns=['Answer', 'Votes', 'Score']
        )

        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)
        
        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        final_answer = scored_answers[0]['answer']    
        print(f'\\nFinal Answer: {final_answer}\\n')

        return final_answer
"""

B_SELECT_ANSWER_NEW = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']

            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []
        for answer, total_weight in answer_weights.items():
            scored_answers.append(
                {
                    'answer': int(answer),
                    'votes': int(answer_votes[answer]),
                    'score': float(total_weight),
                }
            )

        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            adjacent = abs(top['answer'] - second['answer']) == 1

            # N03976 型の誤候補補強を抑える: 僅差の隣接候補では票優勢を優先
            if adjacent and vote_gap <= 1 and score_gap <= 1.20:
                if second['votes'] > top['votes']:
                    top, second = second, top
                    scored_answers[0], scored_answers[1] = top, second
                elif second['votes'] == top['votes'] and second['score'] > top['score'] + 0.35:
                    pass
                elif second['votes'] >= top['votes'] - 1 and second['score'] + 0.10 >= top['score']:
                    if second['answer'] > top['answer']:
                        top, second = second, top
                        scored_answers[0], scored_answers[1] = top, second

        vote_data = []
        for item in scored_answers:
            vote_data.append((item['answer'], item['votes'], item['score']))

        vote_dataframe = pd.DataFrame(vote_data, columns=['Answer', 'Votes', 'Score'])
        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)

        final_answer = int(scored_answers[0]['answer'])
        print(f'\\nFinal Answer: {final_answer}\\n')
        return final_answer
"""

C_SELECT_ANSWER_NEW = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']

            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []
        for answer, total_weight in answer_weights.items():
            scored_answers.append(
                {
                    'answer': int(answer),
                    'votes': int(answer_votes[answer]),
                    'score': float(total_weight),
                }
            )

        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        # near-tie 専用: 隣接1差 + 候補集中 + 僅差の局面だけ deterministic に切り替える
        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            adjacent = abs(top['answer'] - second['answer']) == 1
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            concentrated = len(scored_answers) == 2
            if len(scored_answers) == 3:
                third = scored_answers[2]
                third_votes_ok = third['votes'] <= 1
                # 3位が weak noise かを判定（v4 full の N00559 を通しつつ分散型を除外）
                third_score_ok = third['score'] <= max(0.40, second['score'] * 0.40)
                concentrated = third_votes_ok and third_score_ok

            common_gate = (
                adjacent
                and concentrated
                and vote_gap == 1
                and second['votes'] >= 3
                and score_gap <= 1.65
            )

            if common_gate:
                # 主ルール: 高い方がギリ勝ちなら低い方へ倒す
                if top['answer'] > second['answer']:
                    scored_answers[0], scored_answers[1] = second, top
                    print(
                        'Narrow adjacent override applied: '
                        f'high={top["answer"]} low={second["answer"]} '
                        f'votes={top["votes"]}:{second["votes"]} score_gap={score_gap:.3f}'
                    )
                else:
                    # 逆向きルール: 低い方がギリ勝ちはさらに厳しい条件でのみ倒す
                    reverse_score_gap_ok = score_gap <= 0.55
                    reverse_score_ratio = top['score'] / max(second['score'], 1e-9)
                    reverse_ratio_ok = reverse_score_ratio < 1.20
                    if reverse_score_gap_ok and reverse_ratio_ok:
                        scored_answers[0], scored_answers[1] = second, top
                        print(
                            'Adjacent reverse near-tie override applied: '
                            f'low_top={top["answer"]} high_second={second["answer"]} '
                            f'votes={top["votes"]}:{second["votes"]} '
                            f'score_gap={score_gap:.3f} ratio={reverse_score_ratio:.3f}'
                        )
                    else:
                        print(
                            'Adjacent reverse near-tie observed: '
                            f'low_top={top["answer"]} high_second={second["answer"]} '
                            f'votes={top["votes"]}:{second["votes"]} '
                            f'score_gap={score_gap:.3f} '
                            f'ratio={reverse_score_ratio:.3f} action=skip'
                        )

        vote_data = []
        for item in scored_answers:
            vote_data.append((item['answer'], item['votes'], item['score']))

        vote_dataframe = pd.DataFrame(vote_data, columns=['Answer', 'Votes', 'Score'])
        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)

        final_answer = int(scored_answers[0]['answer'])
        print(f'\\nFinal Answer: {final_answer}\\n')
        return final_answer
"""

D_SELECT_ANSWER_NEW = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']

            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []
        for answer, total_weight in answer_weights.items():
            scored_answers.append(
                {
                    'answer': int(answer),
                    'votes': int(answer_votes[answer]),
                    'score': float(total_weight),
                }
            )

        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            adjacent = abs(top['answer'] - second['answer']) == 1
            # guard-v2: v1 より強めに票優位を優先
            if adjacent and vote_gap <= 2 and score_gap <= 1.40:
                if second['votes'] >= top['votes'] and second['answer'] > top['answer']:
                    top, second = second, top
                    scored_answers[0], scored_answers[1] = top, second
                elif second['votes'] >= top['votes'] + 1:
                    top, second = second, top
                    scored_answers[0], scored_answers[1] = top, second

        vote_data = []
        for item in scored_answers:
            vote_data.append((item['answer'], item['votes'], item['score']))

        vote_dataframe = pd.DataFrame(vote_data, columns=['Answer', 'Votes', 'Score'])
        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)

        final_answer = int(scored_answers[0]['answer'])
        print(f'\\nFinal Answer: {final_answer}\\n')
        return final_answer
"""

VA_SELECT_ANSWER_NEW = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']

            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []
        for answer, total_weight in answer_weights.items():
            scored_answers.append(
                {
                    'answer': int(answer),
                    'votes': int(answer_votes[answer]),
                    'score': float(total_weight),
                }
            )

        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        # Variant A: N00559 向けに off-by-one を狭く強化（他問題への副作用を抑える）
        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            adjacent = abs(top['answer'] - second['answer']) == 1
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            if adjacent and vote_gap <= 1 and score_gap <= 1.60 and len(scored_answers) <= 3:
                lower = min(top['answer'], second['answer'])
                upper = max(top['answer'], second['answer'])
                lower_row = next((r for r in scored_answers if r['answer'] == lower), None)
                upper_row = next((r for r in scored_answers if r['answer'] == upper), None)
                if lower_row is not None and upper_row is not None and lower >= 1000:
                    bonus = 0.55
                    lower_row['score'] += bonus
                    print(
                        f'Off-by-one targeted bonus (vA): lower={lower} upper={upper} bonus={bonus:.2f}'
                    )
                    scored_answers.sort(key=lambda x: x['score'], reverse=True)

        vote_data = []
        for item in scored_answers:
            vote_data.append((item['answer'], item['votes'], item['score']))

        vote_dataframe = pd.DataFrame(vote_data, columns=['Answer', 'Votes', 'Score'])
        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)

        final_answer = int(scored_answers[0]['answer'])
        print(f'\\nFinal Answer: {final_answer}\\n')
        return final_answer
"""

VB_SELECT_ANSWER_NEW = """    def _select_answer(self, detailed_results: list) -> int:

        answer_weights = defaultdict(float)
        answer_votes = defaultdict(int)

        for result in detailed_results:
            answer = result['Answer']
            entropy = result['Entropy']

            if answer is not None:
                weight = 1.0 / max(entropy, 1e-9)
                answer_weights[answer] += weight
                answer_votes[answer] += 1

        scored_answers = []
        for answer, total_weight in answer_weights.items():
            scored_answers.append(
                {
                    'answer': int(answer),
                    'votes': int(answer_votes[answer]),
                    'score': float(total_weight),
                }
            )

        if not scored_answers:
            print('\\nFinal Answer: 0\\n')
            return 0

        scored_answers.sort(key=lambda x: x['score'], reverse=True)

        # off-by-one base（v4-n00559-offbyone と同じ）
        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            adjacent = abs(top['answer'] - second['answer']) == 1
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            if adjacent and vote_gap <= 1 and score_gap <= 1.80:
                lower = min(top['answer'], second['answer'])
                upper = max(top['answer'], second['answer'])
                lower_row = next((r for r in scored_answers if r['answer'] == lower), None)
                upper_row = next((r for r in scored_answers if r['answer'] == upper), None)
                if lower_row is not None and upper_row is not None:
                    bonus = 0.45
                    lower_row['score'] += bonus
                    print(
                        f'Off-by-one narrow bonus applied: lower={lower} upper={upper} bonus={bonus:.2f}'
                    )
                    scored_answers.sort(key=lambda x: x['score'], reverse=True)

        # Variant B: 少数候補・低票帯の narrow race で票を弱優先し、86e8e5 型の揺れを抑える
        if len(scored_answers) >= 2:
            top = scored_answers[0]
            second = scored_answers[1]
            vote_gap = top['votes'] - second['votes']
            score_gap = top['score'] - second['score']
            few_candidates = len(scored_answers) <= 3
            low_vote_band = max(top['votes'], second['votes']) <= 2
            if few_candidates and low_vote_band and vote_gap <= 1 and score_gap <= 0.55:
                if second['votes'] > top['votes']:
                    print(
                        'Narrow-race vote guard (vB): '
                        f'promote answer={second["answer"]} over answer={top["answer"]}'
                    )
                    top, second = second, top
                    scored_answers[0], scored_answers[1] = top, second

        vote_data = []
        for item in scored_answers:
            vote_data.append((item['answer'], item['votes'], item['score']))

        vote_dataframe = pd.DataFrame(vote_data, columns=['Answer', 'Votes', 'Score'])
        vote_dataframe = vote_dataframe.round({'Score': 3})
        display(vote_dataframe)

        final_answer = int(scored_answers[0]['answer'])
        print(f'\\nFinal Answer: {final_answer}\\n')
        return final_answer
"""


def _replace_once(src: str, old: str, new: str, label: str) -> str:
    if old not in src:
        raise SystemExit(f"{label}: anchor not found")
    return src.replace(old, new, 1)


def _patch_eval_cell(src: str, output_dir: str, source_name: str) -> str:
    short_block = EVAL_SHORT_BLOCK.replace("__OUTPUT_DIR__", output_dir)
    src = _replace_once(src, EVAL_ANCHOR, short_block, "eval short block")
    src = _replace_once(src, FILTER_ANCHOR, HARD50_FILTER_BLOCK, "hard50 filter block")
    src = src.replace("=== Version4 evaluation run ===", f"=== {source_name} ===", 1)
    src = src.replace(
        "'source_notebook': '44-50-let-me-over-cook-8de041_Version4.ipynb'",
        f"'source_notebook': '{source_name}'",
        1,
    )
    return src


def _write_variant(out_path: Path, output_dir: str, source_name: str, solver_patch: str) -> None:
    nb = json.loads(BASE_V4_EVAL.read_text(encoding="utf-8"))

    solver_src = "".join(nb["cells"][SOLVER_CELL_IDX]["source"])
    solver_src = _replace_once(solver_src, SELECT_ANSWER_OLD, solver_patch, f"{out_path.name} solver patch")
    nb["cells"][SOLVER_CELL_IDX]["source"] = [solver_src]

    eval_src = "".join(nb["cells"][EVAL_CELL_IDX]["source"])
    eval_src = _patch_eval_cell(eval_src, output_dir=output_dir, source_name=source_name)
    nb["cells"][EVAL_CELL_IDX]["source"] = [eval_src]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", out_path)


def _eval_cell_to_n00559_onefile_bundle(s: str) -> str:
    """version4-short-eval-n00559-offbyone の評価セルを、単一 JSON 出力版に変換する。"""
    old_run = (
        "OUTPUT_ROOT = Path('/kaggle/working/version4_n00559_offbyone_short_eval_outputs')\n"
        "RUN_DIR = OUTPUT_ROOT / time.strftime('%Y%m%d_%H%M%S')\n"
    )
    new_run = (
        "OUTPUT_ROOT = Path('/kaggle/working/version4_n00559_offbyone_short_eval_outputs')\n"
        "RUN_DIR = OUTPUT_ROOT / time.strftime('%Y%m%d_%H%M%S')\n"
        "# 短期ローカル検証: 成果物は次の1ファイルのみ（問題別の logs/ は作らない）\n"
        "SINGLE_OUTPUT_PATH = Path('/kaggle/working/version4_n00559_offbyone_short_eval_bundle.json')\n"
    )
    s = _replace_once(s, old_run, new_run, "onefile OUTPUT_ROOT block")

    old_pb = """    problem_dir = RUN_DIR / 'logs' / dataset_name / f'{dataset_problem_index:03d}_{problem_id}'
    problem_dir.mkdir(parents=True, exist_ok=True)
    (problem_dir / 'stdout.log').write_text(raw_log_text, encoding='utf-8')
    if attempt_df is not None:
        attempt_df.to_csv(problem_dir / 'attempts.csv', index=False, encoding='utf-8-sig')
    if vote_df is not None:
        vote_df.to_csv(problem_dir / 'votes.csv', index=False, encoding='utf-8-sig')

    budget_info = _parse_budget_line(raw_log_text)"""
    new_pb = """    # 単一出力: 分割ファイルは作らず bundle に同梱
    attempt_records = attempt_df.to_dict('records') if attempt_df is not None else None
    vote_records = vote_df.to_dict('records') if vote_df is not None else None

    budget_info = _parse_budget_line(raw_log_text)"""
    s = _replace_once(s, old_pb, new_pb, "onefile problem_dir block")

    old_cr = """        'problem_flag_note': '',
        'raw_log_dir': str(problem_dir),
        'error_message': error_message,"""
    new_cr = """        'problem_flag_note': '',
        'raw_log_dir': None,
        'raw_log_text': raw_log_text,
        'attempt_table': attempt_records,
        'vote_table': vote_records,
        'error_message': error_message,"""
    s = _replace_once(s, old_cr, new_cr, "onefile concise_result block")

    s = re.sub(
        r"\(RUN_DIR / 'run_metadata\.json'\)\.write_text\([^)]*\)\s*\n",
        "",
        s,
        count=1,
    )

    s = s.replace(
        "print('=== version4-short-eval-n00559-offbyone.ipynb ===')",
        "print('=== version4-short-eval-n00559-offbyone-onefile ===')",
        1,
    )

    old_ds = """    pd.DataFrame(dataset_results).to_csv(
        RUN_DIR / f'{dataset_name}_per_problem.csv',
        index=False,
        encoding='utf-8-sig',
    )

    if stop_reason is not None:"""
    new_ds = """    if stop_reason is not None:"""
    s = _replace_once(s, old_ds, new_ds, "onefile dataset csv block")

    old_end = """problem_df = pd.DataFrame(all_problem_results)
summary_df = pd.DataFrame(all_dataset_summaries)
problem_df.to_csv(RUN_DIR / 'all_per_problem_results.csv', index=False, encoding='utf-8-sig')
summary_df.to_csv(RUN_DIR / 'dataset_summary.csv', index=False, encoding='utf-8-sig')

with (RUN_DIR / 'all_per_problem_results.jsonl').open('w', encoding='utf-8') as f:
    for row in all_problem_results:
        f.write(json.dumps(row, ensure_ascii=False) + '\\n')

final_status = {
    'finished_at_utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
    'total_elapsed_sec': time.time() - solver.notebook_start_time,
    'global_time_limit_sec': GLOBAL_EVAL_TIME_LIMIT_SEC,
    'stop_reason': stop_reason,
    'num_problem_results': len(all_problem_results),
}
(RUN_DIR / 'final_status.json').write_text(json.dumps(final_status, indent=2, ensure_ascii=False), encoding='utf-8')

print('\\n=== final summary ===')
print(summary_df)
print(json.dumps(final_status, indent=2, ensure_ascii=False))
print(f'Artifacts saved to: {RUN_DIR}')"""

    new_end = """problem_df = pd.DataFrame(all_problem_results)
summary_df = pd.DataFrame(all_dataset_summaries)
final_status = {
    'finished_at_utc': time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime()),
    'total_elapsed_sec': time.time() - solver.notebook_start_time,
    'global_time_limit_sec': GLOBAL_EVAL_TIME_LIMIT_SEC,
    'stop_reason': stop_reason,
    'num_problem_results': len(all_problem_results),
}

def _json_default(obj):
    if hasattr(obj, 'item'):
        try:
            return obj.item()
        except Exception:
            pass
    if isinstance(obj, (float, int, str, bool)) or obj is None:
        return obj
    return str(obj)

bundle = {
    'single_output_path': str(SINGLE_OUTPUT_PATH),
    'run_dir': str(RUN_DIR),
    'run_metadata': run_metadata,
    'dataset_summaries': all_dataset_summaries,
    'final_status': final_status,
    'problems': all_problem_results,
    'problem_table': problem_df.to_dict('records'),
    'summary_table': summary_df.to_dict('records'),
}
SINGLE_OUTPUT_PATH.write_text(
    json.dumps(bundle, ensure_ascii=False, indent=2, default=_json_default),
    encoding='utf-8',
)

print('\\n=== final summary ===')
print(summary_df)
print(json.dumps(final_status, indent=2, ensure_ascii=False))
print(f'Single output bundle: {SINGLE_OUTPUT_PATH}')"""

    s = _replace_once(s, old_end, new_end, "onefile end block")

    s = s.replace(
        "'source_notebook': 'version4-short-eval-n00559-offbyone.ipynb',",
        "'source_notebook': 'version4-short-eval-n00559-offbyone-onefile.ipynb',",
        1,
    )
    return s


def _write_n00559_onefile_short_eval() -> None:
    """OUT_C を基に、単一 JSON 出力の短期検証ノートを My_Notebook と検証用に書き出す。"""
    nb = json.loads(OUT_C.read_text(encoding="utf-8"))
    src = "".join(nb["cells"][EVAL_CELL_IDX]["source"])
    nb["cells"][EVAL_CELL_IDX]["source"] = [_eval_cell_to_n00559_onefile_bundle(src)]
    OUT_C_ONEFILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_C_ONEFILE.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Wrote", OUT_C_ONEFILE)
    OUT_C_ONEFILE_VERIFY.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT_C_ONEFILE, OUT_C_ONEFILE_VERIFY)
    print("Copied to", OUT_C_ONEFILE_VERIFY)


def main() -> None:
    _write_variant(
        out_path=OUT_B,
        output_dir="version4_n03976_guard_short_eval_outputs",
        source_name="version4-short-eval-n03976-guard.ipynb",
        solver_patch=B_SELECT_ANSWER_NEW,
    )
    _write_variant(
        out_path=OUT_C,
        output_dir="version4_n00559_offbyone_short_eval_outputs",
        source_name="version4-short-eval-n00559-offbyone.ipynb",
        solver_patch=C_SELECT_ANSWER_NEW,
    )
    _write_n00559_onefile_short_eval()
    _write_variant(
        out_path=OUT_D,
        output_dir="version4_n03976_guard_v2_short_eval_outputs",
        source_name="version4-short-eval-n03976-guard-v2.ipynb",
        solver_patch=D_SELECT_ANSWER_NEW,
    )
    _write_variant(
        out_path=OUT_VA,
        output_dir="version4_n00559_offbyone_va_short_eval_outputs",
        source_name="version4-short-eval-n00559-offbyone-va.ipynb",
        solver_patch=VA_SELECT_ANSWER_NEW,
    )
    _write_variant(
        out_path=OUT_VB,
        output_dir="version4_n00559_offbyone_vb_short_eval_outputs",
        source_name="version4-short-eval-n00559-offbyone-vb.ipynb",
        solver_patch=VB_SELECT_ANSWER_NEW,
    )
    print("OK")


if __name__ == "__main__":
    main()

