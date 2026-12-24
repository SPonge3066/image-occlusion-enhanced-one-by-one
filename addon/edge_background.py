# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""Paints the card background with the average color of the picture's edges.

Only on Image Occlusion Enhanced cards, and only while the option is on
(Image Occlusion options, "Match the card background to the picture").
"""

import os

from . import io_prefs
from .config import IO_MODEL_NAME

with open(os.path.join(os.path.dirname(__file__), "edgebg.js"), encoding="utf-8") as _f:
    _SCRIPT = "<script>" + _f.read() + "</script>"


def is_on():
    return io_prefs.load().get("io_edge_bg", "on") == "on"


def on_card_will_show(text, card, kind):
    if card.note_type()["name"] != IO_MODEL_NAME or not is_on():
        return text
    return text + _SCRIPT
