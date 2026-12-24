# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""IO patch: the editor toolbar's settings, remembered across Anki restarts.

svg-edit runs in Anki's off-the-record web profile, so its localStorage is empty
after a restart. The settings live in the Anki profile instead: add.py passes them to
the editor in the URL (`io_prefs`), and the editor reports each change with
pycmd("ioprefs:{...}") (editor.py). Per profile, not synced.
"""

import base64
import json

from aqt import mw

KEY = "imgocc_patch_prefs"
CMD = "ioprefs:"
# setting -> allowed values (None = any short string)
KNOWN = {
    "io_default_mode": ("mask", "blend", "color", "blur"),
    "io_cover_fill": None,
    "io_blur_frac": None,
    "io_obo_hide": ("all", "one"),
    "io_obo_red": ("current", "path"),
    "io_obo_color": None,
    "io_rnd_color": None,
    "io_rnd_after": ("open", "cover"),
    "io_edge_bg": ("on", "off"),
}


def _clean(d):
    out = {}
    for k, v in (d.items() if isinstance(d, dict) else ()):
        if k in KNOWN and isinstance(v, str) and len(v) <= 32 and (KNOWN[k] is None or v in KNOWN[k]):
            out[k] = v
    return out


def load():
    return _clean((mw.pm.profile or {}).get(KEY) or {})


def save(**changes):
    """Remember settings changed on the Python side (IOE's own window)."""
    save_command(CMD + json.dumps(changes))


def save_command(cmd):
    """Handle pycmd("ioprefs:{json}") from the editor; bad input is ignored."""
    try:
        new = _clean(json.loads(cmd[len(CMD):]))
    except ValueError:
        return
    if not new or mw.pm.profile is None:
        return
    prefs = load()
    prefs.update(new)
    mw.pm.profile[KEY] = prefs
    try:
        mw.pm.save()                    # now, not only when Anki closes cleanly
    except Exception as e:
        print("Image Occlusion settings not saved yet:", e)


def url_value(**extra):
    """The settings as one URL-safe query value."""
    raw = json.dumps(dict(load(), **extra)).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")
