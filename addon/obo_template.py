# Part of a modified version of Image Occlusion Enhanced (see CHANGES.md).
# License: GNU AGPLv3 with additional terms, see LICENSE.txt.
"""Add the One by One stepping script to the Image Occlusion Enhanced card template.

One by One notes (ngen.py IoGenOneByOne) put several <img class="io-obo-step"> in
the Answer Mask field, one per state, from nothing revealed to all K steps revealed.

Like AnKing's text one-by-one, the FRONT flips itself (pycmd("ans"), or AnkiDroid's
showAnswer()); where neither works (AnkiMobile) it stays a normal front. The BACK
shows one state at a time, starting with nothing revealed: tap the image, Next or N for
the next step, "," or the link for all / none, with a k / K counter.

Random notes (IoGenRandom) use the same front, bar and keys, but their Answer Mask holds
one layer per mask and look (io-rnd ...); the back stacks them and asks the masks in a
new random order each time it is shown (and again after "Hide all"). On every other IOE
card (no step images) both blocks do nothing.

Idempotent and versioned (marker io-obo:vN); an older version is replaced.
"""

import re

VERSION = 4
MARK = "io-obo:v%d" % VERSION
_BLOCK = re.compile(r"<!-- io-obo:v\d+ -->.*?<!-- /io-obo -->\n?", re.S)

BACK_SNIPPET = """<!-- %(mark)s -->
<style>
#io-overlay img.io-obo-step + img.io-obo-step { display: none; }
#io-overlay img.io-rnd-c, #io-overlay img.io-rnd-a, #io-overlay img.io-rnd-r { position: absolute; top: 0; left: 0; right: 0; margin: 0 auto; }
#io-overlay img.io-rnd-a, #io-overlay img.io-rnd-r { display: none; z-index: 1; }
#io-obo-bar { margin: 10px auto 4px; display: flex; gap: 10px; align-items: center; justify-content: center; font-size: 15px; }
#io-obo-bar button { font: inherit; padding: 5px 14px; border-radius: 8px; border: 1px solid rgba(0,0,0,.2); background: #fff; color: #222; cursor: pointer; }
#io-obo-bar button:disabled { opacity: .45; cursor: default; }
#io-obo-bar .io-obo-quiet { border-color: transparent; background: transparent; text-decoration: underline; }
#io-obo-bar .io-obo-key { font-size: 11px; opacity: .55; margin-left: 4px; border: 1px solid currentColor; border-radius: 3px; padding: 0 3px; }
#io-obo-count { min-width: 3.5em; color: #666; font-variant-numeric: tabular-nums; }
.nightMode #io-obo-bar button { background: #2c2c2c; color: #eee; border-color: rgba(255,255,255,.25); }
</style>
<div id="io-obo-bar" style="display: none">
  <button type="button" id="io-obo-next">Next <span class="io-obo-key">N</span></button>
  <span id="io-obo-count"></span>
  <button type="button" id="io-obo-all" class="io-obo-quiet">Reveal all</button>
</div>
<script>
/* One by One (IO patch): only when the Answer Mask holds step images. k of K steps revealed. */
(function () {
  var imgs = Array.prototype.slice.call(document.querySelectorAll('#io-overlay img.io-obo-step'));
  window.ioOboNext = null;
  var qa = document.getElementById('qa');
  if (qa) qa.style.removeProperty('display');       /* the front hides it while flipping */
  var rnd = Array.prototype.slice.call(document.querySelectorAll('#io-overlay img.io-rnd'));
  if (!imgs.length && !rnd.length) return;
  if (imgs.length && /io-obo-from1/.test(imgs[0].className)) {
    /* cards made on 2026-12-22 lack the "nothing revealed" state: it is the front's mask */
    var first = imgs[0].cloneNode(false);
    first.src = imgs[0].src.replace(/-A1\\.svg/, '-Q.svg');
    imgs[0].parentNode.insertBefore(first, imgs[0]);
    imgs.unshift(first);
  }
  var k = 0, K = rnd.length ? (rnd.length - 1) / 3 : imgs.length - 1, order = [];
  var again = rnd.length && /io-rnd-again/.test(rnd[0].className);
  function shuffle() {
    var last = order[K - 1], i, j, t;
    for (i = 0; i < K; i++) order[i] = i;
    for (i = K - 1; i > 0; i--) { j = Math.floor(Math.random() * (i + 1)); t = order[i]; order[i] = order[j]; order[j] = t; }
    if (K > 1 && order[0] === last) { order[0] = order[K - 1]; order[K - 1] = last; }
  }
  /* Random: every mask is covered (c), asked (a), just revealed (r) or open (none) */
  function showRandom() {
    if (!k) shuffle();
    order.forEach(function (m, i) {
      var look = i === k ? 'a' : i === k - 1 ? 'r' : i > k ? 'c' : (again && k < K ? 'c' : '');
      ['c', 'a', 'r'].forEach(function (l, n) { rnd[1 + 3 * m + n].style.display = l === look ? 'block' : 'none'; });
    });
  }
  function show() {
    if (rnd.length) showRandom();
    imgs.forEach(function (im, i) { im.style.display = (i === k) ? 'inline' : 'none'; });
    document.getElementById('io-obo-count').textContent = k + ' / ' + K;
    document.getElementById('io-obo-next').disabled = k >= K;
    document.getElementById('io-obo-all').innerHTML = (k >= K ? 'Hide all' : 'Reveal all') + ' <span class="io-obo-key">,</span>';
  }
  function next() { if (k < K) { k++; show(); } }
  function all() { k = k < K ? K : 0; show(); }
  if (rnd.length) {
    /* every mask is its own image: show nothing until all covers have loaded */
    var stage = document.getElementById('io-wrapper'), left = rnd.length;
    var one = function () { if (--left === 0) stage.style.removeProperty('opacity'); };
    stage.style.opacity = '0';
    rnd.forEach(function (im) {
      if (im.complete) { one(); return; }
      im.addEventListener('load', one); im.addEventListener('error', one);
    });
  }
  document.getElementById('io-obo-bar').style.display = '';
  window.ioOboNext = next;
  window.ioOboAll = all;
  if (!window.ioOboKeyBound3) {          /* the reviewer keeps this page between cards */
    window.ioOboKeyBound3 = true;
    document.addEventListener('keydown', function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey || e.repeat || typeof window.ioOboNext !== 'function') return;
      if (e.key === 'n' || e.key === 'N') { e.preventDefault(); window.ioOboNext(); }
      else if (e.key === ',') { e.preventDefault(); window.ioOboAll(); }
    });
  }
  var wrap = document.getElementById('io-wrapper');
  if (wrap) { wrap.style.cursor = 'pointer'; wrap.addEventListener('click', next); }
  document.getElementById('io-obo-next').addEventListener('click', function (e) { e.stopPropagation(); next(); });
  document.getElementById('io-obo-all').addEventListener('click', function (e) { e.stopPropagation(); all(); });
  show();
})();
</script>
<!-- /io-obo -->
""" % {"mark": MARK}

FRONT_SNIPPET = """<!-- %(mark)s -->
<script>
/* One by One (IO patch): this front flips itself; N does nothing until the back is up. */
(function () {
  window.ioOboNext = null;
  var stay = window.ioOboNoFlip;
  window.ioOboNoFlip = false;
  if (stay || !document.querySelector('#io-overlay img[src*="-obo-"], #io-overlay img[src*="-rnd-"]')) return;
  if (!window.pycmd && !window.showAnswer) return;
  var qa = document.getElementById('qa');
  if (qa) {
    qa.style.display = 'none';                      /* no flash of the front */
    setTimeout(function () { qa.style.removeProperty('display'); }, 800);
  }
  if (window.pycmd) pycmd('ans'); else showAnswer();
})();
</script>
<!-- /io-obo -->
""" % {"mark": MARK}


def _put(text, snippet, before):
    """text with the snippet (replacing any older io-obo block), placed before
    the first `before` marker found, else before the final {{/Image}}, else at the end."""
    text = _BLOCK.sub("", text or "")
    for b in before:
        i = text.find(b)
        if i >= 0:
            return text[:i] + snippet + text[i:]
    i = text.rfind("{{/Image}}")
    if i >= 0:
        return text[:i] + snippet + text[i:]
    return text.rstrip("\n") + "\n" + snippet


def patch_back(text):
    return _put(text, BACK_SNIPPET, ['<button id="io-revl-btn"'])


def patch_front(text):
    return _put(text, FRONT_SNIPPET, [])


def is_current(text):
    return MARK in (text or "")
