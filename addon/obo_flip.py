# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""IO patch: One by One and Random cards open pre-flipped, in Preview as well as in review.

The card's front asks for the answer side itself (pycmd("ans"), like the AnKing text
one-by-one; see obo_template.py). Anki's reviewer obeys that, its Preview windows ignore
it, so this module answers it for them. Going BACK from a card's answer (left arrow)
shows its front once, otherwise the previous card could never be reached.
Imported by add.py, which registers the hooks once at start-up.
"""

import re

from aqt import gui_hooks
from aqt.browser.previewer import Previewer

_OBO_ID = re.compile(r"^[0-9a-f]+-(obo|rnd)-\d+$")
_last = (None, None)                   # (card id, kind) shown last in a Preview window


def is_obo(card):
    try:
        return any(_OBO_ID.match(f.strip()) for f in card.note().fields)
    except Exception:
        return False


def on_card_will_show(text, card, kind):
    global _last
    if not (kind.startswith("preview") or kind.startswith("clayout")):
        return text
    came_back = _last == (card.id, "previewAnswer")
    _last = (card.id, kind)
    if kind.endswith("Question") and is_obo(card):
        stay = came_back or kind.startswith("clayout")     # the template editor has no flip
        text = "<script>window.ioOboNoFlip = %s;</script>" % ("true" if stay else "false") + text
    return text


def on_js_message(handled, message, context):
    if message == "ans" and isinstance(context, Previewer) and context._state == "question":
        card = context.card()
        if card is not None and is_obo(card):
            context._state = "answer"
            context._last_render = 0            # no "quick succession" delay
            context.render_card()
            return (True, None)
    return handled


gui_hooks.card_will_show.append(on_card_will_show)
gui_hooks.webview_did_receive_js_message.append(on_js_message)
