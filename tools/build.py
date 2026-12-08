#!/usr/bin/env python3
"""Build the static site in public/ from data/stories.json (written by tools/parse.py).

    python3 tools/build.py            # pages, sitemap, 404
    python3 tools/build.py --stamp    # the same, and set "Last updated" to now
    tools/index.sh                    # the search index (run after every build)

Photos and videos are not built here: they are copies of Wayback Machine captures kept in public/media/
(data, not tracked in the repository; see README.md). data/media-manifest.tsv lists the photos that were copied
(tools/media_manifest.py writes it); a photo that is not in it is replaced by a short note on the page. A video is
shown only when its file is listed in data/videos-copied.txt.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.parse
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rebuilt_strip  # noqa: E402  (a copy of usaid-rebuilt/shared/rebuilt_strip.py; never edit it here)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
KEY = "usaid-stories"
TITLE = "USAID Stories, Rebuilt"
HOST = "https://wayback-labs.sf.archive.org"
LIVE = HOST + "/usaid-stories/"
DESC = (
    "The 59 photo and video stories USAID published at stories.usaid.gov from 2015 to 2021, rebuilt from copies "
    "saved by the Wayback Machine. USAID retired that site in autumn 2023."
)
A11Y = ""  # the accessibility statement; filled in only after the checks pass
MONTHS = "January February March April May June July August September October November December".split()
GROUPS = [("region", "Region", "regions"), ("priority", "Priority", "priorities"), ("focus", "Focus", "focus areas")]
PHOTO_FIRST = ("intro", "fullscreen_background_image_with_text", "large_hero_image_with_white_text_box_below")

e = html.escape
written = []

# The bar comes from rebuilt_strip.py unchanged. It writes its links as paths on the studio ("/usaid-rebuilt/");
# on these static pages they are written out as full addresses, so every link in a page names where it goes
# and the link check does not take them for files of this repository.
BAR = rebuilt_strip.html(KEY).replace('href="/', 'href="%s/' % HOST)


def day(iso):
    y, m, d = int(iso[:4]), int(iso[5:7]), int(iso[8:10])
    return "%s %d, %d" % (MONTHS[m - 1], d, y)


def capture_day(ts):
    return "%s %d, %s" % (MONTHS[int(ts[4:6]) - 1], int(ts[6:8]), ts[:4])


def wayback(ts, url):
    return "https://web.archive.org/web/%s/%s" % (ts, url)


def media_rel(src):
    """public/media path for a photo address on stories.usaid.gov, or '' when no copy of it was saved."""
    p = urllib.parse.urlsplit(src.strip())
    path = urllib.parse.unquote(p.path)
    if p.netloc != "stories.usaid.gov" or not path.startswith("/wp-content/uploads/"):
        return ""
    rel = "media" + path[len("/wp-content/uploads") :]
    return rel if rel in SIZES else ""


def size_of(rel):
    """Width and height attributes from data/media-manifest.tsv."""
    wh = SIZES.get(rel)
    return ' width="%d" height="%d"' % wh if wh else ""


def url_path(rel):
    return urllib.parse.quote(rel)


def fix_links(fragment, story, R):
    """Links inside a story: other stories open here; everything else opens the Wayback Machine's copy from
    about the time the story was published."""

    def one(m):
        href = html.unescape(m.group(1))
        s = re.match(r"https?://stories\.usaid\.gov/([a-z0-9-]+)/?$", href)
        if s and s.group(1) in BY_SLUG:
            return '<a href="%s%s/">' % (R, s.group(1))
        if href.startswith("mailto:"):
            return '<a href="%s">' % e(href, quote=True)
        when = story["published"][:10].replace("-", "") or story["capture"][:8]
        return '<a href="%s">' % e(wayback(when, href), quote=True)

    return re.sub(r'<a href="([^"]*)">', one, fragment)


# ---------------------------------------------------------------- page shell


def shell(rel, title, desc, body, wide=False):
    """Write public/<rel>index.html. `rel` is '' for the front page, otherwise a folder path ending in '/'."""
    R = "../" * rel.count("/")
    full = title if title == TITLE else "%s | %s" % (title, TITLE)
    nav = [
        ("", "Stories"),
        ("browse/", "Browse"),
        ("places/", "Places"),
        ("search/", "Search"),
        ("about/", "About"),
    ]
    links = "".join(
        '<li><a href="%s%s"%s>%s</a></li>' % (R, href or ("./" if not R else ""), ' aria-current="page"' if href == rel else "", name)
        for href, name in nav
    )
    subject = urllib.parse.quote(TITLE, safe="")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc, quote=True)}">
<link rel="canonical" href="{LIVE}{url_path(rel)}">
<link rel="stylesheet" href="{R}style.css">
{rebuilt_strip.css_tag()}
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
{BAR}
<header class="site">
<div class="in">
<a class="ia" href="https://archive.org/"><img src="{R}img/internet-archive.png" alt="Internet Archive" width="36" height="36"></a>
<a class="name" href="{R or './'}">{e(TITLE)}</a>
<nav aria-label="This site"><ul>{links}</ul></nav>
</div>
<p class="notice"><span class="in">USAID retired stories.usaid.gov in autumn 2023. This is a rebuild from copies saved by the <a href="https://web.archive.org/">Wayback Machine</a>, not a USAID website. <a href="{R}about/">About this rebuild</a></span></p>
</header>
<main id="main"{' class="wide"' if wide else ''}>
{body}
</main>
<footer class="site">
<div class="in">
<p>A Wayback Machine Labs experiment, Internet Archive. Not an official USAID or U.S. government website.</p>
<p>Feedback? <a href="mailto:info@archive.org?subject={subject}">Email us</a></p>
<p>This site was made by Claude, an AI model made by Anthropic, working in Claude Code at the direction of Mark Graham (Internet Archive). <a href="{R}about/#who">Who did what</a></p>
{('<p>' + A11Y + '</p>') if A11Y else ''}
<p>Last updated <time datetime="{NOW.isoformat(timespec='minutes')}">{STAMP}</time></p>
</div>
</footer>
</body>
</html>
"""
    out = os.path.join(PUB, rel, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    written.append(rel)


# ---------------------------------------------------------------- pieces


def cards(stories, R, level="h2"):
    out = ['<ul class="cards">']
    for s in stories:
        cover = media_rel(s.get("cover_small") or "") or media_rel(s.get("cover") or "") or s.get("lead", "")
        img = '<img src="%s%s" alt=""%s loading="lazy">' % (R, url_path(cover), size_of(cover)) if cover else '<span class="noimg"></span>'
        where = ", ".join(NAMES[c][1] for c in s["categories"] if NAMES.get(c, [""])[0] == "region")
        out.append(
            f'<li><a href="{R}{s["slug"]}/">{img}<{level} class="t">{e(s["title"])}</{level}></a>'
            f'<p class="s">{e(s["subtitle"])}</p><p class="m">{s["published"][:4]}{" · " + e(where) if where else ""}</p></li>'
        )
    out.append("</ul>")
    return "\n".join(out)


ALT = {}  # photo path -> description written for it (data/alt.json)
NEED = set()  # photos still on the generic description (data/alt-needed.tsv)


def figure_grid(photos, story, R, counter):
    figs = []
    for src in photos:
        rel = media_rel(src)
        counter[0] += 1
        if not rel:
            figs.append('<p class="nophoto">A photo shown here on the original page was not saved.</p>')
            continue
        NEED.add(rel)
        alt = ALT.get(rel) or "Photo %d of %d from “%s”" % (counter[0], story["n_photos"], story["title"])
        figs.append('<img src="%s%s" alt="%s"%s loading="lazy">' % (R, url_path(rel), e(alt, quote=True), size_of(rel)))
    if not figs:
        return ""
    return '<div class="photos n%d">%s</div>' % (min(len(figs), 4), "".join(figs))


def text_items(items, story, R):
    out, in_list = [], False
    for it in items:
        if it["t"] == "li":
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>%s</li>" % fix_links(it["html"], story, R))
            continue
        if in_list:
            out.append("</ul>")
            in_list = False
        if it["t"] == "h":
            out.append("<h2>%s</h2>" % re.sub(r"</?a[^>]*>", "", it["html"]))
        elif it["t"] == "p":
            out.append("<p>%s</p>" % fix_links(it["html"], story, R))
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def video_figure(vid, lead, R):
    """The player for one saved video, with a caption that says which copy it is and whether it has sound."""
    v = VIDEOS[vid]
    src = "%smedia/video/%s.%s" % (R, vid, v["ext"])
    kind = "video/webm" if v["ext"] == "webm" else "video/mp4"
    what = "%d MB, %d seconds, %dp" % (round(v["bytes"] / 1e6), v["seconds"], v["height"])
    quiet = (
        "<strong>This copy has no sound.</strong> It is the only copy of this video the Wayback Machine saved; it saved it as a video-only file, "
        "without the sound track. "
        if not v["sound"]
        else ""
    )
    return (
        '<figure class="video" data-pagefind-ignore><video controls preload="metadata"><source src="%s" type="%s"></video>'
        "<figcaption>%s%sThis copy was saved by the Wayback Machine on %s (%s). <a href=\"%s\">Open the video file</a>. "
        "Captions and a description of the pictures are not part of the saved file.</figcaption></figure>"
        % (src, kind, lead, quiet, capture_day(v["ts"]), what, src)
    )


def story_page(s):
    R = "../"
    cats = {g: [c for c in s["categories"] if NAMES.get(c, [""])[0] == g] for g, _, _ in GROUPS}
    tags = []
    for g, label, _ in GROUPS:
        if cats[g]:
            tags.append("<dt>%s</dt><dd>%s</dd>" % (label, ", ".join('<a href="%s%s/%s/">%s</a>' % (R, g, c, e(NAMES[c][1])) for c in cats[g])))
    if s.get("countries"):
        tags.insert(0, "<dt>%s</dt><dd>%s</dd>" % ("Country" if len(s["countries"]) == 1 else "Countries", ", ".join('<a href="%scountry/%s/">%s</a>' % (R, c["slug"], e(c["name"])) for c in s["countries"])))
    counter = [0]
    body = ['<article data-pagefind-body>', '<header class="story-head">']
    body.append('<p class="kicker"><a href="%s">USAID Stories</a> · <a href="%syear/%s/">%s</a></p>' % (R, R, s["published"][:4], s["published"][:4]))
    body.append('<h1>%s</h1>' % e(s["title"]))
    if s["subtitle"]:
        body.append('<p class="deck">%s</p>' % e(s["subtitle"]))
    body.append('<p class="pub">Published by USAID on <time datetime="%s">%s</time></p>' % (s["published"][:10], day(s["published"])))
    body.append("</header>")
    panels = list(s["panels"])
    if panels and panels[0]["kind"].startswith("intro") and all(it["t"] == "photo" for it in panels[0]["items"]):
        body.append(figure_grid([it["src"] for it in panels[0]["items"]], s, R, counter).replace('class="photos', 'class="photos cover'))
        panels = panels[1:]
    body.append(
        '<aside class="source" aria-label="Where this page comes from" data-pagefind-ignore><p>Rebuilt from the copy of <span class="addr">%s</span> '
        'that the Wayback Machine saved on %s. <a href="%s">See the page as it was saved</a></p></aside>'
        % (e(s["original"].replace("https://", "")), capture_day(s["capture"]), wayback(s["capture"], s["original"]))
    )
    v = VIDEOS.get(s["video"])
    early = EARLIER.get(s["slug"]) if not s["video"] else None
    if early and early["video"] in VIDEOS:
        lead = (
            "The copy of this page that the Wayback Machine saved on %s (<a href=\"%s\">see that copy</a>) showed this video from YouTube; "
            "the copy saved on %s does not. "
            % (capture_day(early["capture"]), e(wayback(early["capture"], s["original"]), quote=True), capture_day(s["capture"]))
        )
        body.append(video_figure(early["video"], lead, R))
    if v:
        body.append(video_figure(s["video"], "The video USAID published with this story on YouTube. ", R))
    elif s["video"]:
        body.append('<p class="novideo" data-pagefind-ignore>This story had a video on YouTube (<a href="%s">its page in the Wayback Machine</a>). No copy of the video file was found in the Wayback Machine.</p>' % wayback("2023", "https://www.youtube.com/watch?v=" + s["video"]))
    for p in panels:
        photos = [it["src"] for it in p["items"] if it["t"] == "photo"]
        text = text_items(p["items"], s, R)
        grid = figure_grid(photos, s, R, counter)
        if not (text or grid):
            continue
        first = p["kind"].startswith(PHOTO_FIRST)
        body.append('<section class="panel">%s</section>' % ((grid + text) if first else (text + grid)))
    if s["about"]:
        body.append('<section class="panel about-story">%s</section>' % text_items(s["about"], s, R))
    for c in s["credits"]:
        body.append('<p class="credits">%s</p>' % fix_links(c, s, R))
    if tags:
        body.append('<dl class="tags" data-pagefind-ignore>%s</dl>' % "".join(tags))
    body.append("</article>")
    rel = [BY_SLUG[x] for x in s["related"] if x in BY_SLUG]
    if rel:
        body.append('<nav class="related" aria-labelledby="rel"><h2 id="rel">Related stories</h2><p class="sub">As chosen by USAID on the original page.</p>%s</nav>' % cards(rel, R, "h3"))
    desc = s["description"] or s["subtitle"] or s["title"]
    shell(s["slug"] + "/", s["title"], desc, "\n".join(body), wide=True)


def listing(rel, title, intro, stories, crumbs=""):
    R = "../" * rel.count("/")
    body = '%s<h1>%s</h1>\n<p class="lede">%s</p>\n%s' % (crumbs, e(title), intro, cards(stories, R))
    shell(rel, title, re.sub(r"<[^>]+>", "", intro), body, wide=True)


def plural(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


# ---------------------------------------------------------------- pages


def front():
    newest = sorted(STORIES, key=lambda s: s["published"], reverse=True)
    years = sorted({s["published"][:4] for s in STORIES})
    yl = " ".join('<a href="year/%s/">%s</a>' % (y, y) for y in years)
    body = f"""<h1>{e(TITLE)}</h1>
<p class="lede">{e(DESC)}</p>
<form class="find" action="search/" role="search"><label for="q">Search the stories</label>
<input id="q" name="q" type="search" autocomplete="off"><button>Search</button></form>
<p class="yearline"><span>By year:</span> {yl} <a class="more" href="browse/">Browse by country, region, priority or focus</a></p>
<h2 class="rule">All {len(STORIES)} stories, newest first</h2>
{cards(newest, "", "h3")}
"""
    shell("", TITLE, DESC, body, wide=True)


def browse():
    parts = ["<h1>Browse the stories</h1>", '<p class="lede">USAID filed each story under a region, one or more priorities and one or more focus areas. Those groupings are kept here as USAID set them. The country lists are ours: see the note under “By country”.</p>']
    years = sorted({s["published"][:4] for s in STORIES})
    parts.append('<h2 id="year">By year published</h2><ul class="facet">%s</ul>' % "".join(
        '<li><a href="../year/%s/">%s</a> <span>%d</span></li>' % (y, y, sum(1 for s in STORIES if s["published"][:4] == y)) for y in years))
    if COUNTRIES:
        parts.append('<h2 id="country">By country</h2><p class="sub">USAID did not file stories by country. We read each story and listed the country or countries it is set in.</p><ul class="facet">%s</ul>' % "".join(
            '<li><a href="../country/%s/">%s</a> <span>%d</span></li>' % (c, e(n), len(ss)) for c, (n, ss) in sorted(COUNTRIES.items(), key=lambda kv: kv[1][0])))
    for g, label, many in GROUPS:
        items = [(c, n[1]) for c, n in NAMES.items() if n[0] == g]
        lis = []
        for c, name in items:
            k = sum(1 for s in STORIES if c in s["categories"])
            lis.append('<li><a href="../%s/%s/">%s</a> <span>%d</span></li>' % (g, c, e(name), k) if k else "<li>%s <span>0</span></li>" % e(name))
        parts.append('<h2 id="%s">By %s</h2><ul class="facet">%s</ul>' % (g, label.lower(), "".join(lis)))
    shell("browse/", "Browse the stories", "Browse USAID's stories by year, country, region, priority and focus.", "\n".join(parts))
    for y in years:
        ss = [s for s in STORIES if s["published"][:4] == y]
        listing("year/%s/" % y, "Stories published in %s" % y, "%s USAID published in %s." % (plural(len(ss), "story", "stories"), y), ss, CRUMB2)
    for g, label, many in GROUPS:
        for c, n in NAMES.items():
            ss = [s for s in STORIES if c in s["categories"]]
            if n[0] == g and ss:
                listing("%s/%s/" % (g, c), "%s: %s" % (label, n[1]), "%s USAID filed under the %s “%s”." % (plural(len(ss), "story", "stories"), label.lower(), e(n[1])), ss, CRUMB2)
    for c, (name, ss) in COUNTRIES.items():
        listing("country/%s/" % c, "Stories from %s" % name, "%s set in %s. USAID did not file stories by country; we read each story and listed the country it is set in." % (plural(len(ss), "story", "stories"), e(name)), ss, CRUMB2)


def search():
    body = """<h1>Search the stories</h1>
<form class="find" action="./" role="search"><label for="q">Search the text of all %d stories</label>
<input id="q" name="q" type="search" autocomplete="off"><button>Search</button></form>
<p id="status" role="status" aria-live="polite"></p>
<ol id="results" class="results"></ol>
<p><button id="more" type="button" hidden>Show more results</button></p>
<noscript><p>This search needs JavaScript. Without it, <a href="../">all the stories are listed on the front page</a>.</p></noscript>
<script src="../search.js" defer></script>
""" % len(STORIES)
    shell("search/", "Search", "Search the text of USAID's rebuilt stories.", body)


def not_found():
    # one file at the top of the site; its links are absolute because it can be shown at any depth
    shell("404/", "Page not found", "This page is not part of the rebuild.", '<h1>Page not found</h1>\n<p>This address is not part of the rebuild. <a href="../">See all the stories</a> or <a href="../search/">search them</a>.</p>')
    t = open(os.path.join(PUB, "404/index.html"), encoding="utf-8").read()
    t = re.sub(r'(href|src)="\.\./', r'\1="%s' % LIVE, t)
    open(os.path.join(PUB, "404.html"), "w", encoding="utf-8").write(t)
    os.remove(os.path.join(PUB, "404/index.html"))
    os.rmdir(os.path.join(PUB, "404"))
    written.remove("404/")


def sitemap():
    urls = "".join("<url><loc>%s%s</loc></url>\n" % (LIVE, url_path(r)) for r in written)
    open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)


def invalid(s):
    """Why a story record must not be used, or '' when it fits. The records come from saved web pages, so every
    field that ends up in an address or a file path is checked here, before any page is written."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", s.get("slug", "")):
        return "slug"
    if not re.match(r"\d{4}-\d{2}-\d{2}T", s.get("published", "")):
        return "date"
    if not re.fullmatch(r"\d{14}", s.get("capture", "")):
        return "capture timestamp"
    if s.get("video") and not re.fullmatch(r"[\w-]{11}", s["video"]):
        return "video"
    if any(not re.fullmatch(r"[a-z0-9-]+", c) for c in s.get("categories", [])):
        return "category"
    if not s.get("title"):
        return "title"
    return ""


def main():
    global STORIES, BY_SLUG, NAMES, SIZES, VIDEOS, EARLIER, NOW, STAMP, COUNTRIES, CRUMB2
    data = json.load(open(os.path.join(ROOT, "data/stories.json"), encoding="utf-8"))
    STORIES, NAMES = [], data["filter_names"]
    for s in data["stories"]:
        why = invalid(s)
        if why:
            print("left out, record does not fit:", s.get("slug"), "-", why)
        else:
            STORIES.append(s)
    BY_SLUG = {s["slug"]: s for s in STORIES}
    ap = os.path.join(ROOT, "data/alt.json")
    if os.path.exists(ap):
        ALT.update(json.load(open(ap, encoding="utf-8")))
    SIZES = {}
    for line in open(os.path.join(ROOT, "data/media-manifest.tsv"), encoding="utf-8"):
        rel, w, h = line.rstrip("\n").split("\t")[:3]
        if rel.startswith("media/") and ".." not in rel.split("/"):
            SIZES[rel] = (int(w), int(h))
    VIDEOS = {}
    copied = {}
    vc = os.path.join(ROOT, "data/videos-copied.txt")
    if os.path.exists(vc):
        for line in open(vc, encoding="utf-8"):
            vid, size, secs, ext, sound, height = line.split()
            if ext in ("mp4", "webm") and re.fullmatch(r"[\w-]{11}", vid):
                copied[vid] = {"bytes": int(size), "seconds": int(secs), "ext": ext, "sound": sound == "1", "height": int(height)}
    for line in open(os.path.join(ROOT, "data/videos.tsv"), encoding="utf-8"):
        vid, ts = line.split()[:2]
        if vid in copied:
            VIDEOS[vid] = dict(copied[vid], ts=ts)
    ep = os.path.join(ROOT, "data/earlier-video.json")
    EARLIER = json.load(open(ep, encoding="utf-8")) if os.path.exists(ep) else {}
    CRUMB2 = '<p class="kicker"><a href="../../">USAID Stories</a> · <a href="../../browse/">Browse</a></p>'
    cpath = os.path.join(ROOT, "data/countries.json")
    by_country = json.load(open(cpath, encoding="utf-8")) if os.path.exists(cpath) else {}
    COUNTRIES = {}
    for s in STORIES:
        s["n_photos"] = sum(1 for p in s["panels"] for it in p["items"] if it["t"] == "photo")
        lead = [media_rel(it["src"]) for p in s["panels"][:1] for it in p["items"] if it["t"] == "photo"]
        s["lead"] = lead[0] if lead else ""
        s["countries"] = []
        for name in by_country.get(s["slug"], []):
            slug = re.sub(r"[^a-z]+", "-", name.lower().replace("ô", "o").replace("’", "")).strip("-")
            s["countries"].append({"slug": slug, "name": name})
            COUNTRIES.setdefault(slug, (name, []))[1].append(s)
    stamp_file = os.path.join(ROOT, "data/last-updated.txt")
    if "--stamp" in sys.argv or not os.path.exists(stamp_file):
        open(stamp_file, "w").write(datetime.datetime.now(ZoneInfo("America/Los_Angeles")).replace(second=0, microsecond=0).isoformat() + "\n")
    NOW = datetime.datetime.fromisoformat(open(stamp_file).read().strip()).astimezone(ZoneInfo("America/Los_Angeles"))
    STAMP = "%s %d, %d, %d:%02d %s %s" % (MONTHS[NOW.month - 1], NOW.day, NOW.year, (NOW.hour % 12) or 12, NOW.minute, "AM" if NOW.hour < 12 else "PM", NOW.tzname())
    front()
    for s in STORIES:
        story_page(s)
    browse()
    search()
    import pages  # the About and Places pages (tools/pages.py)

    pages.build(sys.modules[__name__])
    not_found()
    sitemap()
    open(os.path.join(ROOT, "data/alt-needed.tsv"), "w", encoding="utf-8").write("".join(r + "\n" for r in sorted(NEED if not ALT else NEED - set(ALT))))
    print("wrote", len(written), "pages;", len(ALT), "photos with a written description")


if __name__ == "__main__":
    main()
