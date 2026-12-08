"""The About page and the Places page. Called by tools/build.py, which passes itself in as `b`."""
import html
import json
import os
import re

e = html.escape


def about(b):
    S = b.STORIES
    n = len(S)
    shown = sum(1 for s in S for p in s["panels"] for it in p["items"] if it["t"] == "photo" and b.media_rel(it["src"]))
    lost = [(s["title"], sum(1 for p in s["panels"] for it in p["items"] if it["t"] == "photo" and not b.media_rel(it["src"]))) for s in S]
    lost = [(t, k) for t, k in lost if k]
    def vids(s):
        return [x for x in (s["video"], b.EARLIER.get(s["slug"], {}).get("video", "")) if x in b.VIDEOS]

    silent = sorted({x for s in S for x in vids(s) if not b.VIDEOS[x]["sound"]})
    with_sound = sum(1 for s in S for x in vids(s)[:1] if b.VIDEOS[x]["sound"])
    silent_note = ("The other %d were saved only as video-only files, with no sound track, so they play without sound; each says so under the player: %s."
                   % (len(silent), ", ".join("<a href=\"../%s/\">%s</a>" % (s["slug"], e(s["title"])) for s in S if any(x in silent for x in vids(s))))) if silent else ""
    with_video = [s for s in S if s["video"] in b.VIDEOS or (s["slug"] in b.EARLIER and b.EARLIER[s["slug"]]["video"] in b.VIDEOS)]
    no_copy = [s for s in S if s["video"] and s["video"] not in b.VIDEOS]
    no_panel = [s for s in S if not s["video"] and s["slug"] not in b.EARLIER]
    earlier = [s for s in S if s["slug"] in b.EARLIER]
    first, last = min(s["published"] for s in S), max(s["published"] for s in S)
    late = sum(1 for s in S if s["capture"][:6] in ("202307", "202308", "202309"))
    others = [s for s in S if s["capture"][:6] not in ("202307", "202308", "202309")]
    def names(ss):
        return ", ".join("<a href=\"../%s/\">%s</a>" % (s["slug"], e(s["title"])) for s in ss)

    missing = []
    for t, k in lost:
        missing.append("<li>%s in “%s” %s never saved by the Wayback Machine, so %s not shown.</li>" % (b.plural(k, "photo"), e(t), "was" if k == 1 else "were", "it is" if k == 1 else "they are"))
    if no_copy:
        missing.append("<li>The video for %s: the Wayback Machine has the video’s YouTube page but no copy of the video file. The story links to that page.</li>" % names(no_copy))
    if no_panel:
        missing.append("<li>%s: the saved page has no video. %s</li>" % (names(no_panel), b.NO_PANEL_NOTE))
    for s in earlier:
        missing.append("<li>“%s”: the copy of the page saved on %s has no video, but the copy saved on %s had one. The story shows that video, with a note.</li>"
                       % (e(s["title"]), b.capture_day(s["capture"]), b.capture_day(b.EARLIER[s["slug"]]["capture"])))
    places = "<li><strong>The map.</strong> The site’s interactive map is not rebuilt. Its statements of results are listed as text on the <a href=\"../places/\">Places</a> page.</li>" if b.PLACES else "<li><strong>The map.</strong> The site’s interactive map is not rebuilt.</li>"
    body = f"""<div class="prose">
<h1>About this rebuild</h1>
<p class="lede">USAID Stories was a website of the U.S. Agency for International Development (USAID) at stories.usaid.gov. USAID retired it in autumn 2023. This site puts its {n} stories back where people can read them, using copies saved by the Wayback Machine.</p>

<h2 id="what">What is here</h2>
<p>All {n} stories that the Wayback Machine saved from stories.usaid.gov. USAID published them between {b.day(first)} and {b.day(last)}; those dates come from the saved pages. Each story was told in large photographs, a short text and, for most, a video.</p>
<ul>
<li>{n} stories, with {shown:,} photos.</li>
<li>{len(with_video)} videos, playing from copies saved by the Wayback Machine.</li>
<li>USAID’s own groupings of the stories by region, priority and focus, and our lists by year and by country.</li>
<li>Search across the text of every story.</li>
</ul>
<p>Numbers are from the build of {b.STAMP.split(",")[0]}, {b.NOW.year}.</p>

<h2 id="sources">Where the material comes from</h2>
<p>Everything here comes from the <a href="https://web.archive.org/">Wayback Machine</a>, the Internet Archive’s archive of the web. Nothing was taken from any other source.</p>
<ul>
<li><strong>The stories.</strong> Each story is rebuilt from one saved copy of its page. The copy is named and linked near the top of the story, so anyone can compare our page with the page as it was saved. For {late} of the {n} stories that copy is from July, August or September 2023, the last weeks the site worked. {"".join("“%s” was saved once, on %s." % (e(s["title"]), b.capture_day(s["capture"])) for s in others)}</li>
<li><strong>The photos.</strong> The photos are the Wayback Machine’s saved copies of the picture files on stories.usaid.gov.</li>
<li><strong>Photo descriptions.</strong> Many photos had no description of their own on the original site. For those, the descriptions read aloud by screen readers were written afterwards by Claude, an AI model made by Anthropic, from looking at each photo, at the direction of Mark Graham. They say what is visible, do not name people, and may contain mistakes.</li>
<li><strong>The videos.</strong> USAID published each story’s video on YouTube. The video files here are the Wayback Machine’s saved copies of those videos; the date each was saved, and its size and picture quality, are given under the player. {with_sound} of the {len(with_video)} have sound. {silent_note}</li>
<li><strong>The list of what was saved.</strong> The addresses saved from stories.usaid.gov were listed from the Wayback Machine’s index on November 27, 2026, for the <a href="https://wayback-labs.sf.archive.org/usaid/">USAID Website Explorer</a>. The pages, photos and videos were copied on December 3, 2026.</li>
</ul>

<h2 id="retired">What happened to stories.usaid.gov</h2>
<p>USAID itself retired this site, more than a year before January 20, 2025. What the Wayback Machine’s copies of the home page show:</p>
<ul>
<li><strong>September 27, 2023:</strong> the last saved copy of the working home page (<a href="https://web.archive.org/web/20230927184430/https://stories.usaid.gov/">see the copy of September 27, 2023</a>).</li>
<li><strong>October 11, 2023:</strong> the next saved copy is a short page that forwards visitors to www.usaid.gov/stories (<a href="https://web.archive.org/web/20231011003307/https://stories.usaid.gov/">see the copy of October 11, 2023</a>). No later copy in the Wayback Machine’s index is a full page.</li>
<li><strong>November 29, 2026:</strong> when we checked, the name stories.usaid.gov no longer existed.</li>
</ul>
<p>We did not check whether USAID republished these stories at www.usaid.gov/stories.</p>

<h2 id="different">What is different from the original</h2>
<ul>
<li><strong>The layout.</strong> On the original site each story was a pile of full-screen panels moved by a scrolling script. Here each story is one plain page. The panels are in their original order, with each panel’s text and photos kept together, and the photos are shown whole.</li>
<li><strong>Photo descriptions.</strong> USAID published the photos as page backgrounds, with no descriptions. We have not written any. Each photo is labeled with its place in the story, such as “Photo 3 of 20”.</li>
<li><strong>Links.</strong> A link to another story opens that story here. Any other link opens the Wayback Machine’s copy of the linked page from about the time the story was published.</li>
<li><strong>Countries.</strong> USAID grouped stories by region, not by country. The country lists are ours, made by reading each story.</li>
<li><strong>Left out.</strong> The email sign-up form, the share buttons and the site’s own search.</li>
{places}
</ul>

<h2 id="missing">What is missing</h2>
<ul>
{"".join(missing) if missing else "<li>Nothing we know of.</li>"}
</ul>

<h2 id="related">Related sites</h2>
<p>This is one of the sites in <a href="https://wayback-labs.sf.archive.org/usaid-rebuilt/">USAID, Rebuilt</a>, a set of USAID websites rebuilt from the Wayback Machine. USAID’s blog, also retired in autumn 2023, is rebuilt as <a href="https://wayback-labs.sf.archive.org/usaid-blog/">USAID Impact Blog, Rebuilt</a>.</p>

<h2 id="how">How it was built</h2>
<p>Python programs read the saved pages, kept each story’s headings, text and photos in order, and wrote these pages as plain HTML. Search uses Pagefind, which runs in your browser. The site sets no cookies and loads nothing from other websites.</p>

<h2 id="who">Who did what</h2>
<p>This site was made by Claude, an AI model made by Anthropic, working in Claude Code at the direction of Mark Graham (Internet Archive). Mark Graham decided what it should be and what it should cover; Claude did the research and wrote the code.</p>
<p>The stories, photos and videos are the work of USAID and the photographers and writers credited in each story.</p>

<h2 id="archives">Web archives</h2>
<p>Web archives are welcome to capture this site. If your crawler has trouble capturing it, contact info@archive.org.</p>
{('<h2 id="accessibility">Accessibility</h2><p>' + b.A11Y + '</p>') if b.A11Y else ''}
</div>"""
    b.shell("about/", "About this rebuild", "What USAID Stories, Rebuilt is, where its material comes from, and what is missing.", body)


def places(b):
    if not b.PLACES:
        return
    groups = {}
    for p in b.PLACES:
        groups.setdefault(p["place"], []).append(p)
    stories_in = {}
    for slug, (name, ss) in b.COUNTRIES.items():
        stories_in[name] = (slug, ss)
    parts = [
        "<div class=\"prose\"><h1>Places</h1>",
        "<p class=\"lede\">The original site had an interactive world map. Besides a pin for each story, it showed short statements of results, each tied to a place. The map is not rebuilt. These are its %d statements for %d places, from the map’s data file as the Wayback Machine saved it on %s.</p>"
        % (len(b.PLACES), len(groups), b.capture_day(b.PLACES_TS)),
        "<p class=\"sub\">Each statement is USAID’s own wording, as it stood in that file. <a href=\"%s\">See the saved file</a></p>" % e(b.wayback(b.PLACES_TS, b.PLACES_SRC), quote=True),
        "<p class=\"jump\"><span>Jump to:</span> %s</p>" % " ".join("<a href=\"#p-%s\">%s</a>" % (re.sub(r"[^a-z]+", "-", g.lower().replace("ô", "o")).strip("-"), e(g)) for g in sorted(groups)),
    ]
    for g in sorted(groups):
        parts.append("<h2 id=\"p-%s\">%s</h2><ul>" % (re.sub(r"[^a-z]+", "-", g.lower().replace("ô", "o")).strip("-"), e(g)))
        for p in groups[g]:
            parts.append("<li>%s</li>" % e(p["text"]))
        parts.append("</ul>")
        slug, ss = stories_in.get(g, ("", []))
        if ss:
            parts.append("<p class=\"sub\">%s set here: %s</p>" % ("Story" if len(ss) == 1 else "Stories", ", ".join("<a href=\"../%s/\">%s</a>" % (s["slug"], e(s["title"])) for s in ss)))
    parts.append("</div>")
    b.shell("places/", "Places", "The result statements from the original site's interactive map, listed by place.", "\n".join(parts))


def build(b):
    b.PLACES, b.PLACES_TS = [], ""
    f = os.path.join(b.ROOT, "data/places.json")
    if os.path.exists(f):
        d = json.load(open(f, encoding="utf-8"))
        b.PLACES, b.PLACES_TS, b.PLACES_SRC = d["places"], d["capture"], d["original"]
    note = os.path.join(b.ROOT, "data/no-video-note.txt")
    b.NO_PANEL_NOTE = open(note, encoding="utf-8").read().strip() if os.path.exists(note) else ""
    places(b)
    about(b)
