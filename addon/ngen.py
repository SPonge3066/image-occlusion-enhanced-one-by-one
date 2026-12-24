# -*- coding: utf-8 -*-

# Image Occlusion Enhanced Add-on for Anki
#
# Copyright (C) 2016-2020  Aristotelis P. <https://glutanimate.com/>
# Copyright (C) 2013 Steve AW <https://github.com/steveaw>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version, with the additions
# listed at the end of the license file that accompanied this program.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
# NOTE: This program is subject to certain additional terms pursuant to
# Section 7 of the GNU Affero General Public License.  You should have
# received a copy of these additional terms immediately following the
# terms and conditions of the GNU Affero General Public License that
# accompanied this program.
#
# If not, please request a copy through one of the means of contact
# listed here: <https://glutanimate.com/contact/>.
#
# Any modifications to this file must keep this entire header intact.

# MODIFIED VERSION (2026), not the original program. See CHANGES.md.

"""
Generates the actual IO notes and writes them to
the collection.
"""

import logging

from aqt import mw
from aqt.utils import tooltip
from anki.notes import Note

from xml.dom import minidom
import re
import uuid

from .dialogs import ioAskUser
from .utils import path_to_img_element
from .config import *
from .lang import _, ngettext
from . import io_prefs

# Explanation of some of the variables:
#
# nid:          Note ID set by Anki
# note_id:      Image Occlusion Note ID set as the first field of each IO note
# uniq_id:      Unique sequence of random characters. First part of the note_id
# occl_tp:      Two-letter code that signifies occlusion type. Second part of
#               the note_id
# occl_id:      Combination of uniq_id + occl_tp - unique identifier shared
#               by all notes created in one IO session
# note_nr:      Third part of the note_id


def genByKey(key, old_occl_tp=None):
    """Get note generator based on occl_tp/user input"""
    if key in ["Don't Change"]:
        return genByKey(old_occl_tp, None)
    elif key in ["ao", "Hide All, Guess One"]:
        return IoGenHideAllRevealOne
    elif key in ["oa", "Hide One, Guess One"]:
        return IoGenHideOneRevealAll
    elif key in ["obo", "One by One"]:
        return IoGenOneByOne
    elif key in ["rnd", "Random"]:
        return IoGenRandom
    else:
        return IoGenHideAllRevealOne


class ImgOccNoteGenerator(object):
    """Generic note generator object"""

    stripattr = ["opacity", "stroke-opacity", "fill-opacity"]

    def __init__(self, ed, svg, image_path, opref, tags, fields, did):
        self.ed = ed
        self.new_svg = svg
        self.image_path = image_path
        self.opref = opref
        self.tags = tags
        self.fields = fields
        self.did = did
        self.qfill = "#" + mw.col.conf["imgocc"]["qfill"]
        self._media_path = mw.col.media.dir()
        loadConfig(self)

    def generateNotes(self):
        """Generate new notes"""
        state = "default"
        self.uniq_id = str(uuid.uuid4()).replace("-", "")
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)

        (svg_node, layer_node) = self._getMnodesAndSetIds()
        if not self.mnode_ids:
            tooltip(
                _("No cards to generate.<br>Are you sure you set your masks correctly?")
            )
            return False

        self.new_svg = svg_node.toxml()  # write changes to svg
        omask_path = self._saveMask(self.new_svg, self.occl_id, "O")
        qmasks = self._generateMaskSVGsFor("Q")
        amasks = self._generateMaskSVGsFor("A")
        image_path = mw.col.media.add_file(self.image_path)
        img = path_to_img_element(image_path)

        mw.checkpoint("Adding Image Occlusion Cards")
        for nr, idx in enumerate(self.mnode_indexes):
            note_id = self.mnode_ids[idx]
            self._saveMaskAndReturnNote(
                omask_path, qmasks[nr], amasks[nr], img, note_id
            )
        tooltip(
            ngettext(
                "One card <b>added</b>", "{card_count} cards <b>added</b>", len(qmasks)
            ).format(card_count=len(qmasks)),
            parent=None,
        )
        return state

    def updateNotes(self):
        """Update existing notes"""
        state = "default"
        self.uniq_id = self.opref["uniq_id"]
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)
        omask_path = None

        self._findAllNotes()
        (svg_node, mlayer_node) = self._getMnodesAndSetIds(True)
        if not self.mnode_ids:
            tooltip(
                _(
                    "No shapes left. You can't delete all cards.<br>"
                    "Are you sure you set your masks correctly?"
                )
            )
            return False
        mw.checkpoint("Editing Image Occlusion Cards")
        ret = self._deleteAndIdNotes(mlayer_node)
        if not ret:
            # confirmation window rejected
            return False
        else:
            (del_count, new_count) = ret

        self.new_svg = svg_node.toxml()  # write changes to svg
        old_svg = self._getOriginalSvg()  # load original svg
        if self.new_svg != old_svg or self.occl_tp != self.opref["occl_tp"]:
            # updated masks or occlusion type
            omask_path = self._saveMask(self.new_svg, self.occl_id, "O")
            qmasks = self._generateMaskSVGsFor("Q")
            amasks = self._generateMaskSVGsFor("A")
            state = "reset"

        image_path = mw.col.media.add_file(self.image_path)
        img = path_to_img_element(image_path)

        logging.debug("mnode_indexes %s", self.mnode_indexes)
        for nr, idx in enumerate(self.mnode_indexes):
            logging.debug("=====================")
            logging.debug("nr %s", nr)
            logging.debug("idx %s", idx)
            note_id = self.mnode_ids[idx]
            logging.debug("note_id %s", note_id)
            logging.debug("self.nids %s", self.nids)
            nid = self.nids[note_id]
            logging.debug("nid %s", nid)
            if omask_path:
                self._saveMaskAndReturnNote(
                    omask_path, qmasks[nr], amasks[nr], img, note_id, nid
                )
            else:
                self._saveMaskAndReturnNote(None, None, None, img, note_id, nid)
        self._showUpdateTooltip(del_count, new_count)
        return state

    def _showUpdateTooltip(self, del_count, new_count):
        upd_count = max(0, len(self.mnode_indexes) - del_count - new_count)
        ttip = ngettext(
            "One old card <b>edited in place</b>",
            "{card_count} old cards <b>edited in place</b>",
            upd_count,
        ).format(card_count=upd_count)
        if del_count > 0:
            ttip += ngettext(
                "<br>One existing card <b>deleted</b>",
                "<br>{card_count} existing cards <b>deleted</b>",
                upd_count,
            ).format(card_count=del_count)
        if new_count > 0:
            ttip += ngettext(
                "<br>One new card <b>created</b>",
                "<br>{card_count} new cards <b>created</b>",
                new_count,
            ).format(card_count=new_count)
        tooltip(ttip, parent=self.ed.parentWindow)

    def _getOriginalSvg(self):
        """Returns original SVG as a string"""
        mask_doc = minidom.parse(self.opref["omask"])
        svg_node = mask_doc.documentElement
        return svg_node.toxml()

    def _layerNodesFrom(self, svg_node):
        """Get layer nodes (topmost group nodes below the SVG node)"""
        assert svg_node.nodeType == svg_node.ELEMENT_NODE
        assert svg_node.nodeName == "svg"
        layer_nodes = [
            node for node in svg_node.childNodes if node.nodeType == node.ELEMENT_NODE
        ]
        assert len(layer_nodes) >= 1
        # last, i.e. top-most element, needs to be a layer:
        assert layer_nodes[-1].nodeName == "g"
        return layer_nodes

    def _getMnodesAndSetIds(self, edit=False):
        """Find mask nodes in masks layer and read/set node IDs"""
        self.mnode_indexes = []
        self.mnode_ids = {}
        mask_doc = minidom.parseString(self.new_svg.encode("utf-8"))
        svg_node = mask_doc.documentElement
        cheight = float(svg_node.attributes["height"].value)
        cwidth = float(svg_node.attributes["width"].value)
        carea = cheight * cwidth
        layer_nodes = self._layerNodesFrom(svg_node)
        mlayer_node = layer_nodes[-1]  # treat topmost layer as masks layer

        shift = 0
        for i, mnode in enumerate(mlayer_node.childNodes):
            # minidom doesn't offer a childElements method and childNodes
            # also returns whitespace found in the mlayer_node as a child node.
            # For that reason we use self.mnode_indexes to register all
            # indexes of mlayer_node children that contain actual elements,
            # i.e. mask nodes
            if (mnode.nodeType == mnode.ELEMENT_NODE) and (mnode.nodeName != "title"):
                i -= shift
                if not edit and mnode.nodeName == "rect":
                    # remove microscopical shapes (usually accidentally drawn)
                    h_attr = mnode.attributes.get("height", 0)
                    w_attr = mnode.attributes.get("width", 0)
                    height = (
                        h_attr
                        if not h_attr
                        else float(mnode.attributes["height"].value)
                    )
                    width = (
                        w_attr if not w_attr else float(mnode.attributes["width"].value)
                    )
                    if (
                        not height
                        or not width
                        or 100 * (height * width) / carea <= 0.01
                    ):
                        mlayer_node.removeChild(mnode)
                        shift += 1
                        continue
                self.mnode_indexes.append(i)
                self._removeAttribsRecursively(mnode, self.stripattr)
                self._removePreviewStyles(mnode)
                if mnode.nodeName == "g":
                    # remove IDs of grouped shapes to prevent duplicates down the line
                    for node in mnode.childNodes:
                        self._removeAttribsRecursively(node, ["id"])
                if not edit:
                    self.mnode_ids[i] = "%s-%i" % (
                        self.occl_id,
                        len(self.mnode_indexes),
                    )
                    mnode.setAttribute("id", self.mnode_ids[i])
                else:
                    self.mnode_ids[i] = mnode.attributes["id"].value

        return (svg_node, mlayer_node)

    def _findByNoteId(self, note_id):
        """Search collection for notes with given ID"""
        query = '"%s:%s*"' % (self.ioflds["id"], note_id)
        logging.debug("query %s", query)
        res = mw.col.findNotes(query)
        return res

    def _findAllNotes(self):
        """Get matching nids by ID"""
        old_occl_id = "%s-%s" % (self.uniq_id, self.opref["occl_tp"])
        res = self._findByNoteId(old_occl_id)
        self.nids = {}
        for nid in res:
            note_id = mw.col.getNote(nid)[self.ioflds["id"]]
            self.nids[note_id] = nid
        logging.debug("--------------------")
        logging.debug("res %s", res)
        logging.debug("nids %s", self.nids)

    def _deleteAndIdNotes(self, mlayer_node):
        """
        Determine which mask nodes have been deleted or newly created and, depending
        on which, either delete their respective notes or ID them in correspondence
        with the numbering of older nodes
        """
        uniq_id = self.opref["uniq_id"]
        mnode_ids = self.mnode_ids
        nids = self.nids

        # look for missing shapes by note_id
        valid_mnode_note_ids = [
            x for x in list(mnode_ids.values()) if x.startswith(uniq_id)
        ]
        valid_nid_note_ids = [x for x in list(nids.keys()) if x.startswith(uniq_id)]
        # filter out notes that have already been deleted manually
        exstg_mnode_note_ids = [
            x for x in valid_mnode_note_ids if x in valid_nid_note_ids
        ]
        exstg_mnode_note_nrs = sorted(
            [int(i.split("-")[-1]) for i in exstg_mnode_note_ids]
        )
        # determine available nrs available for note numbering
        if not exstg_mnode_note_nrs:
            # only the case if the user deletes all existing shapes
            max_mnode_note_nr = 0
            full_range = None
            available_nrs = None
        else:
            max_mnode_note_nr = int(exstg_mnode_note_nrs[-1])
            full_range = list(range(1, max_mnode_note_nr + 1))
            available_nrs = set(full_range) - set(exstg_mnode_note_nrs)
            available_nrs = sorted(list(available_nrs))

        # compare note_ids as present in note collection with masks on svg
        deleted_note_ids = set(valid_nid_note_ids) - set(valid_mnode_note_ids)
        deleted_note_ids = sorted(list(deleted_note_ids))
        del_count = len(deleted_note_ids)
        # set notes of missing masks on svg to be deleted
        deleted_nids = [nids[x] for x in deleted_note_ids]

        logging.debug("--------------------")
        logging.debug("valid_mnode_note_ids %s", valid_mnode_note_ids)
        logging.debug("exstg_mnode_note_nrs %s", exstg_mnode_note_nrs)
        logging.debug("max_mnode_note_nr %s", max_mnode_note_nr)
        logging.debug("full_range %s", full_range)
        logging.debug("available_nrs %s", available_nrs)
        logging.debug("--------------------")
        logging.debug("valid_nid_note_ids %s", valid_nid_note_ids)
        logging.debug("deleted_note_ids %s", deleted_note_ids)
        logging.debug("deleted_nids %s", deleted_nids)

        # add note_id to missing shapes
        note_nr_max = max_mnode_note_nr
        new_count = 0
        for nr, idx in enumerate(self.mnode_indexes):
            mnode_id = mnode_ids[idx]
            new_mnode_id = None
            mnode = mlayer_node.childNodes[idx]
            if mnode_id not in exstg_mnode_note_ids:
                if available_nrs:
                    # use gap in note_id numbering
                    note_nr = available_nrs.pop(0)
                else:
                    # increment maximum note_id number
                    note_nr_max = note_nr_max + 1
                    note_nr = note_nr_max
                new_mnode_id = self.occl_id + "-" + str(note_nr)
                new_count += 1
                nids[new_mnode_id] = None
            else:
                # update occlusion type
                mnode_id_nr = mnode_id.split("-")[-1]
                new_mnode_id = self.occl_id + "-" + mnode_id_nr
                nids[new_mnode_id] = nids.pop(mnode_id)
            if new_mnode_id:
                mnode.setAttribute("id", new_mnode_id)
                self.mnode_ids[idx] = new_mnode_id

            logging.debug("=====================")
            logging.debug("nr %s", nr)
            logging.debug("idx %s", idx)
            logging.debug("mnode_id %s", mnode_id)
            logging.debug("available_nrs %s", available_nrs)
            logging.debug("note_nr_max %s", note_nr_max)
            logging.debug("new_mnode_id %s", new_mnode_id)

        logging.debug("--------------------")
        logging.debug("edited nids %s", nids)
        logging.debug("edited self.mnode_ids %s", self.mnode_ids)

        if del_count or new_count:
            q = _(
                "This will <b>delete {del_count} card(s)</b> and "
                "<b>create {new_count} new one(s)</b>. "
                "Please note that this action is irreversible.<br><br>"
                "Would you still like to proceed?"
            ).format(del_count=del_count, new_count=new_count)
            if not ioAskUser(
                "custom",
                text=q,
                title=_("Please confirm action"),
                parent=self.ed.imgoccadd.imgoccedit,
                help="edit",
            ):
                # TODO: pass imgoccedit instance to ngen in order to avoid ↑ this
                return False

        if deleted_nids:
            mw.col.remNotes(deleted_nids)
        return (del_count, new_count)

    def _generateMaskSVGsFor(self, side):
        """Generate a mask for each mask node"""
        masks = [
            self._createMask(side, node_index) for node_index in self.mnode_indexes
        ]
        return masks

    def _createMask(self, side, mask_node_index):
        """Call occl_tp-specific mask generator"""
        mask_doc = minidom.parseString(self.new_svg.encode("utf-8"))
        svg_node = mask_doc.documentElement
        layer_nodes = self._layerNodesFrom(svg_node)
        mlayer_node = layer_nodes[-1]  # treat topmost layer as masks layer
        # This method gets implemented differently by subclasses
        self._createMaskAtLayernode(side, mask_node_index, mlayer_node)
        return svg_node.toxml()

    def _createMaskAtLayernode(self, mask_node_index, mlayer_node):
        raise NotImplementedError

    def _setQuestionAttribs(self, node):
        """Set question node color and class"""
        if node.nodeType == node.ELEMENT_NODE and node.tagName != "text":
            # IO blend patch: a blurred box is an <image>, which has no "fill"
            # attribute, so it never turned red when it was the active question
            # mask. Replace the active blur image with a solid qfill rectangle of
            # the same geometry, so the blurred region is fully hidden on its own
            # card's question side. (Other cards still show it blurred, and the
            # answer side reveals it, because there the node is removed.)
            if node.tagName == "image":
                parent = node.parentNode
                if parent is not None:
                    rect = node.ownerDocument.createElement("rect")
                    for attr in ("x", "y", "width", "height", "transform", "id"):
                        if node.hasAttribute(attr):
                            rect.setAttribute(attr, node.getAttribute(attr))
                    rect.setAttribute("fill", self.qfill)
                    rect.setAttribute("class", "qshape")
                    parent.replaceChild(rect, node)
                return
            # set question class
            node.setAttribute("class", "qshape")
            if node.hasAttribute("fill"):
                # set question color
                node.setAttribute("fill", self.qfill)
            list(map(self._setQuestionAttribs, node.childNodes))

    def _removePreviewStyles(self, node):
        """IO patch: drop opacity / transition from inline styles on a mask and its
        children. The editor's first reveal-order preview faded masks with inline
        styles, and a note saved during it kept see-through masks."""
        if node.nodeType != node.ELEMENT_NODE:
            return
        if node.hasAttribute("style"):
            keep = [d for d in node.getAttribute("style").split(";")
                    if d.strip() and d.split(":")[0].strip().lower() not in ("opacity", "transition")]
            if keep:
                node.setAttribute("style", ";".join(keep))
            else:
                node.removeAttribute("style")
        for child in node.childNodes:
            self._removePreviewStyles(child)

    def _removeAttribsRecursively(self, node, attrs):
        """Remove provided attributes recursively from node and children"""
        if node.nodeType == node.ELEMENT_NODE:
            for i in attrs:
                if node.hasAttribute(i):
                    node.removeAttribute(i)
            for i in node.childNodes:
                self._removeAttribsRecursively(i, attrs)

    def _saveMask(self, mask, note_id, mtype):
        """Write mask to file in media collection"""
        logging.debug(
            _("!saving %(note_id)s, %(mtype)s"), {"note_id": note_id, "mtype": mtype}
        )
        mask_filename = "%s-%s.svg" % (note_id, mtype)
        mask_path = os.path.join(self._media_path, mask_filename)
        mask_data = mask.encode("utf8")

        with open(mask_path, "wb") as f:
            f.write(mask_data)

        return mask_filename

    def removeBlanks(self, node):
        for x in node.childNodes:
            if x.nodeType == node.TEXT_NODE:
                if x.nodeValue:
                    x.nodeValue = x.nodeValue.strip()
            elif x.nodeType == node.ELEMENT_NODE:
                self.removeBlanks(x)

    def _saveMaskAndReturnNote(self, omask_path, qmask, amask, img, note_id, nid=None):
        """Write actual note for given qmask and amask"""
        fields = self.fields
        model = self.model
        mflds = self.mflds
        fields[self.ioflds["im"]] = img
        if omask_path:
            # Occlusions updated
            qmask_path = self._saveMask(qmask, note_id, "Q")
            amask_path = self._saveMask(amask, note_id, "A")
            fields[self.ioflds["qm"]] = path_to_img_element(qmask_path)
            fields[self.ioflds["am"]] = path_to_img_element(amask_path)
            fields[self.ioflds["om"]] = path_to_img_element(omask_path)
            fields[self.ioflds["id"]] = note_id

        self.model["did"] = self.did
        if nid:
            note = mw.col.getNote(nid)
        else:
            note = Note(mw.col, model)

        # add fields to note
        note.tags = self.tags
        for i in mflds:
            fname = i["name"]
            if fname in fields:
                # only update fields that have been modified
                note[fname] = fields[fname]

        if nid:
            note.flush()
            logging.debug("!noteflush %s", note)
        else:
            mw.col.addNote(note)
            logging.debug("!notecreate %s", note)


# Different generator subclasses for different occlusion types:


class IoGenHideAllRevealOne(ImgOccNoteGenerator):
    """
    Q: All hidden, one prompted for. A: One revealed
    ('nonoverlapping' / "Hide all, guess one")
    """

    occl_tp = "ao"

    def __init__(self, ed, svg, image_path, opref, tags, fields, did):
        ImgOccNoteGenerator.__init__(
            self, ed, svg, image_path, opref, tags, fields, did
        )

    def _createMaskAtLayernode(self, side, mask_node_index, mlayer_node):
        mask_node = mlayer_node.childNodes[mask_node_index]
        if side == "Q":
            self._setQuestionAttribs(mask_node)
        elif side == "A":
            mlayer_node.removeChild(mask_node)


class IoGenHideOneRevealAll(ImgOccNoteGenerator):
    """
    Q: One hidden, one prompted for. A: All revealed
    ("overlapping" / "Hide one, guess one")
    """

    occl_tp = "oa"

    def __init__(self, ed, svg, image_path, opref, tags, fields, did):
        ImgOccNoteGenerator.__init__(
            self, ed, svg, image_path, opref, tags, fields, did
        )

    def _createMaskAtLayernode(self, side, mask_node_index, mlayer_node):
        for i in reversed(self.mnode_indexes):
            mask_node = mlayer_node.childNodes[i]
            if i == mask_node_index and side == "Q":
                self._setQuestionAttribs(mask_node)
                mask_node.setAttribute("class", "qshape")
            else:
                mlayer_node.removeChild(mask_node)


class IoGenOneByOne(ImgOccNoteGenerator):
    """
    One by One (IO patch): one note per PATH through the masks.
    A path is an ordered list of steps, built in the editor's path panel and stored
    as classes: io-p<P>-<S> = this mask is step S of path P (a mask may be in several
    paths; a group without its own uses its members' lowest step). With no path
    classes there is one automatic path: every mask, by its io-step-N number, then
    layer order. Same rules as ioPaths() / ioOrderSteps() in svg-editor.js.

    Settings, stored on the Masks layer (else the last ones used, io_prefs.py):
      hide  all: masks outside the path stay covered / one: they are not drawn
      red   current: only the step being asked is colored, later ones keep their own
            look / path: every step still to come is colored
      ask   that color (io-ask-rrggbb; green by default, like AnKing's text one-by-one,
            so the card is recognizable as One by One)

    Q: nothing revealed, step 1 asked. A: one <img class="io-obo-step"> per state,
    from nothing revealed to all K steps; the step just revealed is outlined. The
    front flips itself; that and the stepping script are in the IOE card template
    (obo_template.py) and obo_flip.py.

    Path P is note <uniq>-obo-P, so editing one path never touches another's
    review history. Notes never switch between One by One and the other types
    (add.py guards it).
    """

    occl_tp = "obo"
    _STEP_RE = re.compile(r"^io-step-(\d+)$")
    _PATH_RE = re.compile(r"^io-p(\d+)-(\d+)$")
    _COLOR_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")
    ASK_COLOR = "4cb963"

    def __init__(self, ed, svg, image_path, opref, tags, fields, did):
        ImgOccNoteGenerator.__init__(
            self, ed, svg, image_path, opref, tags, fields, did
        )

    # reading the paths ----------------------------------------------------
    @staticmethod
    def _classes(node):
        if node.nodeType != node.ELEMENT_NODE:
            return []
        return (node.getAttribute("class") or "").split()

    @classmethod
    def _stepNumber(cls, node):
        def own(n):
            for c in cls._classes(n):
                m = cls._STEP_RE.match(c)
                if m:
                    return int(m.group(1))
            return None

        v = own(node)
        if v is not None:
            return v
        found = [own(d) for d in node.getElementsByTagName("*")]
        found = [x for x in found if x is not None]
        return min(found) if found else None

    @classmethod
    def _maskPaths(cls, node):
        """{path: step} of one mask."""
        def read(n, into):
            for c in cls._classes(n):
                m = cls._PATH_RE.match(c)
                if m:
                    p, st = int(m.group(1)), int(m.group(2))
                    into[p] = min(into.get(p, st), st)
            return into

        own = read(node, {})
        if not own:
            for d in node.getElementsByTagName("*"):
                read(d, own)
        return own

    def _autoSteps(self, mlayer_node):
        keyed = []
        for pos, idx in enumerate(self.mnode_indexes):
            n = self._stepNumber(mlayer_node.childNodes[idx])
            keyed.append((float("inf") if n is None else n, pos, idx))
        keyed.sort()
        steps, last = [], None
        for num, pos, idx in keyed:
            if num != float("inf") and last is not None and last[0] == num:
                last[1].append(idx)
            else:
                last = (num, [idx])
                steps.append(last)
        return [st[1] for st in steps]

    def _paths(self, mlayer_node):
        """{path: [[layer child index, ...], ...]}"""
        by = {}
        for idx in self.mnode_indexes:
            for p, st in self._maskPaths(mlayer_node.childNodes[idx]).items():
                by.setdefault(p, {}).setdefault(st, []).append(idx)
        if not by:
            return {1: self._autoSteps(mlayer_node)}
        return {p: [by[p][st] for st in sorted(by[p])] for p in sorted(by)}

    def _setting(self, mlayer_node, name, options):
        for c in self._classes(mlayer_node):
            for o in options:
                if c == "io-%s-%s" % (name, o):
                    return o
        v = io_prefs.load().get("io_obo_" + name)
        return v if v in options else options[0]

    def _askColor(self, mlayer_node, prefix, pref, default):
        """The asked box's color: the note's, else the last used, else the default.
        Sets qfill, which _setQuestionAttribs and _setOutline draw with."""
        found = [c[len(prefix):] for c in self._classes(mlayer_node) if c.startswith(prefix)]
        found += [io_prefs.load().get(pref) or "", default]
        color = next(m.group(1).lower() for m in map(self._COLOR_RE.match, found) if m)
        self.qfill = "#" + color
        return color

    def _readPaths(self, svg_node):
        """Read paths and settings, and write the settings into the drawing so the
        note keeps them."""
        mlayer_node = self._layerNodesFrom(svg_node)[-1]
        self.hide = self._setting(mlayer_node, "hide", ("all", "one"))
        self.red = self._setting(mlayer_node, "red", ("current", "path"))
        ask = self._askColor(mlayer_node, "io-ask-", "io_obo_color", self.ASK_COLOR)
        keep = [c for c in self._classes(mlayer_node)
                if not re.match(r"^io-(hide|red|ask)-", c)]
        mlayer_node.setAttribute("class", " ".join(
            keep + ["io-hide-" + self.hide, "io-red-" + self.red, "io-ask-" + ask]))
        self.new_svg = svg_node.toxml()
        # indexes refer to the drawing as saved
        doc = minidom.parseString(self.new_svg.encode("utf-8"))
        self.paths = self._paths(self._layerNodesFrom(doc.documentElement)[-1])

    # mask images ----------------------------------------------------------
    def _setOutline(self, node, width):
        """The step just revealed: an outline in the question color, no fill."""
        if node.nodeType != node.ELEMENT_NODE or node.tagName == "text":
            return
        if node.tagName == "image":                  # a blur lens: outline its box
            parent = node.parentNode
            if parent is None:
                return
            rect = node.ownerDocument.createElement("rect")
            for attr in ("x", "y", "width", "height", "transform"):
                if node.hasAttribute(attr):
                    rect.setAttribute(attr, node.getAttribute(attr))
            parent.replaceChild(rect, node)
            node = rect
        if node.tagName != "g":
            node.setAttribute("fill", "none")
            node.setAttribute("stroke", self.qfill)
            node.setAttribute("stroke-width", str(width))
            node.setAttribute("class", "qshape-revealed")
        for child in list(node.childNodes):
            self._setOutline(child, width)

    def _stateSvg(self, steps, k):
        """The masks with the first k steps of this path revealed."""
        doc = minidom.parseString(self.new_svg.encode("utf-8"))
        svg_node = doc.documentElement
        mlayer_node = self._layerNodesFrom(svg_node)[-1]
        step_of = {idx: j for j, st in enumerate(steps) for idx in st}
        masks = [(mlayer_node.childNodes[idx], step_of.get(idx)) for idx in self.mnode_indexes]
        try:
            size = max(float(svg_node.getAttribute("width")), float(svg_node.getAttribute("height")))
        except ValueError:
            size = 1000.0
        width = round(max(2.0, size / 250.0), 1)
        for node, j in masks:
            if j is None:
                if self.hide == "one":
                    mlayer_node.removeChild(node)
            elif j < k - 1:
                mlayer_node.removeChild(node)
            elif j == k - 1:
                self._setOutline(node, width)
            elif j == k or self.red == "path":
                self._setQuestionAttribs(node)
            # else: a later step, covered but not asked yet: keeps its own look
        return svg_node.toxml()

    def _writeNote(self, omask_path, img, note_id, steps, nid=None):
        """Write one path's mask images and its note."""
        qname = self._saveMask(self._stateSvg(steps, 0), note_id, "Q")
        anames = [self._saveMask(self._stateSvg(steps, k), note_id, "A%d" % k)
                  for k in range(len(steps) + 1)]
        fields = self.fields
        fields[self.ioflds["im"]] = img
        fields[self.ioflds["qm"]] = path_to_img_element(qname)
        fields[self.ioflds["am"]] = "".join(
            '<img src="%s" class="io-obo-step" />' % name for name in anames)
        fields[self.ioflds["om"]] = path_to_img_element(omask_path)
        fields[self.ioflds["id"]] = note_id
        self._storeNote(nid)

    def _storeNote(self, nid=None):
        """Add a note from self.fields, or update note nid in place."""
        fields = self.fields
        self.model["did"] = self.did
        note = mw.col.getNote(nid) if nid else Note(mw.col, self.model)
        note.tags = self.tags
        for fld in self.mflds:
            if fld["name"] in fields:
                note[fld["name"]] = fields[fld["name"]]
        if nid:
            note.flush()
        else:
            mw.col.addNote(note)

    def _summary(self, verb):
        n = len(self.paths)
        text = "%d One by One card%s <b>%s</b> (%s steps)" % (
            n, "" if n == 1 else "s", verb,
            " + ".join(str(len(st)) for st in self.paths.values()))
        used = {idx for steps in self.paths.values() for st in steps for idx in st}
        free = len(self.mnode_indexes) - len(used)
        if free:
            text += "<br>%d box%s in no path, so %s never asked" % (
                free, " is" if free == 1 else "es are", "it is" if free == 1 else "they are")
        return text

    # add / edit -------------------------------------------------------------
    def generateNotes(self):
        self.uniq_id = str(uuid.uuid4()).replace("-", "")
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)
        (svg_node, layer_node) = self._getMnodesAndSetIds()
        if not self.mnode_ids:
            tooltip(_("No cards to generate.<br>Are you sure you set your masks correctly?"))
            return False
        self._readPaths(svg_node)
        omask_path = self._saveMask(self.new_svg, self.occl_id, "O")
        img = path_to_img_element(mw.col.media.add_file(self.image_path))
        mw.checkpoint("Adding Image Occlusion Cards")
        for p, steps in self.paths.items():
            self._writeNote(omask_path, img, "%s-%d" % (self.occl_id, p), steps)
        tooltip(self._summary("added"), parent=None)
        return "default"

    def updateNotes(self):
        self.uniq_id = self.opref["uniq_id"]
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)
        self._findAllNotes()                         # {note id field: nid}, all paths
        if not self.nids:
            tooltip("Could not find this One by One note.")
            return False
        (svg_node, layer_node) = self._getMnodesAndSetIds(True)
        if not self.mnode_ids:
            tooltip(_("No shapes left. You can't delete all cards.<br>"
                      "Are you sure you set your masks correctly?"))
            return False
        self._readPaths(svg_node)
        wanted = {"%s-%d" % (self.occl_id, p): steps for p, steps in self.paths.items()}
        gone = [nid for note_id, nid in self.nids.items() if note_id not in wanted]
        new = [note_id for note_id in wanted if note_id not in self.nids]
        if gone and not ioAskUser(
            "custom",
            text="This will <b>delete %d card(s)</b> of paths you removed, with their "
                 "review history, and <b>create %d new one(s)</b>.<br><br>Continue?" % (len(gone), len(new)),
            title=_("Please confirm action"),
            parent=getattr(getattr(self.ed, "imgoccadd", None), "imgoccedit", None),
        ):
            return False
        mw.checkpoint("Editing Image Occlusion Cards")
        omask_path = self._saveMask(self.new_svg, self.occl_id, "O")
        img = path_to_img_element(mw.col.media.add_file(self.image_path))
        for note_id, steps in wanted.items():
            self._writeNote(omask_path, img, note_id, steps, self.nids.get(note_id))
        if gone:
            mw.col.remNotes(gone)
        tooltip(self._summary("updated"), parent=self.ed.parentWindow)
        return "reset"


class IoGenRandom(IoGenOneByOne):
    """
    Random (IO patch): ONE note with every mask, asked in a new random order each time
    the card is shown. Paths are ignored; a Ctrl+G group is one mask.

    The order is not known when the card is made, so instead of one image per state the
    Answer Mask holds layers the card script (obo_template.py) stacks and shuffles:
      io-rnd io-rnd-base       everything on the lower layers (covers), no masks
      then per mask, in threes: io-rnd io-rnd-c  covered, in its own look
                                io-rnd io-rnd-a  asked, in the Random color
                                io-rnd io-rnd-r  just revealed, outlined
    The base also carries io-rnd-again when revealed masks are covered again.
    Q (only seen where cards cannot flip themselves): every mask in the asked color.

    Settings on the Masks layer: io-rask-rrggbb the color (purple by default, so it is
    not mistaken for an ordered One by One card), io-rafter-open | io-rafter-cover.
    """

    occl_tp = "rnd"
    RANDOM_COLOR = "8e5bd0"

    def _readSettings(self, svg_node):
        mlayer_node = self._layerNodesFrom(svg_node)[-1]
        ask = self._askColor(mlayer_node, "io-rask-", "io_rnd_color", self.RANDOM_COLOR)
        self.after = self.opref.get("rnd_after") or self._classSetting(mlayer_node)
        keep = [c for c in self._classes(mlayer_node) if not re.match(r"^io-(rask|rafter)-", c)]
        mlayer_node.setAttribute(
            "class", " ".join(keep + ["io-rask-" + ask, "io-rafter-" + self.after]))
        self.new_svg = svg_node.toxml()

    def _classSetting(self, mlayer_node):
        own = self._classes(mlayer_node)
        if "io-rafter-cover" in own:
            return "cover"
        if "io-rafter-open" in own:
            return "open"
        return io_prefs.load().get("io_rnd_after") or "open"

    def _layerSvg(self, only, look):
        """One mask (its place in mnode_indexes) in one look, nothing else; only=None:
        no mask but the lower layers; only="all": the lower layers and every mask."""
        doc = minidom.parseString(self.new_svg.encode("utf-8"))
        svg_node = doc.documentElement
        layers = self._layerNodesFrom(svg_node)
        mlayer_node = layers[-1]
        masks = [mlayer_node.childNodes[idx] for idx in self.mnode_indexes]
        if only not in (None, "all"):
            for layer in layers[:-1]:
                svg_node.removeChild(layer)
        try:
            size = max(float(svg_node.getAttribute("width")), float(svg_node.getAttribute("height")))
        except ValueError:
            size = 1000.0
        for i, node in enumerate(masks):
            if only != "all" and i != only:
                mlayer_node.removeChild(node)
            elif look == "asked":
                self._setQuestionAttribs(node)
            elif look == "revealed":
                self._setOutline(node, round(max(2.0, size / 250.0), 1))
        return svg_node.toxml()

    def _writeRandom(self, note_id, nid=None):
        omask = self._saveMask(self.new_svg, self.occl_id, "O")
        qname = self._saveMask(self._layerSvg("all", "asked"), note_id, "Q")
        layers = [("io-rnd io-rnd-base" + (" io-rnd-again" if self.after == "cover" else ""),
                   self._saveMask(self._layerSvg(None, None), note_id, "A"))]
        for i in range(len(self.mnode_indexes)):
            for cls, look in (("c", "covered"), ("a", "asked"), ("r", "revealed")):
                layers.append(("io-rnd io-rnd-" + cls, self._saveMask(
                    self._layerSvg(i, look), note_id, "A%d%s" % (i + 1, cls))))
        fields = self.fields
        fields[self.ioflds["im"]] = path_to_img_element(mw.col.media.add_file(self.image_path))
        fields[self.ioflds["qm"]] = path_to_img_element(qname)
        fields[self.ioflds["am"]] = "".join(
            '<img src="%s" class="%s" />' % (name, cls) for cls, name in layers)
        fields[self.ioflds["om"]] = path_to_img_element(omask)
        fields[self.ioflds["id"]] = note_id
        self._storeNote(nid)

    def generateNotes(self):
        self.uniq_id = str(uuid.uuid4()).replace("-", "")
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)
        (svg_node, layer_node) = self._getMnodesAndSetIds()
        if not self.mnode_ids:
            tooltip(_("No cards to generate.<br>Are you sure you set your masks correctly?"))
            return False
        self._readSettings(svg_node)
        mw.checkpoint("Adding Image Occlusion Cards")
        self._writeRandom("%s-1" % self.occl_id)
        tooltip("One Random card <b>added</b> (%d boxes)" % len(self.mnode_indexes), parent=None)
        return "default"

    def updateNotes(self):
        self.uniq_id = self.opref["uniq_id"]
        self.occl_id = "%s-%s" % (self.uniq_id, self.occl_tp)
        note_id = "%s-1" % self.occl_id
        self._findAllNotes()
        if note_id not in self.nids:
            tooltip("Could not find this Random note.")
            return False
        (svg_node, layer_node) = self._getMnodesAndSetIds(True)
        if not self.mnode_ids:
            tooltip(_("No shapes left. You can't delete all cards.<br>"
                      "Are you sure you set your masks correctly?"))
            return False
        self._readSettings(svg_node)
        mw.checkpoint("Editing Image Occlusion Cards")
        self._writeRandom(note_id, self.nids[note_id])
        tooltip("Random card <b>updated</b> (%d boxes)" % len(self.mnode_indexes),
                parent=self.ed.parentWindow)
        return "reset"
