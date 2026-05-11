# -*- coding: utf-8 -*-
import json
from pathlib import Path

from build_version16d_notebooks import (
    SUB_V16,
    _ensure_rescue_reviewer_seed_offset,
    _patch_solve_cell_d,
    _strip_solver_suffix,
)

nb = json.loads(Path(SUB_V16).read_text(encoding="utf-8"))
src = _ensure_rescue_reviewer_seed_offset(
    _patch_solve_cell_d(_strip_solver_suffix("".join(nb["cells"][16]["source"])))
)
i = src.find("High-confidence answer kept")
chunk = src[i - 15 : i + 40]
print("chunk repr:", repr(chunk))
print("ords after f quote:", [ord(c) for c in chunk[8:20]])
