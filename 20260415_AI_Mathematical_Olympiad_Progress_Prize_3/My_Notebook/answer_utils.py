# -*- coding: utf-8 -*-
"""
AIMO3 向け: 最終回答の整数抽出と簡易多数決。
private 2 回実行でのばらつき低減のための補助モジュール。
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, List, Optional


# 問題文で明示された剰余以外の暗黙 mod は不要（コンペ仕様）
_ANSWER_MIN = 0
_ANSWER_MAX = 99999

# 最後の「らしき」整数を拾う（過剰マッチを避けるため境界を単語/非数字で区切る）
_INT_TOKEN_PATTERN = re.compile(
    r"(?<![0-9])(-?\d{1,5})(?![0-9])"
)


def clamp_answer(value: int) -> int:
    """
    不正な整数を 0〜99999 に収める。
    業務エラー相当の入力はクランプし、呼び出し側でログを取る想定。
    """
    if value < _ANSWER_MIN:
        return _ANSWER_MIN
    if value > _ANSWER_MAX:
        return _ANSWER_MAX
    return value


def extract_last_integer_in_range(text: str) -> Optional[int]:
    """
    モデル出力テキストから、0〜99999 の範囲に入る最後の整数候補を 1 つ返す。
    見つからなければ None。
    """
    if text is None:
        return None
    if not isinstance(text, str):
        return None
    if not text.strip():
        return None

    candidates: List[int] = []
    for m in _INT_TOKEN_PATTERN.finditer(text):
        try:
            n = int(m.group(1))
        except ValueError:
            continue
        if _ANSWER_MIN <= n <= _ANSWER_MAX:
            candidates.append(n)
    if not candidates:
        return None
    return candidates[-1]


def majority_vote_int(answers: Iterable[Optional[int]]) -> int:
    """
    複数回サンプリングした整数候補の多数決。同票なら先に出現した値を優先。
    answers が空またはすべて None のときは 0 を返す（フォールバック）。
    """
    if answers is None:
        return 0

    filtered: List[int] = []
    for a in answers:
        if a is None:
            continue
        if not isinstance(a, int):
            continue
        filtered.append(clamp_answer(a))

    if not filtered:
        return 0

    counts = Counter(filtered)
    max_count = max(counts.values())
    # 出現順を保持したまま、max_count に達した最初の値を選ぶ
    for x in filtered:
        if counts[x] == max_count:
            return x
    return 0


def low_variance_sampling_defaults() -> dict:
    """
    分散を下げるためのデフォルト案（OpenAI 互換 API 想定キー）。
    実際のクライアントに合わせてマッピングすること。
    """
    return {
        "temperature": 0.0,
        "top_p": 1.0,
        "seed": 42,
    }
