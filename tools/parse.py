#!/usr/bin/env python3
"""Read the saved story pages (raw/pages/*.html) and write data/stories.json.

Each story on stories.usaid.gov was a pile of full-screen panels: a photo set as a CSS background, a heading and a
few paragraphs, moved by a scrolling script. This reads the panels in the order they appear in the saved page and
keeps, for each one, its headings, its paragraphs and the addresses of its photos. Nothing is added: a panel with
no text stays a panel of photos, and a photo with no description in the saved page gets none here.

It also reads the site's own story list, which sat in a script on the saved /stories/ page (title, subtitle,
priority, region and focus for each story), and the capture each page came from (data/captures.tsv).

    python3 tools/parse.py
"""
import glob
import html
import json
import os
import re
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_PAGES = {"stories", "about", "priorities", "usaidmap", "video"}
BLOCKS = {"p", "h1", "h2", "h3", "h4", "h5", "li", "blockquote"}
INLINE = {"em": "em", "i": "em", "strong": "strong", "b": "strong", "sup": "sup", "sub": "sub"}
VOID = {"img", "br", "hr", "input", "meta", "link", "source", "area", "base", "col", "embed", "param", "track", "wbr"}


def absolute(u):
    u = html.unescape(u or "").strip().strip("'\"")
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("/"):
        return "https://stories.usaid.gov" + u
    return u


class Story(HTMLParser):
    """Walks the panel pile and collects, panel by panel, what a reader would see."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.panels = []
        self.panel = None
        self.stack = []  # (tag, classes) of open elements inside the pile
        self.buf = None  # {"t": "p"|"h"|"li", "level": n, "parts": [...]}
        self.inline = []
        self.skip = 0  # inside <form>, <script>, <style>

    # --- helpers
    def in_class(self, name):
        return any(name in c for _, c in self.stack)

    def flush(self):
        b, self.buf = self.buf, None
        if not b or self.panel is None:
            return
        for tag in reversed(self.inline):
            b["parts"].append("</%s>" % tag)
        self.inline = []
        text = "".join(b["parts"])
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"^(<br>\s*)+|(\s*<br>)+$", "", text).strip()
        if not re.sub(r"<[^>]+>|\u200b|&nbsp;|\s", "", text):
            return
        item = {"t": b["t"], "html": text}
        if b["t"] == "h":
            item["level"] = b["level"]
        if self.in_class("photo-credits") or b.get("credits"):
            item["t"] = "credits"
        self.panel["items"].append(item)

    def start_block(self, kind, level=0):
        if self.buf and not re.sub(r"<[^>]+>|\s", "", "".join(self.buf["parts"])):
            # an empty block just opened (<h2><h2 ...>, <p><p>): keep the inner one's kind
            self.buf.update(t=kind, level=level)
            return
        self.flush()
        self.buf = {"t": kind, "level": level, "parts": [], "credits": self.in_class("photo-credits")}

    # --- parser events
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag in ("script", "style", "form"):
            self.skip += 1
        if tag == "section" and "section" in classes:
            self.flush()
            self.panel = {"cls": classes[0], "anim": a.get("data-animation", ""), "items": []}
            self.panels.append(self.panel)
            self.stack = []
        if tag not in VOID:
            self.stack.append((tag, classes))
        if self.panel is None or self.skip:
            return
        for m in re.finditer(r"background-image:\s*url\(([^)]+)\)", a.get("style") or ""):
            self.flush()
            self.panel["items"].append({"t": "photo", "src": absolute(m.group(1))})
        if tag == "img":
            src = absolute(a.get("src"))
            if "spacer" not in src and "/themes/" not in src and src:
                self.flush()
                self.panel["items"].append({"t": "photo", "src": src, "alt": (a.get("alt") or "").strip()})
        elif tag == "iframe":
            self.flush()
            self.panel["items"].append({"t": "video", "src": absolute(a.get("src") or a.get("data-src") or "")})
        elif tag in BLOCKS:
            if tag.startswith("h"):
                self.start_block("h", int(tag[1]))
            else:
                self.start_block("li" if tag == "li" else "p")
        elif tag == "br" and self.buf:
            self.buf["parts"].append("<br>")
        elif tag == "a":
            href = absolute(a.get("href"))
            if self.panel["cls"].startswith("module-more-stories"):
                self.flush()
                self.panel["items"].append({"t": "link", "href": href})
            elif self.buf is not None and href and not href.startswith("#"):
                self.buf["parts"].append('<a href="%s">' % html.escape(href, quote=True))
                self.inline.append("a")
        elif tag in INLINE and self.buf is not None:
            self.buf["parts"].append("<%s>" % INLINE[tag])
            self.inline.append(INLINE[tag])

    def handle_endtag(self, tag):
        if tag in ("script", "style", "form"):
            self.skip = max(0, self.skip - 1)
        if self.panel is not None and not self.skip:
            if tag in BLOCKS:
                self.flush()
            else:
                want = "a" if tag == "a" else INLINE.get(tag)
                if want and want in self.inline and self.buf is not None:
                    while self.inline:
                        t = self.inline.pop()
                        self.buf["parts"].append("</%s>" % t)
                        if t == want:
                            break
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.panel is None or self.skip:
            return
        if self.buf is None:
            if not data.strip():
                return
            # loose text inside a text box, outside any paragraph
            if not (self.in_class("text-content") or self.in_class("text-bottom") or self.in_class("module-15")):
                return
            self.start_block("p")
        self.buf["parts"].append(html.escape(data, quote=False))


def meta(t, name):
    m = re.search(r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']*)' % re.escape(name), t)
    return html.unescape(m.group(1)).strip() if m else ""


def text_of(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip()


def youtube_id(src):
    m = re.search(r"(?:youtube(?:-nocookie)?\.com/(?:embed/|v/|watch\?v=)|youtu\.be/)([\w-]{11})", src or "")
    return m.group(1) if m else ""


def parse_story(slug, t):
    start = t.find('id="pagepiling"')
    end = t.find("</body", start)
    p = Story()
    p.feed(t[start:end])
    p.flush()
    story = {
        "slug": slug,
        "original": "https://stories.usaid.gov/%s/" % slug,
        "published": meta(t, "article:published_time"),
        "modified": meta(t, "article:modified_time"),
        "description": meta(t, "og:description"),
        "title": "",
        "subtitle": "",
        "video": "",
        "panels": [],
        "about": [],
        "credits": [],
        "related": [],
    }
    for panel in p.panels:
        cls, items = panel["cls"], panel["items"]
        if cls.startswith("module-more-stories"):
            for it in items:
                if it["t"] == "link":
                    m = re.match(r"https?://stories\.usaid\.gov/([a-z0-9-]+)/?$", it["href"])
                    if m and m.group(1) not in SITE_PAGES and m.group(1) not in story["related"]:
                        story["related"].append(m.group(1))
            continue
        if cls.startswith("video"):
            for it in items:
                if it["t"] == "video" and not story["video"]:
                    story["video"] = youtube_id(it["src"])
                    story["video_src"] = it["src"]
            continue
        if not story["title"]:
            heads = [it for it in items if it["t"] == "h"]
            if heads:
                story["title"] = text_of(heads[0]["html"])
                rest = [it for it in items if it is not heads[0]]
                subs = [it for it in rest if it["t"] in ("p", "h")]
                if subs:
                    story["subtitle"] = text_of(subs[0]["html"])
                    rest = [it for it in rest if it is not subs[0]]
                items = rest
        credits = [it for it in items if it["t"] == "credits"]
        story["credits"] += [it["html"] for it in credits]
        items = [it for it in items if it["t"] not in ("credits", "link", "video")]
        if cls.startswith("module-15"):
            story["about"] += [it for it in items if it["t"] != "photo"]
            continue
        if items:
            story["panels"].append({"kind": panel["anim"].strip("_") or cls, "items": items})
    return story


def site_list(t):
    """The site's own list of stories, from the script on the saved /stories/ page."""
    i = t.find("postData = [")
    block = t[i : t.find("];", i)]
    out = {}
    for obj in re.findall(r"\{(.*?)\}\s*,?\s*(?=\{|$)", block[block.find("[") + 1 :], flags=re.S):
        def get(k, obj=obj):
            return html.unescape((re.search(r'%s:\s*"([^"]*)"' % k, obj) or [0, ""])[1]).strip()

        slug = get("postURL").rstrip("/").split("/")[-1]
        cats = re.findall(r'"([^"]+)"', (re.search(r"postCategories:\s*\[(.*?)\]", obj, flags=re.S) or [0, ""])[1])
        out[slug] = {
            "list_title": get("postTitle"),
            "list_subtitle": get("postSubtitle"),
            "categories": cats,
            "cover": get("postImage"),
            "cover_small": get("postImageSmall"),
        }
    # names of the filters: <ul class="stories-filter-focus"><li><a data-filter-category="slug" href="#">Name</a>
    names = {}
    for group, cls in (("focus", "focus"), ("region", "regions"), ("priority", "priority")):
        m = re.search(r'<ul class="stories-filter-%s">(.*?)</ul>' % cls, t, flags=re.S)
        for slug, name in re.findall(r'data-filter-category="([^"]+)"[^>]*>(.*?)</a>', m.group(1) if m else "", flags=re.S):
            names[slug] = [group, text_of(name)]
    return out, names


def main():
    captures = {}
    for line in open(os.path.join(ROOT, "data", "captures.tsv"), encoding="utf-8"):
        slug, ts = line.split()[:2]
        captures[slug] = ts
    listing, names = site_list(open(os.path.join(ROOT, "raw/pages/stories.html"), encoding="utf-8", errors="replace").read())
    stories = []
    for f in sorted(glob.glob(os.path.join(ROOT, "raw/pages/*.html"))):
        slug = os.path.basename(f)[:-5]
        if slug in SITE_PAGES:
            continue
        s = parse_story(slug, open(f, encoding="utf-8", errors="replace").read())
        s["capture"] = captures[slug]
        s.update(listing.get(slug, {"categories": [], "cover": "", "cover_small": ""}))
        s["listed"] = slug in listing
        stories.append(s)
    stories.sort(key=lambda s: s["published"])
    json.dump({"stories": stories, "filter_names": names}, open(os.path.join(ROOT, "data/stories.json"), "w"), ensure_ascii=False, indent=1)
    n_ph = sum(1 for s in stories for p in s["panels"] for it in p["items"] if it["t"] == "photo")
    print(len(stories), "stories;", sum(len(s["panels"]) for s in stories), "panels;", n_ph, "photos;",
          sum(1 for s in stories if s["video"]), "with a video;", len(names), "filter names")
    for s in stories:
        if not s["title"] or not s["video"] or not s["panels"]:
            print("  check:", s["slug"], "| title:", s["title"][:30], "| video:", s["video"], s.get("video_src", "")[:80], "| panels:", len(s["panels"]))


if __name__ == "__main__":
    main()
