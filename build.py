#!/usr/bin/env python3
"""Builds the multilingual attendance policy site from translations.json.

    python3 build.py

Outputs (all in ./dist):
    site/index.html          standalone page (host this folder anywhere)
    artifact-index.html      same page without <html>/<head> wrapper (for claude.ai Artifact publishing)

Requires only python3. The logo is read from assets/logo.png.
"""
import base64, json, html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
SITE = os.path.join(DIST, "site")

data = json.load(open(os.path.join(ROOT, "translations.json"), encoding="utf-8"))
META = data["meta"]
E = html.escape

LOGO_URI = "data:image/png;base64," + base64.b64encode(
    open(os.path.join(ROOT, "assets", "logo.png"), "rb").read()).decode()

TYPING_MS = 6000   # how long the live-typing animation takes when a language is chosen

PAGE_CSS = r"""
:root {
  /* Layout: white logo strip, #0092C9 title band, language grid, then one white policy sheet that types itself out. */
  --bg:#F1F6F8; --surface:#FFFFFF; --ink:#10222C; --muted:#4D6370; --line:#D3E1E8;
  --primary:#0092C9; --on-primary:#FFFFFF; --soft:#E3F3F9; --focus:#0092C9;
  --band:#0092C9; --band-ink:#FFFFFF; --strip:#FFFFFF;
  --f-ui:"Inter","Segoe UI",system-ui,-apple-system,"Helvetica Neue",Arial,sans-serif;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg:#0A151B; --surface:#10212A; --ink:#E7F2F7; --muted:#9DB8C5; --line:#24414E;
  --primary:#3FB4E0; --on-primary:#03212D; --soft:#16303B; --focus:#3FB4E0;
  --band:#0B6F96; color-scheme: dark; } }
:root[data-theme="dark"] {
  --bg:#0A151B; --surface:#10212A; --ink:#E7F2F7; --muted:#9DB8C5; --line:#24414E;
  --primary:#3FB4E0; --on-primary:#03212D; --soft:#16303B; --focus:#3FB4E0;
  --band:#0B6F96; color-scheme: dark; }
body { background:var(--bg); color:var(--ink); font-family:var(--f-ui); font-size:16px; line-height:1.55; margin:0; }
* { box-sizing:border-box; }
.wrap { max-width:60rem; margin-inline:auto; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }
.brandbar { background:var(--strip); margin-top:calc(-1 * env(safe-area-inset-top, 0px)); padding-top:env(safe-area-inset-top, 0px); }
.brandbar .wrap { padding-block:.85rem; }
.logo { display:block; height:3.75rem; width:auto; max-width:100%; }
.band { background:var(--band); color:var(--band-ink); }
.band .wrap { padding-block:1.75rem 1.6rem; }
h1 { font-size:clamp(1.55rem, 5.2vw, 2.4rem); line-height:1.15; letter-spacing:.01em; margin:0 0 .7rem; font-weight:700; text-wrap:balance; }
.lead { margin:0; font-size:1.15rem; font-weight:500; max-width:42rem; }
main { padding-block:1.5rem 2.5rem; }
.langs-title { font-size:.8rem; font-weight:600; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); margin:0 0 .6rem; }
.langs { display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:.6rem; margin:0 0 1.5rem; padding:0; list-style:none; }
@media (min-width:36rem) { .langs { grid-template-columns:repeat(4, minmax(0,1fr)); } }
.langs button { width:100%; min-height:4rem; text-align:center; background:var(--surface); color:var(--ink); border:1.5px solid var(--line); border-radius:.6rem; padding:.55rem .5rem; cursor:pointer; font:inherit; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:.1rem; }
.langs button:hover { border-color:var(--primary); }
.langs button .nat { font-size:1.2rem; font-weight:600; line-height:1.3; }
.langs button .eng { font-size:.82rem; color:var(--muted); font-family:var(--f-ui); }
.langs button[aria-pressed="true"] { background:var(--primary); color:var(--on-primary); border-color:var(--primary); }
.langs button[aria-pressed="true"] .eng { color:inherit; font-weight:600; }
button:focus-visible, a:focus-visible { outline:3px solid var(--focus); outline-offset:2px; }
.sheet { background:var(--surface); border:1px solid var(--line); border-radius:.75rem; padding:clamp(1.1rem, 4vw, 2.25rem); }
.sheet-head { margin-bottom:1.25rem; }
.sheet-head h2 { margin:0; font-size:clamp(1.3rem, 4.2vw, 1.8rem); line-height:1.3; color:var(--ink); min-width:0; }
dl.meta { display:grid; grid-template-columns:max-content minmax(0,1fr); gap:.35rem 1.25rem; margin:0 0 1.5rem; padding:1rem 0; border-block:1px solid var(--line); font-size:.95rem; }
dl.meta dt { color:var(--muted); font-weight:600; }
dl.meta dd { margin:0; overflow-wrap:anywhere; }
.salute { font-weight:600; margin:0 0 .5rem; }
.sheet p { margin:0 0 1rem; max-width:44rem; }
.sheet h3 { font-size:1.15rem; margin:1.8rem 0 .6rem; padding:.45rem .8rem; background:var(--soft); border-radius:.4rem; color:var(--ink); line-height:1.35; }
.sheet ul { margin:0; padding-inline-start:1.3rem; max-width:44rem; }
.sheet li { margin-bottom:.6rem; padding-inline-start:.2rem; }
.closing { margin-top:1.8rem; font-weight:700; }
.sign .n { font-weight:700; margin:0; direction:ltr; text-align:start; }
.sheet[dir="rtl"] .sign .n { text-align:right; }
.sign p { margin:0 0 .15rem; }
.caret { display:inline-block; width:2px; height:1.05em; margin-inline-start:2px; vertical-align:text-bottom; background:var(--primary); animation:blink 1s steps(1) infinite; }
@keyframes blink { 50% { opacity:0; } }
.skip { position:fixed; z-index:20; bottom:calc(env(safe-area-inset-bottom, 0px) + 16px); inset-inline-end:max(16px, env(safe-area-inset-right, 0px), env(safe-area-inset-left, 0px)); min-height:2.9rem; padding:.65rem 1.25rem; border:0; border-radius:999px; background:var(--primary); color:var(--on-primary); font:700 1.05rem var(--f-ui); cursor:pointer; box-shadow:0 4px 14px rgba(0,0,0,.28); }
footer { color:var(--muted); font-size:.85rem; padding-block:0 2rem; }
footer p { margin:0 0 .3rem; }
[lang="ar"] { font-family:"Noto Naskh Arabic","Segoe UI","Geeza Pro",Tahoma,serif; }
[lang="ur"] { font-family:"Noto Nastaliq Urdu","Jameel Noori Nastaleeq","Noto Naskh Arabic",Tahoma,serif; line-height:2.2; }
[lang="hi"], [lang="ne"] { font-family:"Noto Sans Devanagari","Nirmala UI",Mangal,"Kohinoor Devanagari",sans-serif; }
[lang="bn"] { font-family:"Noto Sans Bengali","Nirmala UI",Vrinda,"Kohinoor Bangla",sans-serif; }
[lang="ta"] { font-family:"Noto Sans Tamil","Nirmala UI",Latha,"Tamil Sangam MN",sans-serif; }
[lang="si"] { font-family:"Noto Sans Sinhala","Nirmala UI","Iskoola Pota","Sinhala Sangam MN",sans-serif; }
[lang="hi"], [lang="ne"], [lang="bn"], [lang="ta"], [lang="si"] { line-height:1.75; }
"""

FONTS_LINK = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700'
              '&family=Noto+Naskh+Arabic:wght@400;700&family=Noto+Nastaliq+Urdu:wght@400;700'
              '&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Sans+Bengali:wght@400;600;700'
              '&family=Noto+Sans+Tamil:wght@400;600;700&family=Noto+Sans+Sinhala:wght@400;600;700&display=swap">')

PAGE_JS = r"""
(function () {
  var DATA = JSON.parse(document.getElementById('policy-data').textContent);
  var L = DATA.languages, M = DATA.meta, TYPING_MS = __TYPING_MS__;
  var byCode = {}; L.forEach(function (l) { byCode[l.code] = l; });
  var grid = document.getElementById('lang-grid');
  var sheet = document.getElementById('sheet');
  var skipBtn = document.getElementById('skip');
  var reduceMotion = false;
  try { reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
  var segmenter = null;
  try { if (typeof Intl !== 'undefined' && Intl.Segmenter) { segmenter = new Intl.Segmenter(undefined, { granularity: 'grapheme' }); } } catch (e) {}
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  // Split into user-perceived characters so letters with marks (Indic scripts, Arabic) are typed whole.
  function graphemes(t) {
    if (segmenter) { return Array.from(segmenter.segment(t), function (s) { return s.segment; }); }
    return Array.from(t);
  }
  L.forEach(function (l) {
    var li = el('li'); var b = el('button'); b.type = 'button'; b.dataset.code = l.code;
    var n = el('span', 'nat', l.native); n.lang = l.code;
    b.appendChild(n); b.appendChild(el('span', 'eng', l.name));
    b.addEventListener('click', function () { show(l.code, true); });
    li.appendChild(b); grid.appendChild(li);
  });

  var typeToken = 0;
  function stopTyping() { typeToken++; skipBtn.hidden = true; skipBtn.onclick = null; sheet.style.minHeight = ''; sheet.removeAttribute('aria-busy'); }

  // Live typing: the sheet is built in full, then its text is emptied and typed back in reading order.
  function typeSheet(l) {
    var token = ++typeToken;
    var walker = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT, null);
    var items = [], total = 0, n;
    while ((n = walker.nextNode())) {
      var t = n.nodeValue; if (!t.trim()) { continue; }
      var segs = graphemes(t);
      items.push({ node: n, unit: n.parentNode, full: t, segs: segs, from: total }); total += segs.length;
    }
    if (!total) { return; }
    sheet.style.minHeight = sheet.offsetHeight + 'px';   // keep the final height so nothing jumps while typing
    sheet.setAttribute('aria-busy', 'true');
    items.forEach(function (it) { it.node.nodeValue = ''; it.unit.style.visibility = 'hidden'; });
    var caret = el('span', 'caret'); caret.setAttribute('aria-hidden', 'true');
    var cur = -1, t0 = null;
    function finish() {
      items.forEach(function (it) { it.node.nodeValue = it.full; it.unit.style.visibility = ''; });
      if (caret.parentNode) { caret.parentNode.removeChild(caret); }
      stopTyping();
    }
    skipBtn.textContent = l.showAll || 'Show full text'; skipBtn.lang = l.code; skipBtn.dir = l.dir; skipBtn.hidden = false;
    skipBtn.onclick = function () { if (token === typeToken) { finish(); } };
    function frame(now) {
      if (token !== typeToken) { return; }
      if (t0 === null) { t0 = now; }
      var k = Math.floor(total * (now - t0) / TYPING_MS);
      if (k >= total) { finish(); return; }
      while (cur + 1 < items.length && items[cur + 1].from <= k) {
        if (cur >= 0) { items[cur].node.nodeValue = items[cur].full; }
        cur++; items[cur].unit.style.visibility = '';
      }
      var it = items[cur];
      it.node.nodeValue = it.segs.slice(0, k - it.from).join('');
      it.unit.appendChild(caret);
      window.requestAnimationFrame(frame);
    }
    window.requestAnimationFrame(frame);
  }

  function show(code, user) {
    var l = byCode[code] || byCode.en; code = l.code;
    stopTyping();
    Array.prototype.forEach.call(grid.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', b.dataset.code === code ? 'true' : 'false'); });
    try { if (location.hash !== '#' + code) { history.replaceState(null, '', '#' + code); } } catch (e) { try { location.hash = code; } catch (e2) {} }
    sheet.textContent = ''; sheet.lang = l.code; sheet.dir = l.dir;
    var head = el('div', 'sheet-head'); head.appendChild(el('h2', null, l.title)); sheet.appendChild(head);
    var dl = el('dl', 'meta');
    [['date', l.dateValue], ['ref', M.ref], ['from', l.fromValue], ['to', l.toValue], ['cc', l.ccValue], ['subject', l.subject]].forEach(function (r) {
      dl.appendChild(el('dt', null, l.labels[r[0]])); dl.appendChild(el('dd', null, r[1]));
    });
    sheet.appendChild(dl);
    sheet.appendChild(el('p', 'salute', l.salutation));
    sheet.appendChild(el('p', null, l.intro));
    l.sections.forEach(function (s) {
      sheet.appendChild(el('h3', null, s.heading));
      if (s.bullets) { var ul = el('ul'); s.bullets.forEach(function (b) { ul.appendChild(el('li', null, b)); }); sheet.appendChild(ul); }
      else { sheet.appendChild(el('p', null, s.paragraph)); }
    });
    sheet.appendChild(el('p', 'closing', l.closing));
    var sg = el('div', 'sign'); sg.appendChild(el('p', null, l.regards)); sg.appendChild(el('p', 'n', l.signName)); sg.appendChild(el('p', null, l.signRole)); sheet.appendChild(sg);
    if (user) {
      try { sheet.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) {}
      if (!reduceMotion) { typeSheet(l); }
    }
  }
  function fromHash() { var c = (location.hash || '').replace('#', ''); show(byCode[c] ? c : 'en', false); }
  window.addEventListener('hashchange', fromHash);
  fromHash();
})();
""".replace("__TYPING_MS__", str(TYPING_MS))


def page_body():
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<header>
<div class="brandbar"><div class="wrap"><img class="logo" src="{LOGO_URI}" alt="{E(META['company'])}"></div></div>
<div class="band"><div class="wrap">
  <h1>EMPLOYEE ATTENDANCE &amp; OVERTIME POLICY</h1>
  <p class="lead">Please select your preferred language to read the company policy.</p>
</div></div>
</header>
<main><div class="wrap">
  <p class="langs-title" id="langs-title">Select language</p>
  <ul class="langs" id="lang-grid" aria-labelledby="langs-title"></ul>
  <article class="sheet" id="sheet"></article>
  <button class="skip" id="skip" type="button" hidden></button>
</div></main>
<footer><div class="wrap">
  <p>Ref. {E(META['ref'])} &middot; Version {E(META['version'])}</p>
  <p>The English version is the original and authoritative policy text.</p>
</div></footer>
<script id="policy-data" type="application/json">{payload}</script>
<script>{PAGE_JS}</script>"""


def build_pages():
    os.makedirs(SITE, exist_ok=True)
    title = "Attendance and Overtime Policy"
    head_common = (f"<title>{title}</title>\n"
                   '<meta name="claude:viewport-fit-sides" content="cover">\n'
                   f"{FONTS_LINK}\n<style>{PAGE_CSS}</style>\n")
    body = page_body()
    open(os.path.join(DIST, "artifact-index.html"), "w", encoding="utf-8").write(head_common + body)
    standalone = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                  '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
                  + head_common + "</head><body>\n" + body + "\n</body></html>")
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(standalone)
    print("pages written")


if __name__ == "__main__":
    os.makedirs(DIST, exist_ok=True)
    build_pages()
