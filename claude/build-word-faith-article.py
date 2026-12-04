"""Build articles/word-faith-movement-hebrews-11-1.html (ticket 179).

Reads claude/word-faith-body.html, where {{Book ch:v}} becomes a WEB verse-popup link
(text taken from bible/web/<book>.json) and {{fn:N}} becomes a footnote reference.
Head and footer come from articles/oneness-pentecostalism-and-john-17.html, the other
TH640 article, so the page carries the current nav, loaders and favicon block.

Run from the repo root:  py claude/build-word-faith-article.py [lean]
"""
import html, json, re, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "word-faith-movement-hebrews-11-1"
DATE = "2026-12-04"            # change to the real publish date before pushing
BYLINE_DATE = "12/4/26"
TITLE = "Examining the Faith of the Word-Faith Movement"
SUBTITLE = "Kenneth Copeland calls faith a force. Scripture calls it being persuaded."
DESC = ("Kenneth Copeland teaches faith as a force released for health and wealth. "
        "Romans 4, Acts 17 and Hebrews 11:1 show faith is persuasion.")
IMG = "raphael-paul-athens"
IMG_ALT = ("Raphael, St Paul Preaching at Athens (c. 1515): Paul stands on the steps "
           "with raised arms before a crowd of listeners in Athens")

def amp(s):
    """Escape for attributes and titles the way the other articles do."""
    return s.replace("&", "&amp;").replace("’", "&#8217;").replace("—", "&#8212;")

BOOKS = {"1 Peter": "1-peter", "1 John": "1-john"}
def verse_text(ref):
    m = re.match(r"(.+?) (\d+):(\d+)(?:-(\d+))?$", ref)
    book, ch, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    fname = BOOKS.get(book, book.lower().replace(" ", "-"))
    data = json.loads((ROOT / "bible" / "web" / f"{fname}.json").read_text(encoding="utf-8"))
    vs = data["c"][ch - 1][a - 1:int(b or a)]
    assert vs, ref
    return " ".join(vs)

def scripture(m):
    ref = m.group(1)
    q = urllib.parse.quote(ref.replace("-", "-"))
    text = html.escape(verse_text(ref), quote=True)
    label = ref.replace("-", "&#8211;")
    return (f'<a class="scripture-ref" href="https://www.biblegateway.com/passage/?search={q}'
            f'&amp;version=WEB" target="_blank" rel="noopener" data-ref="{ref}" '
            f'data-verse="{text}">{label}</a>')

def fnref(m):
    n = m.group(1)
    return f'<sup><a href="#fn{n}" id="ref{n}">{n}</a></sup>'

VARIANT = sys.argv[1] if len(sys.argv) > 1 else ""   # "lean" = the paper as graded, plus fixes
body = (ROOT / "claude" / f"word-faith-body{'-' + VARIANT if VARIANT else ''}.html").read_text(encoding="utf-8")
body = re.sub(r"\{\{fn:(\d+)\}\}", fnref, body)
body = re.sub(r"\{\{([1-3]?\s?[A-Z][a-z]+ \d+:\d+(?:-\d+)?)\}\}", scripture, body)
assert "{{" not in body, re.findall(r"\{\{[^}]*\}\}", body)

notes = (ROOT / "claude" / f"word-faith-notes{'-' + VARIANT if VARIANT else ''}.html").read_text(encoding="utf-8").strip().splitlines()
notes = [n.strip() for n in notes if n.strip()]
used = sorted({int(x) for x in re.findall(r'id="ref(\d+)"', body)})
assert used == list(range(1, len(notes) + 1)), (used, len(notes))
fn_html = "\n".join(f'        <li id="fn{i}">{t} <a href="#ref{i}">&#8617;</a></li>'
                    for i, t in enumerate(notes, 1))

tmpl = (ROOT / "articles" / "oneness-pentecostalism-and-john-17.html").read_text(encoding="utf-8")
nl = "\r\n" if "\r\n" in tmpl else "\n"
tmpl = tmpl.replace("\r\n", "\n")
head, rest = tmpl.split("  <!-- ARTICLE HERO IMAGE -->", 1)
foot = rest[rest.index("  </article>"):]
nav_start = head.index("<body")
head_meta, head_body = head[:nav_start], head[nav_start:]

T = amp(TITLE)
D = DESC
url = f"https://whosoeverbelieves.com/articles/{SLUG}"
og = f"https://whosoeverbelieves.com/images/opt/{IMG}-og.jpg"
meta = head_meta
reps = [
    (r"<title>.*?</title>", f"<title>{T} &#8212; Free Grace Blog</title>"),
    (r'(<meta name="description" content=")[^"]*', rf"\g<1>{D}"),
    (r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{D}"),
    (r'(<meta name="twitter:description" content=")[^"]*', rf"\g<1>{D}"),
    (r'(<link rel="canonical" href=")[^"]*', rf"\g<1>{url}"),
    (r'(<meta property="og:url" content=")[^"]*', rf"\g<1>{url}"),
    (r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{T} &#8212; Free Grace Blog"),
    (r'(<meta name="twitter:title" content=")[^"]*', rf"\g<1>{T} &#8212; Free Grace Blog"),
    (r'(<meta property="og:image" content=")[^"]*', rf"\g<1>{og}"),
    (r'(<meta name="twitter:image" content=")[^"]*', rf"\g<1>{og}"),
    (r'(<meta property="og:image:alt" content=")[^"]*', rf"\g<1>{IMG_ALT}"),
    (r'(<meta property="article:published_time" content=")[^"]*', rf"\g<1>{DATE}"),
    (r'("headline": ")[^"]*', rf"\g<1>{T}"),
    (r'("description": ")[^"]*', rf"\g<1>{D}"),
    (r'("mainEntityOfPage": ")[^"]*', rf"\g<1>{url}"),
    (r'("image": \[\s*")[^"]*', rf"\g<1>{og}"),
    (r'("datePublished": ")[^"]*', rf"\g<1>{DATE}"),
    (r'("dateModified": ")[^"]*', rf"\g<1>{DATE}"),
    (r'("position": 3,\s*"name": ")[^"]*', rf"\g<1>{T}"),
    (r'("position": 3,\s*"name": "[^"]*",\s*"item": ")[^"]*', rf"\g<1>{url}"),
]
for pat, rep in reps:
    meta, n = re.subn(pat, rep, meta, flags=re.S)
    assert n >= 1, pat
assert "oneness" not in meta.lower() and "mantegna" not in meta, "template leftovers in head"

page = meta + head_body + f"""  <!-- ARTICLE HERO IMAGE -->
  <figure class="article-hero">
    <img src="../images/opt/{IMG}-1100.webp" srcset="../images/opt/{IMG}-800.webp 800w, ../images/opt/{IMG}-1100.webp 1100w" sizes="(max-width: 940px) 100vw, 940px" alt="{IMG_ALT}" decoding="async" />
  </figure>
  <!-- ARTICLE HEADER -->
  <div class="article-header">
    <h1 class="article-title">{T}</h1>
    <p class="article-subtitle">{amp(SUBTITLE)}</p>
    <div class="article-byline">
      <span>Jonathan Crow</span>
      <span><time datetime="{DATE}">{BYLINE_DATE}</time></span>
    </div>
  </div>

  <article class="article-body">

{body.rstrip()}

    <!-- RELATED ARTICLE CTA -->
    <p class="plan-cta">Want to see how Abraham&#8217;s faith fits the whole story of Scripture? <a href="/bible-reading-plans">Start a Bible reading plan today</a>.</p>

    <!-- FOOTNOTES -->
    <div class="footnotes">
      <hr />
      <ol>
{fn_html}
      </ol>
    </div>

""" + foot
assert "Oneness" not in page.split("<!-- FOOTNOTES -->")[0].split("<article")[1]
out = ROOT / "articles" / f"{SLUG}.html"
out.write_bytes(page.replace("\n", nl).encode("utf-8"))
print("wrote", out, len(page), "chars; footnotes", len(notes), "; line endings", repr(nl))
