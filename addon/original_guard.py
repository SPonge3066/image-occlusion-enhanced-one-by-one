# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""This add-on and the original Image Occlusion Enhanced cannot run together: same
button, shortcut and note type. While the original is on, this one stays idle and asks."""

from aqt import mw

ORIGINAL = "1374772155"


def original_is_on():
    am = mw.addonManager
    return ORIGINAL in am.allAddons() and am.isEnabled(ORIGINAL)


def ask_once():
    from aqt import gui_hooks
    from aqt.utils import askUser, showInfo

    gui_hooks.profile_did_open.remove(ask_once)
    if not original_is_on():
        return
    if askUser(
        "Glutanimate's original Image Occlusion Enhanced is also turned on. "
        "The two use the same button and note type, so only one can run.\n\n"
        "Turn the original off and use this version instead? "
        "Your cards stay as they are, and you can switch back any time in Tools > Add-ons.",
        title="Image Occlusion Enhanced (with One-by-one)",
    ):
        mw.addonManager.toggleEnabled(ORIGINAL, enable=False)
        showInfo("Done. Please restart Anki.", title="Image Occlusion Enhanced (with One-by-one)")
