# USAID Stories, Rebuilt

The 59 photo and video stories that the U.S. Agency for International Development (USAID) published at
stories.usaid.gov from June 2015 to October 2021, rebuilt as a plain reading site from copies saved by the
Wayback Machine. USAID retired stories.usaid.gov in autumn 2023: the Wayback Machine's last copy of the working
home page is from September 27, 2023, and its copy of October 11, 2023 forwards to www.usaid.gov/stories.

Live at https://wayback-labs.sf.archive.org/usaid-stories/ (a Wayback Machine Labs tile, part of
[USAID, Rebuilt](https://wayback-labs.sf.archive.org/usaid-rebuilt/)). Its sister site is the USAID Impact blog
rebuild (`usaid-blog`).

## How it was built

Everything comes from the Wayback Machine. No other source is used.

1. **The list of saved addresses** came from the USAID Website Explorer's database on the studio (table `urls`,
   host stored as `gov,usaid,stories`), which was filled from the Wayback Machine's capture index on
   November 27, 2026.
2. **The story pages** (`raw/pages/`, not committed) are the newest working capture of each story, fetched on
   December 3, 2026 in their original form (`https://web.archive.org/web/<timestamp>id_/<address>`).
   `data/captures.tsv` names the capture used for each page.
3. **`tools/parse.py`** reads each saved page and writes `data/stories.json`: for every story its title, subtitle,
   date, video, and its panels in order, each with its headings, paragraphs and photo addresses. It also reads the
   site's own story list (regions, priorities, focus areas), which sat in a script on the saved `/stories/` page.
4. **`tools/harvest.py`** copies the photos (`data/worklist-media.tsv`) and the videos (`data/worklist-video.tsv`)
   from the Wayback Machine. The videos are the Wayback Machine's saved copies of USAID's YouTube videos
   (`wayback-fakeurl.archive.org/yt/<id>` in the capture index). `tools/media_manifest.py` then lists the photos
   that arrived in `data/media-manifest.tsv`.
5. **`tools/build.py`** writes the site into `public/`: one page per story, lists by year, country, region,
   priority and focus, the Places page (the entries of the original interactive map, as text), Search, About, a
   sitemap and a 404 page. `tools/index.sh` then writes the search index with Pagefind.

`data/countries.json` is ours: USAID grouped stories by region, so the country of each story was set by reading it.

Written in Python (standard library, plus Pillow for reading photo sizes). Search is
[Pagefind](https://pagefind.app/). Built by Claude (Anthropic's AI model) in Claude Code, at the direction of Mark
Graham, Internet Archive.

## Rebuilding

```sh
python3 tools/parse.py                 # raw/pages -> data/stories.json   (needs raw/, see step 2)
python3 tools/media_manifest.py        # public/media -> data/media-manifest.tsv   (needs the photos)
python3 tools/build.py                 # data -> public/      (add --stamp to move "Last updated" to now)
tools/index.sh                         # the search index (Pagefind)
```

`tools/build.py` needs only the files in `data/`, so the pages can be rebuilt on a machine that has neither the
saved pages nor the photos.

To look at it on your own Mac, serve a folder that holds `public/` under the name `usaid-stories`
(`python3 -m http.server` in that folder), then open `http://localhost:8000/usaid-stories/`.

## The shared "USAID, Rebuilt" bar

`tools/rebuilt_strip.py` is an unchanged copy of `shared/rebuilt_strip.py` from the `usaid-rebuilt` repository.
Never edit it here. When it changes there, copy the new file over this one, run `tools/build.py` and Pagefind
again, commit `public/` and deploy.

## On the studio

A static tile: Caddy serves `public/`. The pages, style sheet, search script and search index are committed.
The photos and videos are data and are not: they live in `/opt/services/usaid-stories/public/media/` on the
studio (about 4.5 GB) and a deploy never touches them. Deploy with `deploy-tile` as described in the Wayback Labs
`DEPLOY.md`.
