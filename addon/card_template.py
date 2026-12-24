# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""Keeps the One by One / Random block in the Image Occlusion Enhanced card template.

The first time, the user's own template is saved to user_files/ before it is touched.
Everything outside the marked block is left alone; the block does nothing on other cards.
"""

import json
import os
import time

from aqt import mw

from . import obo_template as T
from .config import IO_MODEL_NAME

BACKUPS = os.path.join(os.path.dirname(__file__), "user_files")


def ensure():
    """Returns "missing", "ok" or "updated"."""
    model = mw.col.models.by_name(IO_MODEL_NAME)
    if not model:
        return "missing"
    todo = [t for t in model["tmpls"]
            if not (T.is_current(t["qfmt"]) and T.is_current(t["afmt"]))]
    if not todo:
        return "ok"
    os.makedirs(BACKUPS, exist_ok=True)
    name = "card_template_backup_%s.json" % time.strftime("%Y-%m-%d_%H%M%S")
    with open(os.path.join(BACKUPS, name), "w", encoding="utf-8") as f:
        json.dump([{k: t[k] for k in ("name", "qfmt", "afmt")} for t in model["tmpls"]], f, indent=1)
    for t in todo:
        t["qfmt"] = T.patch_front(t["qfmt"])
        t["afmt"] = T.patch_back(t["afmt"])
    mw.col.models.update_dict(model)
    return "updated"
