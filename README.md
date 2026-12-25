# Image Occlusion Remastered

Install from [AnkiWeb](https://ankiweb.net/shared/info/568126393): in Anki, Tools → Add-ons → Get Add-ons, then paste `568126393`.

**This add-on is built on [Image Occlusion Enhanced](https://ankiweb.net/shared/info/1374772155) by Glutanimate.** The editor, the note type and most of the code are his work, which itself grew out of Image Occlusion 2.0 by Tiago Barroso and Simple Picture Occlusion by Steve AW. This is a separate, unofficial version with new features added. Glutanimate didn't make it and doesn't support it, so please don't send him bug reports about it. If you find it useful, please [support his work](https://www.patreon.com/glutanimate).

It does everything the original does, with these additions.

**New**

- **Chameleon Boxes** take on the color of the picture around them, and keep matching as you move them.
- **One by One** puts every label on a single card and asks them in order.
- **Paths** let you choose that order, or make several cards from one picture.
- **Random** asks the labels in a new order every time.
- **Blur** hides a label by blurring it instead of covering it.
- **Matching card background** takes its color from the edges of the picture.

**Improved**

- **Eyedropper:** now picks a color straight from the picture. Before, it could only copy the style of one shape to another.
- **Toolbar:** each kind of box has its own button, and the tools stay in two fixed rows instead of shifting around. Your settings are remembered the next time you open Anki.
- **Zoom:** pinching is smooth and stays centered on your pointer. Before, the smallest pinch jumped by a third.
- **Undo:** now works on rotated boxes, which used to cause an error.

**Not fixed yet:** the Path tool, for drawing freeform shapes, still doesn't work in this version either.

## How to use it

![The image occlusion icon at the end of the toolbar in Anki's Add window, and the editor it opens](docs/open-editor.png)

1. In Anki, click **Add**, then click the picture icon at the end of the toolbar. You can also press Ctrl+Shift+O (Cmd+Shift+O on a Mac).
2. Choose a picture. If you've just copied one, it opens right away.
3. Draw boxes over the labels.
4. Click **One by One** or **Random**. The original **Hide All, Guess One** and **Hide One, Guess One** are still there.

## Chameleon Boxes

![Boxes drawn over the labels on a stained slide change color to match the tissue. One box is dragged from purple cells to pink ones and changes color along the way. The card then asks for its label.](docs/chameleon-boxes.gif)

On a slide or a specimen photo, the labels are often printed right on the tissue, and a bright yellow box pulls your eye away from what you're trying to learn. Chameleon Boxes take on the color around them, so only the box being asked stands out.

Click the **Chameleon** button in the toolbar and draw over a label. When you let go, the box reads the color just outside its edges and fills itself in. Drag it somewhere else and it keeps changing as it moves: purple over the purple cells, pink over the pink ones.

They work with every card type, including the original Hide All, Guess One shown here. You can also turn a box you've already drawn into a Chameleon Box, choose any color, sample one from the picture, or blur what is underneath.

## One by One

![Labels of the gut are covered and numbered in the editor, then the card asks them in the order food passes through](docs/one-by-one.gif)

All the boxes go on one card. The green box is the one being asked. Press **N**, click **Next** or tap the picture to reveal it and move on. Press **,** to show or hide everything.

Boxes are asked in the order you draw them. To change that, click the **1 2** button and then click the boxes in the order you want. Shift-click asks two boxes together.

## Several paths through one picture

![A second path for bile is added next to the path for food, and its card asks only the bile labels](docs/paths.gif)

Cover the picture once, then make as many paths as you like. Here path 1 follows food and path 2 follows bile. Each path becomes its own card, and paths can share boxes.

## Random order

![A skull is covered in the editor, then the card asks its bones in random order](docs/random.gif)

**Random** makes one card that asks every box in a new order each time you see it. Turn on **Cover again** if you want each answer hidden once you move past it.

## Card background that matches the picture

![The same card in dark mode, without and with the matching background](docs/background.png)

The card background takes the average color of the picture's edges, so a stained slide doesn't sit in a black or white frame. This works on desktop only. You can turn it off in **Tools → Image Occlusion Remastered Options**.

## Putting it all together

### A pathway

![Chameleon Boxes hide the names inside a signaling pathway, and the card asks them in order from EGFR to RAS](docs/together-pathway.gif)

Chameleon Boxes with One by One. The boxes all but vanish on flat colors, so the diagram stays easy to read. EGF is left uncovered to give you a starting point, and the card walks down the pathway from there: EGFR, GRB2, SOS, RAS.

### A histology slide

![The layers of the bowel wall are covered with Chameleon Boxes and numbered, then studied as an ordered card and as a random card](docs/together-histology.gif)

Everything at once. Chameleon Boxes cover the labels, the path runs from the mucosa out to the adventitia, and the card background matches the slide. The two inner circular muscle labels share a step, so one doesn't give away the other. The same boxes then make a second card with **Random**, to check that you know the layers and not just their order.

## Before you install

- **If you already use Image Occlusion Enhanced,** only one of the two can run. This one will offer to turn the original off. It uses the same note type, so your existing cards keep working and stay editable.
- **It adds a block to the Image Occlusion Enhanced card template.** Your current template is saved first, in the add-on's `user_files` folder. Back up your collection anyway (File → Create Backup).
- **It doesn't change Anki's built-in image occlusion,** and it can't edit those cards.
- **Tested on a Mac with Anki 25.09.5 and 26.11.** Windows and Linux are untested.
- **Phones:** the reveal buttons are part of the card, so they don't need the add-on, but I haven't tested them on a phone yet. You make and edit cards on a computer.

## Source

The add-on's full source is in [addon](addon). [CHANGES.md](addon/CHANGES.md) lists what differs from the original.

## Credits and license

- Copyright © 2012-2015 Tiago Barroso
- Copyright © 2013 Steve AW
- Copyright © 2016-2022 Aristotelis P. (Glutanimate)

Image Occlusion Enhanced is based on Image Occlusion 2.0 by Tiago Barroso and Simple Picture Occlusion by Steve AW. The one-by-one style of review comes from the AnKing note types.

Modified in 2026. The changes are listed in CHANGES.md inside the add-on. Licensed under the GNU AGPLv3 with the original's additional terms (see LICENSE.txt). The full source is included in the add-on. It comes without any warranty.

Pictures, all from Wikimedia Commons:

- Pilomatricoma and bone marrow slides by Mikael Häggström, CC0
- [Ano-rectal junction](https://commons.wikimedia.org/wiki/File:Annotated_ano-rectal_junction,_H%26E_stained.jpg) by Jamie Chapman, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with boxes added. The animation made from it is under the same license.
- Digestive system by Mariana Ruiz and Jmarchn, public domain
- Skull by Mariana Ruiz Villarreal (LadyofHats), public domain
- [MAPK pathway](https://commons.wikimedia.org/wiki/File:MAPKpathway_diagram.svg) by Fred the Oyster, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), cropped and with boxes added. The animation made from it is under the same license.
