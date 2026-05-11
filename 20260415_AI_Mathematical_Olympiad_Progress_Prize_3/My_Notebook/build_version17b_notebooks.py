# -*- coding: utf-8 -*-
"""Version16 を 16D 化したうえで Version17B（planner OFF・v4 安定寄り・Python 優先）の提出・eval ノートを生成する。"""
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

ROOT = Path(__file__).resolve().parents[1]
OUT_SUB_17B = ROOT / "My _submitted_notebook" / "未提出" / "44-50-let-me-over-cook-8de041-version17B.ipynb"
OUT_EVL_17B = (
    ROOT
    / "My _submitted_notebook"
    / "検証用ノートブック"
    / "44-50-let-me-over-cook-8de041-version17b-eval.ipynb"
)

# 16D の直後に付与する CFG（本線 17B: planner OFF + v4 安定寄りサンプリングを明示）
CFG_V17_EXTRA = r"""CFG.v17_enable_planner = False
CFG.v17_planner_budget_ratio = 0.12
CFG.v17_planner_max_seconds = 26.0
CFG.v17_sandbox_bruteforce_band = 28
CFG.v17_sandbox_scan_timeout_sec = 10.0
CFG.v17_candidate_cap = 36
CFG.v17_neighbor_radius_default = 2
CFG.v17_planner_seed_offset = 4100
CFG.v17_planner_retry_limit = 1
CFG.v17_partial_scan_limit = 800
CFG.v17_full_scan_limit = 2400
CFG.v17_step_scan_limit = 1400
CFG.v17_candidate_list_limit = 120
CFG.v17_custom_expr_timeout_sec = 5.0
CFG.v17_pool_keep_limit = 320

# v4（temperature=0 帯）相当のサンプリング・早期停止（Config 既定と揃えるが上書きで固定）
CFG.temperature = 0
CFG.min_p = 0.02
CFG.attempts = 8
CFG.early_stop = 4

CFG.heavy_solver_system_prompt = (
    'You are a Python-first math search module.\n'
    'Do short reasoning, then output:\n'
    '1) ONE compact JSON plan for Python checks and local search\n'
    '2) ONE final integer in \\\\boxed{}.\n'
    'Focus on neighborhood search, constraint checks, and small brute force. '
    'Use concise output only.'
)

CFG.candidate_verifier_system_prompt = (
    'You are a Python-first candidate scorer.\n'
    'Do not do binary accept/reject first.\n'
    'Compare candidates by evidence (parity/mod/range/neighborhood consistency), '
    'then output concise score-oriented reasoning and one final integer in \\\\boxed{}.'
)

CFG.final_auditor_system_prompt = (
    'You are a Python-first final scorer.\n'
    'Avoid long prose. Prefer short checks and scoring signals.\n'
    'Return one concise scoring summary and one final integer in \\\\boxed{}.'
)


"""

ANCHOR_V16D_VARIANT = "CFG.v16d_role_prompt_variant = 'v16d_default'\n\n\n"

# get_role_config 内 solver の直後に planner 分岐を挿入（4 スペース版の if heavy_solver の直前）
ANCHOR_BEFORE_HEAVY_IN_GET_ROLE = """        }

    if role == 'heavy_solver':
"""

PLANNER_BRANCH = r"""        }

    if role == 'planner':
        return {
            'system_prompt': (
                'You are a JSON-only planning module for a math competition solver.\n'
                'Do NOT write a full solution or natural-language proof.\n'
                'Your ONLY job is to output ONE valid JSON object (no markdown fences) with keys:\n'
                '  "template": one of ["none","neighbor_expand","brute_local","step_scan","bounded_fullscan","candidate_list","custom_check"]\n'
                '  "radius": integer in [0,6]\n'
                '  "local_low": integer or null\n'
                '  "local_high": integer or null\n'
                '  "step": integer in [1,50] or null\n'
                '  "candidate_values": array of integers (short) or null\n'
                '  "check_expr": python boolean expression using variable x, or null\n'
                'Rules:\n'
                '- neighbor_expand: expand integer search around current candidates by +/- radius.\n'
                '- brute_local: partial scan in [local_low, local_high], small width only.\n'
                '- step_scan: partial scan in [local_low, local_high] by step.\n'
                '- bounded_fullscan: exhaustive scan in a bounded interval only.\n'
                '- candidate_list: directly pass candidate_values.\n'
                '- custom_check: apply check_expr on candidate_values (or fallback candidate pool).\n'
                '- none: no extra expansion.\n'
                'End your reply with ONLY the JSON object.'
            ),
            'tool_prompt': self.cfg.reviewer_tool_prompt,
            'preference_prompt': '',
            'turns': 6,
            'allow_python': False,
            'seed_offset': int(getattr(self.cfg, 'v17_planner_seed_offset', 4100)),
        }

    if role == 'heavy_solver':
"""

# 16D パッチ後は v16d_apply_narrow_final_audit の直後に screening_attempts が来る（return scored の直後ではない）
ANCHOR_BEFORE_SCREENING_ATTEMPTS = """        return current_pick, f'kept_{rv}'

    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)
"""

V17_HELPERS = r"""
    def v17_baseline_weight(x, scored_answers):
        for it in scored_answers or []:
            try:
                if int(it['answer']) == x:
                    return float(it['score']) + 0.15 * float(it['votes'])
            except (TypeError, ValueError, KeyError):
                continue
        return 0.02

    def v17_constraint_bonus(x, cons):
        b = 0.0
        p = cons.get('parity')
        if p == 'odd' and x % 2 == 1:
            b += 5.0
        elif p == 'even' and x % 2 == 0:
            b += 5.0
        sg = cons.get('sign')
        if sg == 'positive' and x > 0:
            b += 2.5
        elif sg == 'nonnegative' and x >= 0:
            b += 1.5
        m = cons.get('modulus')
        if m is not None:
            try:
                mi = int(m)
                if mi > 0:
                    b += 0.35
            except (TypeError, ValueError):
                pass
        return b

    def v17_mod_consistency_bonus(x, ref_x, cons):
        m = cons.get('modulus')
        if m is None or ref_x is None:
            return 0.0
        try:
            mi = int(m)
            rx = int(ref_x)
            if mi <= 0:
                return 0.0
            if (x % mi) == (rx % mi):
                return 2.0
        except (TypeError, ValueError):
            return 0.0
        return 0.0

    def v17_candidate_pool(scored_answers, top_a, heavy_a, final_a, cap, extra_ints=None):
        pool = []
        seen = set()
        extra_ints = extra_ints or []
        for x in extra_ints:
            try:
                xi = int(x)
            except (TypeError, ValueError):
                continue
            if 0 <= xi <= 99999 and xi not in seen:
                seen.add(xi)
                pool.append(xi)
        for item in (scored_answers or [])[: max(1, cap)]:
            try:
                x = int(item['answer'])
            except (TypeError, ValueError, KeyError):
                continue
            if 0 <= x <= 99999 and x not in seen:
                seen.add(x)
                pool.append(x)
        seeds = []
        for a in (top_a, heavy_a, final_a):
            if a is None:
                continue
            try:
                seeds.append(int(a))
            except (TypeError, ValueError):
                continue
        rad = int(getattr(self.cfg, 'v17_neighbor_radius_default', 2))
        for a in seeds:
            for d in range(-rad, rad + 1):
                y = a + d
                if 0 <= y <= 99999 and y not in seen:
                    seen.add(y)
                    pool.append(y)
            if len(pool) >= cap * 3:
                break
        keep_n = max(
            int(getattr(self.cfg, 'v17_pool_keep_limit', 320)),
            cap * 8,
            160,
        )
        return pool[:keep_n]

    def v17_parse_planner_extra(text, scored_answers, top_a, heavy_a, final_a):
        if not text or not getattr(self.cfg, 'v17_enable_planner', False):
            print('V17 planner parse skipped: empty text or disabled')
            return []
        blob = str(text).strip()
        try:
            i = blob.rfind('{')
            j = blob.rfind('}')
            if i < 0 or j <= i:
                print('V17 planner parse failed: json braces not found')
                return []
            import json as _json

            plan = _json.loads(blob[i : j + 1])
        except Exception as exc:
            print(f'V17 planner parse failed: {exc}')
            return []
        out = []
        tpl = str(plan.get('template') or 'none').lower()
        rad = int(plan.get('radius') or 0)
        lo = plan.get('local_low')
        hi = plan.get('local_high')
        st = plan.get('step')
        raw_vals = plan.get('candidate_values')
        expr = str(plan.get('check_expr') or '').strip()
        partial_lim = max(40, int(getattr(self.cfg, 'v17_partial_scan_limit', 800)))
        full_lim = max(120, int(getattr(self.cfg, 'v17_full_scan_limit', 2400)))
        step_lim = max(40, int(getattr(self.cfg, 'v17_step_scan_limit', 1400)))
        list_lim = max(16, int(getattr(self.cfg, 'v17_candidate_list_limit', 120)))
        expr_tmo = float(getattr(self.cfg, 'v17_custom_expr_timeout_sec', 5.0))
        print(
            'V17 planner json: '
            f'template={tpl} | radius={rad} | lo={lo} | hi={hi} | '
            f'step={st} | has_expr={bool(expr)}'
        )

        def _parse_vals(raw, lim):
            if raw is None:
                return []
            seq = raw if isinstance(raw, list) else [raw]
            vals = []
            for v in seq:
                try:
                    xi = int(v)
                except (TypeError, ValueError):
                    continue
                if 0 <= xi <= 99999:
                    vals.append(xi)
                if len(vals) >= lim:
                    break
            return vals

        def _sandbox_expr_filter(cands, check_expr, timeout_sec):
            if not cands or not check_expr:
                return []
            bad_tokens = (
                '__',
                'import',
                'open',
                'exec',
                'eval(',
                'os',
                'sys',
                'subprocess',
                'lambda',
                '[',
                ']',
                '{',
                '}',
                ';',
            )
            expr_l = str(check_expr).lower()
            if any(tok in expr_l for tok in bad_tokens):
                print('V17 custom_check rejected expression by safety filter')
                return []
            import json as _json

            cand_json = _json.dumps([int(x) for x in cands[:600]], ensure_ascii=True)
            expr_json = _json.dumps(str(check_expr)[:180], ensure_ascii=True)
            lines = [
                'import math',
                f'_cand = {cand_json}',
                f'_expr = {expr_json}',
                '_out = []',
                'for _x in _cand:',
                '    try:',
                '        _ok = bool(eval(_expr, {"__builtins__": {}}, {"x": int(_x), "math": math, "abs": abs}))',
                '    except Exception:',
                '        _ok = False',
                '    if _ok:',
                '        _out.append(int(_x))',
                'print("V17EXPR", repr(_out))',
            ]
            code = '\n'.join(lines) + '\n'
            sandbox = None
            try:
                sandbox = self.sandbox_pool.get(timeout=self.cfg.sandbox_timeout)
                res = sandbox.execute(code, timeout=float(timeout_sec))
                if isinstance(res, str) and res.startswith('[ERROR]'):
                    print(f'V17 custom_check sandbox error: {res[:180]}')
                    return []
                txt = str(res)
                idx = txt.find('V17EXPR')
                if idx < 0:
                    print('V17 custom_check parse failed: V17EXPR not found')
                    return []
                tail = txt[idx:].split('\n', 1)[0]
                import ast as _ast

                parts = tail.split(None, 1)
                if len(parts) < 2:
                    print('V17 custom_check parse failed: malformed output')
                    return []
                vals = _ast.literal_eval(parts[1].strip())
                if not isinstance(vals, list):
                    print('V17 custom_check parse failed: non-list output')
                    return []
                out2 = []
                seen2 = set()
                for v in vals:
                    try:
                        xi = int(v)
                    except (TypeError, ValueError):
                        continue
                    if 0 <= xi <= 99999 and xi not in seen2:
                        seen2.add(xi)
                        out2.append(xi)
                print(
                    'V17 custom_check summary: '
                    f'input={len(cands)} | passed={len(out2)} | timeout={timeout_sec}'
                )
                return out2
            except Exception:
                print('V17 custom_check skipped by sandbox exception')
                return []
            finally:
                if sandbox is not None:
                    try:
                        sandbox.reset()
                    except Exception:
                        pass
                    self.sandbox_pool.put(sandbox)

        base = []
        for a in (top_a, heavy_a, final_a):
            if a is not None:
                try:
                    base.append(int(a))
                except (TypeError, ValueError):
                    pass
        for it in (scored_answers or [])[:6]:
            try:
                base.append(int(it['answer']))
            except (TypeError, ValueError, KeyError):
                pass
        listed = _parse_vals(raw_vals, list_lim)
        out.extend(listed)
        if listed:
            print(f'V17 candidate_list accepted: {len(listed)} values')
        if tpl == 'candidate_list':
            pass
        elif tpl == 'brute_local' and lo is not None and hi is not None:
            try:
                a0 = max(0, int(lo))
                a1 = min(99999, int(hi))
                if a1 - a0 <= partial_lim:
                    for x in range(a0, a1 + 1):
                        out.append(x)
                    print(f'V17 brute_local scanned: [{a0},{a1}] width={a1-a0+1}')
                else:
                    print(f'V17 brute_local skipped by width limit: width={a1-a0+1} > {partial_lim}')
            except (TypeError, ValueError):
                pass
        elif tpl == 'bounded_fullscan' and lo is not None and hi is not None:
            try:
                a0 = max(0, int(lo))
                a1 = min(99999, int(hi))
                if a1 - a0 <= full_lim:
                    for x in range(a0, a1 + 1):
                        out.append(x)
                    print(f'V17 bounded_fullscan scanned: [{a0},{a1}] width={a1-a0+1}')
                else:
                    print(f'V17 bounded_fullscan skipped by width limit: width={a1-a0+1} > {full_lim}')
            except (TypeError, ValueError):
                pass
        elif tpl == 'step_scan' and lo is not None and hi is not None:
            try:
                a0 = max(0, int(lo))
                a1 = min(99999, int(hi))
                step = int(st) if st is not None else 2
                step = min(50, max(1, step))
                if a1 >= a0:
                    cnt = ((a1 - a0) // step) + 1
                    if cnt <= step_lim:
                        for x in range(a0, a1 + 1, step):
                            out.append(x)
                        print(f'V17 step_scan scanned: [{a0},{a1}] step={step} count={cnt}')
                    else:
                        print(f'V17 step_scan skipped by count limit: count={cnt} > {step_lim}')
            except (TypeError, ValueError):
                pass
        elif tpl == 'neighbor_expand' and rad > 0:
            rad = min(6, max(0, rad))
            seen = set()
            for a in base:
                for d in range(-rad, rad + 1):
                    x = a + d
                    if 0 <= x <= 99999 and x not in seen:
                        seen.add(x)
                        out.append(x)
            print(f'V17 neighbor_expand generated: seeds={len(base)} radius={rad} added={len(out)}')
        elif tpl == 'custom_check':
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
        seen_out = set()
        uniq = []
        for v in out:
            try:
                xi = int(v)
            except (TypeError, ValueError):
                continue
            if 0 <= xi <= 99999 and xi not in seen_out:
                seen_out.add(xi)
                uniq.append(xi)
        keep_lim = max(160, int(getattr(self.cfg, 'v17_candidate_cap', 36)) * 8)
        trimmed = uniq[:keep_lim]
        print(
            'V17 planner expansion summary: '
            f'template={tpl} | raw_candidates={len(out)} | unique={len(uniq)} | kept={len(trimmed)}'
        )
        return trimmed

    def v17_get_planner_text(stage_result):
        if not isinstance(stage_result, dict):
            return ''
        for key in ('FinalText', 'Answer'):
            val = stage_result.get(key)
            if val is None:
                continue
            txt = str(val).strip()
            if txt:
                return txt
        return ''

    def v17_run_planner_stage(run_solver_stage, problem_for_model, scored_answers, top_a, heavy_a, final_a, budget_left):
        if not getattr(self.cfg, 'v17_enable_planner', False):
            return []
        pb = min(
            float(getattr(self.cfg, 'v17_planner_max_seconds', 26.0)),
            max(0.0, float(budget_left) * float(getattr(self.cfg, 'v17_planner_budget_ratio', 0.12))),
        )
        if pb < 5.0:
            return []
        cand_preview = v17_candidate_pool(
            scored_answers, top_a, heavy_a, final_a, int(getattr(self.cfg, 'v17_candidate_cap', 14))
        )[:24]
        plan_prompt = (
            'You are planner. Read the problem and output ONE short JSON only.\n'
            'No markdown fence. No long prose.\n'
            'JSON keys:\n'
            '- "template": one of ["none","neighbor_expand","brute_local","step_scan","bounded_fullscan","candidate_list","custom_check"]\n'
            '- "radius": integer in [0,6]\n'
            '- "local_low": integer or null\n'
            '- "local_high": integer or null\n'
            '- "step": integer in [1,50] or null\n'
            '- "candidate_values": array of ints or null\n'
            '- "check_expr": python boolean expression using x, or null\n'
            '- "candidate_hint": short string\n'
            '- "constraints": short string\n'
            f'Candidate hints (optional): {cand_preview}\n\n'
            'Problem:\n'
            f'{problem_for_model[:12000]}\n'
        )
        retry_prompt = (
            plan_prompt
            + '\nJSON parse failed once. Retry exactly once with strict valid JSON only.'
        )
        try:
            retry_n = max(0, int(getattr(self.cfg, 'v17_planner_retry_limit', 1)))
            seeds = [4100] + [4101 + i for i in range(retry_n)]
            print(
                'V17 planner stage start: '
                f'budget={pb:.2f}s | retries={retry_n} | preview_candidates={len(cand_preview)}'
            )
            for idx, seed in enumerate(seeds):
                prompt = plan_prompt if idx == 0 else retry_prompt
                print(f'V17 planner try {idx + 1}/{len(seeds)} seed={seed}')
                pr, _ = run_solver_stage([seed], pb, 1, role='planner', custom_problem=prompt)
                if not pr:
                    print('V17 planner try produced no result')
                    continue
                raw = v17_get_planner_text(pr[0])
                if raw:
                    snippet = str(raw).replace('\n', ' ')[:260]
                    print(f'V17 planner raw snippet: {snippet}')
                else:
                    print('V17 planner raw text empty')
                extra = v17_parse_planner_extra(raw, scored_answers, top_a, heavy_a, final_a)
                if extra:
                    print(f'V17 planner accepted candidates: {len(extra)}')
                    return extra
            # JSON を取れない場合は、単純な LLM 回答を保険候補として 1 回だけ取得
            print('V17 planner fallback: JSON unavailable, trying simple solver once')
            simple_prompt = (
                f'Problem:\n{problem_for_model[:12000]}\n\n'
                'Return only one best final integer answer in \\\\boxed{}.'
            )
            sr, _ = run_solver_stage([4199], min(12.0, max(6.0, pb)), 1, role='solver', custom_problem=simple_prompt)
            if sr and sr[0].get('Answer') is not None:
                try:
                    sv = int(sr[0].get('Answer'))
                    print(f'V17 planner fallback accepted simple answer: {sv}')
                    return [sv]
                except (TypeError, ValueError):
                    return []
            print('V17 planner fallback failed: no simple answer')
            return []
        except Exception as exc:
            print(f'V17 planner skipped: {exc}')
            return []

    def v17_pick_best(scored_answers, top_a, heavy_a, final_a, cons, log_tag, extra_ints=None):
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

    def v17_sandbox_band_scan(final_pick, cons, band, timeout_sec):
        if band <= 0 or final_pick is None:
            return []
        try:
            cx = int(final_pick)
        except (TypeError, ValueError):
            return []
        lo = max(0, cx - band)
        hi = min(99999, cx + band)
        lines = [f'_lo,_hi = {lo},{hi}', '_out = []']
        lines.append('for _x in range(_lo, _hi + 1):')
        lines.append('    _ok = True')
        p = cons.get('parity')
        if p == 'odd':
            lines.append('    if _x % 2 == 0: _ok = False')
        elif p == 'even':
            lines.append('    if _x % 2 == 1: _ok = False')
        sg = cons.get('sign')
        if sg == 'positive':
            lines.append('    if _x <= 0: _ok = False')
        elif sg == 'nonnegative':
            lines.append('    if _x < 0: _ok = False')
        m = cons.get('modulus')
        if m is not None:
            try:
                mi = int(m)
                if mi > 0:
                    lines.append(f'    if (_x % {mi}) != ({cx} % {mi}): _ok = False')
            except (TypeError, ValueError):
                pass
        lines.append('    if _ok:')
        lines.append('        _out.append(_x)')
        lines.append('print("V17SCAN", repr(_out))')
        code = '\n'.join(lines) + '\n'
        sandbox = None
        try:
            sandbox = self.sandbox_pool.get(timeout=self.cfg.sandbox_timeout)
            out = sandbox.execute(code, timeout=float(timeout_sec))
            if isinstance(out, str) and out.startswith('[ERROR]'):
                print(f'V17 sandbox scan error: {out[:200]}')
                return []
            txt = str(out)
            idx = txt.find('V17SCAN')
            if idx < 0:
                return []
            tail = txt[idx:].split('\n', 1)[0]
            import ast as _ast

            parts = tail.split(None, 1)
            if len(parts) < 2:
                return []
            try:
                lst = _ast.literal_eval(parts[1].strip())
            except (SyntaxError, ValueError, TypeError):
                return []
            if not isinstance(lst, list):
                return []
            out = []
            for v in lst:
                try:
                    xi = int(v)
                except (TypeError, ValueError):
                    continue
                if 0 <= xi <= 99999:
                    out.append(xi)
            kept = out[:200]
            print(
                'V17 sandbox band summary: '
                f'center={cx} | band={band} | raw={len(out)} | kept={len(kept)} | timeout={timeout_sec}'
            )
            return kept
        except Exception as exc:
            print(f'V17 sandbox band scan skipped: {exc}')
            return []
        finally:
            if sandbox is not None:
                try:
                    sandbox.reset()
                except Exception:
                    pass
                self.sandbox_pool.put(sandbox)

"""

TOP_NONE_OLD = """    if top_answer is None:
        print('\\nResult: 0\\n')
        return finalize_answer(0)

"""

TOP_NONE_NEW = """    if top_answer is None:
        print(
            '\\nV17 zero fallback triggered: '
            'baseline candidate pool is empty (top_answer=None). '
            'Returning safety answer 0.\\n'
        )
        return finalize_answer(0)

"""

HIGH_CONF_OLD = """    if high_confidence:
        print(f'\\nHigh-confidence answer kept: {top_answer}\\n')
        print(
            'V16d heavy gate: '
            'triggered=False | gate_reason=high_confidence | skipped_reason=high_confidence | '
            f'top_votes={top_votes} | vote_margin={vote_margin} | candidate_count={candidate_count} | '
            f'score_gap_ratio={score_gap_ratio:.3f} | python_error_flag={python_error_flag} | '
            f'safe_time_left_at_gate={safe_time_left:.2f} | budget_at_gate={budget:.2f} | '
            f'heavy_budget_sec=0.00 | role_prompt_variant={_pv}'
        )
        print(
            'V16d observability: '
            'heavy_planned=False | heavy_executed=False | heavy_candidate_present=False | '
            'verifier_invoked=False | verifier_switched=False | offbyone_meta=skipped | narrow_audit=False'
        )
        return finalize_answer(top_answer)

"""

HIGH_CONF_NEW = r"""    if high_confidence:
        print(f'\nHigh-confidence baseline: {top_answer} (V17 python scoring applied)\n')
        print(
            'V16d heavy gate: '
            'triggered=False | gate_reason=high_confidence | skipped_reason=high_confidence | '
            f'top_votes={top_votes} | vote_margin={vote_margin} | candidate_count={candidate_count} | '
            f'score_gap_ratio={score_gap_ratio:.3f} | python_error_flag={python_error_flag} | '
            f'safe_time_left_at_gate={safe_time_left:.2f} | budget_at_gate={budget:.2f} | '
            f'heavy_budget_sec=0.00 | role_prompt_variant={_pv}'
        )
        print(
            'V16d observability: '
            'heavy_planned=False | heavy_executed=False | heavy_candidate_present=False | '
            'verifier_invoked=False | verifier_switched=False | offbyone_meta=skipped | narrow_audit=False'
        )
        _v17_ex_hc = v17_run_planner_stage(
            run_solver_stage, problem_for_model, scored_answers, top_answer, None, top_answer, budget
        )
        _v17_hi = v17_pick_best(
            scored_answers, top_answer, None, top_answer, _v14d_cons, 'high_confidence', extra_ints=_v17_ex_hc
        )
        if _v17_hi is not None:
            return finalize_answer(_v17_hi)
        return finalize_answer(top_answer)

"""

FINAL_TAIL_OLD = """    if final_candidate == 0 and top_answer is not None:
        print(f'\\nSelect-answer fallback after zero: {top_answer}\\n')
        final_candidate = top_answer

    if final_candidate is None:
        final_candidate = top_answer

    print(f'\\nFinal Answer: {final_candidate}\\n')
    return finalize_answer(final_candidate)

"""

FINAL_TAIL_NEW = r"""    if final_candidate == 0 and top_answer is not None:
        print(f'\nSelect-answer fallback after zero: {top_answer}\n')
        final_candidate = top_answer

    if final_candidate is None:
        final_candidate = top_answer

    _v17_extra = v17_run_planner_stage(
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
    _v17_out = v17_pick_best(
        scored_answers,
        top_answer,
        heavy_candidate,
        final_candidate,
        _v14d_cons,
        'pre_submit_merge',
        extra_ints=_v17_extra,
    )
    if _v17_out is not None:
        final_candidate = _v17_out

    print(f'\nFinal Answer: {final_candidate}\n')
    return finalize_answer(final_candidate)

"""

PROC_INIT_OLD = """        final_answer = None
        candidate_answer = None
        final_channel_seen = False
        review_verdict = None
        
        logprobs_buffer = []
"""

PROC_INIT_NEW = """        final_answer = None
        candidate_answer = None
        final_channel_seen = False
        review_verdict = None
        final_text = ''
        
        logprobs_buffer = []
"""

PROC_FINAL_TEXT_OLD = """                    answer_text = last_message.content[0].text
                    final_answer = self._scan_for_answer(answer_text)
"""

PROC_FINAL_TEXT_NEW = """                    answer_text = last_message.content[0].text
                    final_text = answer_text
                    final_answer = self._scan_for_answer(answer_text)
"""

PROC_RETURN_OLD = """            'Entropy': mean_entropy,
            'Answer': final_answer,
            'ReviewVerdict': review_verdict,
"""

PROC_RETURN_NEW = """            'Entropy': mean_entropy,
            'Answer': final_answer,
            'FinalText': final_text,
            'ReviewVerdict': review_verdict,
"""


def _patch_v17_on_16d_fixed(src: str) -> str:
    if ANCHOR_V16D_VARIANT not in src:
        raise SystemExit("anchor CFG.v16d_role_prompt_variant not found (V17)")
    src = src.replace(ANCHOR_V16D_VARIANT, ANCHOR_V16D_VARIANT + CFG_V17_EXTRA, 1)

    if ANCHOR_BEFORE_HEAVY_IN_GET_ROLE not in src:
        raise SystemExit("anchor before heavy_solver in get_role_config not found (V17)")
    src = src.replace(ANCHOR_BEFORE_HEAVY_IN_GET_ROLE, PLANNER_BRANCH, 1)

    if ANCHOR_BEFORE_SCREENING_ATTEMPTS not in src:
        raise SystemExit("anchor before screening_attempts not found (V17)")
    src = src.replace(
        ANCHOR_BEFORE_SCREENING_ATTEMPTS,
        "        return current_pick, f'kept_{rv}'\n" + V17_HELPERS + "    screening_attempts = 2 if forced_light_mode else min(self.cfg.attempts, 8)\n",
        1,
    )

    if HIGH_CONF_OLD not in src:
        raise SystemExit("high_confidence block not found (V17)")
    src = src.replace(HIGH_CONF_OLD, HIGH_CONF_NEW, 1)

    if TOP_NONE_OLD not in src:
        raise SystemExit("top none block not found (V17)")
    src = src.replace(TOP_NONE_OLD, TOP_NONE_NEW, 1)

    if FINAL_TAIL_OLD not in src:
        raise SystemExit("final tail block not found (V17)")
    src = src.replace(FINAL_TAIL_OLD, FINAL_TAIL_NEW, 1)

    src = src.replace("def _version16d_get_role_config", "def _version17_get_role_config", 1)
    src = src.replace(
        "AIMO3Solver._get_role_config = _version16d_get_role_config",
        "AIMO3Solver._get_role_config = _version17_get_role_config",
        1,
    )
    src = src.replace("def _version16d_solve_problem", "def _version17_solve_problem", 1)
    src = src.replace(
        "AIMO3Solver.solve_problem = _version16d_solve_problem",
        "AIMO3Solver.solve_problem = _version17_solve_problem",
        1,
    )
    return src


def _patch_process_attempt_for_planner_text(src: str) -> str:
    out = src
    if PROC_INIT_OLD not in out:
        raise SystemExit("process attempt init block not found (V17)")
    out = out.replace(PROC_INIT_OLD, PROC_INIT_NEW, 1)

    if PROC_FINAL_TEXT_OLD not in out:
        raise SystemExit("process attempt final text block not found (V17)")
    out = out.replace(PROC_FINAL_TEXT_OLD, PROC_FINAL_TEXT_NEW, 1)

    if PROC_RETURN_OLD not in out:
        raise SystemExit("process attempt return block not found (V17)")
    out = out.replace(PROC_RETURN_OLD, PROC_RETURN_NEW, 1)
    return out


def _patch_process_attempt_cell(nb: dict) -> None:
    for cell in nb.get("cells", []):
        src = "".join(cell.get("source", []))
        if "def _process_attempt(" not in src:
            continue
        patched = _patch_process_attempt_for_planner_text(src)
        cell["source"] = [patched]
        return
    raise SystemExit("process attempt cell not found (V17)")


def _guard_cell_v17b() -> str:
    return """solver = AIMO3Solver(CFG)

# Version17B 経路で動いているかを評価前に確認する（planner OFF + v4 安定寄り）。
_v17_runtime_snapshot = {
    'solve_problem': getattr(AIMO3Solver.solve_problem, '__name__', None),
    'role_config': getattr(AIMO3Solver._get_role_config, '__name__', None),
    'v17_enable_planner': getattr(CFG, 'v17_enable_planner', None),
    'v17_sandbox_bruteforce_band': getattr(CFG, 'v17_sandbox_bruteforce_band', None),
    'temperature': getattr(CFG, 'temperature', None),
    'min_p': getattr(CFG, 'min_p', None),
    'attempts': getattr(CFG, 'attempts', None),
    'early_stop': getattr(CFG, 'early_stop', None),
    'v16d_score_gap_escalation': getattr(CFG, 'v16d_score_gap_escalation', None),
}
print('V17B runtime guard:', _v17_runtime_snapshot)
assert _v17_runtime_snapshot['solve_problem'] == '_version17_solve_problem', _v17_runtime_snapshot
assert _v17_runtime_snapshot['role_config'] == '_version17_get_role_config', _v17_runtime_snapshot
assert _v17_runtime_snapshot['v17_enable_planner'] is False, _v17_runtime_snapshot
print('V17B runtime guard passed.')
"""


def _write_submit(out_path: Path) -> None:
    nb = json.loads(SUB_V16.read_text(encoding="utf-8"))
    _patch_process_attempt_cell(nb)
    src = "".join(nb["cells"][CELL_IDX_SUB]["source"])
    new_src = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(_strip_solver_suffix(src))))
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
    patch = _ensure_rescue_reviewer_seed_offset(_patch_v17_on_16d_fixed(_patch_solve_cell_d(patch)))
    if not patch.endswith("\n"):
        patch += "\n"
    nb["cells"][CELL_IDX_EVL_SOLVE]["source"] = [patch]
    nb["cells"][CELL_IDX_EVL_GUARD]["source"] = [_guard_cell_v17b()]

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
    _write_submit(OUT_SUB_17B)
    _write_eval(OUT_EVL_17B, "version17b_eval_outputs", "Version17B evaluation run")
    print("OK")


if __name__ == "__main__":
    main()
