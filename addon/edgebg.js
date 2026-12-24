(function () {
  function edgeColor(img) {
    try {
      var w = img.naturalWidth, h = img.naturalHeight;
      if (!w || !h) return null;
      var c = document.createElement('canvas');
      c.width = w; c.height = h;
      var ctx = c.getContext('2d');
      ctx.drawImage(img, 0, 0);
      var t = Math.max(2, Math.round(Math.min(w, h) * 0.035));
      var r = 0, g = 0, b = 0, n = 0;
      function band(x, y, bw, bh) {
        bw = Math.min(bw, w - x); bh = Math.min(bh, h - y);
        if (bw <= 0 || bh <= 0) return;
        var d = ctx.getImageData(x, y, bw, bh).data;
        var step = 4 * Math.max(1, Math.round(Math.sqrt(bw * bh / 1500)));
        for (var i = 0; i < d.length; i += step) {
          if (d[i + 3] === 0) continue;
          r += d[i]; g += d[i + 1]; b += d[i + 2]; n++;
        }
      }
      band(0, 0, w, t); band(0, h - t, w, t);
      band(0, 0, t, h); band(w - t, 0, t, h);
      if (!n) return null;
      return [Math.round(r / n), Math.round(g / n), Math.round(b / n)];
    } catch (e) { return null; }
  }
  function paint() {
    var img = document.querySelector('#io-original img');
    if (!img) return;
    var rgb = edgeColor(img);
    if (!rgb) return;
    var col = 'rgb(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ')';
    var lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2];
    document.body.style.setProperty('background-color', col, 'important');
    document.body.style.setProperty('color', lum > 140 ? '#000' : '#fff', 'important');
  }
  function go() {
    var img = document.querySelector('#io-original img');
    if (!img) return;                       // not an IO card — do nothing
    if (img.complete && img.naturalWidth) paint();
    else img.addEventListener('load', paint);
    setTimeout(paint, 0);                    // run after Freshness's synchronous repaint
    setTimeout(paint, 80);                   // and once more, to be safe
  }
  go();
})();
