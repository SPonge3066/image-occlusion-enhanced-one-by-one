# Image Occlusion Remastered: changes from the original

This is a modified version of Image Occlusion Enhanced v1.4.0 by Aristotelis P. (Glutanimate),
which builds on Image Occlusion 2.0 by Tiago Barroso and Simple Picture Occlusion by Steve AW.
It is unofficial. The original authors did not make, review or endorse these changes, so please
do not send them problems with this version.

Original: https://github.com/glutanimate/image-occlusion-enhanced
Changes made in 2026. License: GNU AGPLv3 with the original's additional terms (LICENSE.txt).

Changed
- add.py, editor.py, ngen.py: One by One and Random cards, paths, blurred masks, saved toolbar settings
- main.py, options.py, dialogs.py, _version.py: start-up, one new option, credits, version
- svg-edit/editor: svg-editor.html, svg-editor.js, history.js, extensions/ext-eyedropper.js:
  Mask / Chameleon / Color / Blur boxes (called "blend" in the code), path row, two-row toolbar, zoom at the pointer, undo fix
  for rotated shapes

Added
- card_template.py, obo_template.py, obo_flip.py, io_prefs.py, edge_background.py, edgebg.js,
  original_guard.py

Versions
- 1.0.1: renamed to Image Occlusion Remastered
- 1.0.0: first release
