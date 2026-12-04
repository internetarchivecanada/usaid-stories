# Security and accessibility checks

**Status: not passing.** 1 of 3 checks have open items. Each one below has a recommended fix. Make the fixes, then re-run the explorer-checks skill. This file is replaced on every run.

| | |
|---|---|
| Explorer | USAID Stories, Rebuilt (https://wayback-labs.sf.archive.org/usaid-stories/) |
| Commit | `5deb3d79fd` on `explorer-checks` |
| Date | 2026-12-03 |
| Pages checked | `./`, `the-strawberry-king/`, `hapsatou-for-senegals-health/`, `jerusalems-peace-players/`, `todays-girls-tomorrows-future/`, `browse/`, `region/africa/`, `country/bangladesh/`, `year/2016/`, `places/`, `search/?q=farmer`, `about/` |
| Served from | http://localhost:8427/usaid-stories/ |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium |
| Reviewed by | Claude (claude-sonnet-5-5) via the explorer-checks skill |
| Skill version | 2026.11.30.1 |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 0 |
| Code security | Pass | 0 | 0 | 1 |
| Accessibility (WCAG 2.2 AA) | **Not passing** | 1 | 0 | 0 |

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date and commit above. The standards are met as far as those checks can establish: it is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers. Testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items.

<details><summary>Cleared on review (4)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `V-db70cf` | Request failed (net::ERR_ABORTED): /usaid-stories/media/video/AxfhQGVSAOU.mp4 | `/usaid-stories/the-strawberry-king/` | The video element asks for the start of its file (preload=metadata) and the browser cancels that request when the checker closes the page. Loaded in a browser, the same file plays and reports its length (e.g. hapsatou-for-senegals-health: 162 s, 1280x720). Not a missing file: the file exists in publ |
| `V-c8510a` | Request failed (net::ERR_ABORTED): /usaid-stories/media/video/CZRjHYoiudY.mp4 | `/usaid-stories/hapsatou-for-senegals-health/` | The video element asks for the start of its file (preload=metadata) and the browser cancels that request when the checker closes the page. Loaded in a browser, the same file plays and reports its length (e.g. hapsatou-for-senegals-health: 162 s, 1280x720). Not a missing file: the file exists in publ |
| `V-5c7e01` | Request failed (net::ERR_ABORTED): /usaid-stories/media/video/z1B8n_xqB8g.mp4 | `/usaid-stories/todays-girls-tomorrows-future/` | The video element asks for the start of its file (preload=metadata) and the browser cancels that request when the checker closes the page. Loaded in a browser, the same file plays and reports its length (e.g. hapsatou-for-senegals-health: 162 s, 1280x720). Not a missing file: the file exists in publ |
| `V-f3fe57` | JavaScript file does not compile | `public/pagefind/pagefind.js` | public/pagefind/pagefind.js is the generated, minified module that Pagefind writes (version pinned in tools/index.sh). It is loaded with a dynamic import() from public/search.js, which is valid only in a module; the checker compiles it as a classic script and stops at 'import.meta'. It loads and ans |

</details>

## Code security

No open items.

<details><summary>Manual checklist (9 pass, 0 fail, 12 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | No credentials in the files or the history of either repository (searched for key-shaped strings; the checker found none). The site has no server code and no environment secrets. |
| Untrusted data is escaped | pass | Every value from the saved pages that is written into a page goes through html.escape in tools/build.py, or, for the body text of a post, through the allow-list parser in tools/parse.py (only the HTML elements it names pass; scripts, frames, styles, forms and event attributes are dropped). The one s |
| URLs from data are safe | pass | Addresses from saved pages go through absolute() in tools/parse.py (http, https, mailto, #) and then through link_for() or fix_links() in tools/build.py, which send any outside link to https://web.archive.org/web/<date>/... or to this site; the result is escaped in the attribute. The search page's r |
| Harvested data is validated | pass | tools/build.py rejects, and prints, any record whose key, date, capture timestamp, original address, video id, categories or author do not fit their pattern, and any media path with '..' (invalid() in both builds). tools/harvest.py only opens https://web.archive.org/web/ addresses. |
| Third-party code is pinned | pass | No third-party code is loaded by a page. The search library (Pagefind 1.6.0, pinned in tools/index.sh) is copied into the site by the build. |
| No mixed content | pass | No http: src or href in any built page (searched all pages); outside links are https://web.archive.org/... |
| Dependencies are pinned and maintained | pass | requirements.txt pins Pillow==13.0.0 (needed only to read photo sizes and draw the tile cover); Python 3.13; no workflow files. |
| Dependencies have no known vulnerabilities | pass | pip-audit on Pillow 13.0.0: no known vulnerabilities (2026-12-03). Pillow 12.2.0, first pinned, had 54 and was replaced. No JavaScript library is vendored apart from Pagefind's generated files. |
| Third parties a visitor's browser contacts | pass | None: pages load only their own style.css, search.js, Pagefind files, photos and videos. Outside links open only when clicked. |
| What Pages publishes | n/a | Not served by GitHub Pages; the studio serves public/. The public folder holds only built pages, the style sheet, the search script and index, and the copied photos and videos. |
| Server input is validated | n/a | Static files only; no server code. |
| Response headers reflect no CR or LF | n/a | No server code. |
| Configuration is safe to serve | n/a | No server code; the web server snippet (caddy) serves public/ and answers missing addresses with a 404 page. |
| Errors are handled and do not leak | n/a | No server code. |
| Commands built from data | n/a | No subprocess calls. |
| Who can write | n/a | No writes. |
| Fetches of submitted URLs | n/a | No visitor-supplied URLs are fetched. |
| Scope of writes | n/a | No uploads. |
| Limits | n/a | No queue anyone can feed. |
| Model output is untrusted | n/a | No model runs on the site. The country lists were written by Claude when the site was built and are static data in the repository. |
| Models are pinned | n/a | No model is downloaded. |

</details>

<details><summary>Cleared on review (1)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `S-d5fa23` | Audit url open for permitted schemes. Allowing use of file:/ or custom schemes is often unexpected. | `tools/harvest.py:36` | tools/harvest.py builds the address itself as 'https://web.archive.org/web/<timestamp>id_/<address>' and returns 'FAIL not a Wayback Machine address' unless it starts with 'https://web.archive.org/web/' (checked just before urlopen). The worklist is a file in the repository, not input from a visitor |

</details>

## Accessibility (WCAG 2.2 AA)

### `A-09417d` Story photos have no text description (WCAG 1.1.1)

- **Must fix** · found by review · WCAG 1.1.1
- **Where:** `public/*/index.html (alt text built in tools/build.py, figure_grid())`

```text
1,112 photos across the 59 stories. USAID's original pages showed them as page backgrounds with no description, so the saved pages give nothing to reuse. Each photo here has alt text of the form 'Photo 3 of 20 from “Story title”', which says where the photo is, not what it shows. 1,111 of the 1,112 are informative photographs that carry the story; they are not decorative.
```

**Recommended fix:** Write a short, neutral description of what each photo shows (no names, no guesses about people, as 'a woman picks strawberries in a greenhouse'), store them in a new data/photo-descriptions.json keyed by the photo's path under media/, and have figure_grid() in tools/build.py use that text for alt and fall back to the current label only where none is written. The count of photos still without one belongs on the About page. This is 1,112 descriptions to write by looking at each photo; it is a decision for the owner whether to do it, by whom, and whether AI-written descriptions are acceptable here.

<details><summary>Manual checklist (37 pass, 1 fail, 15 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | fail | See the finding: 1,112 story photos have no description of their own. |
| 1.3.1 Info and relationships | pass | One h1 per page and no skipped heading levels (checked on a story page: 16 headings, 0 skips); lists are lists; the metadata under each story is a definition list; tables have th and scope. |
| 1.3.2 Meaningful sequence | pass | The pages are plain HTML in reading order; CSS grids only lay out cards and photos in the order of the markup. |
| 1.4.1 Use of color | pass | Links in running text are underlined; the current page in the header menu is underlined as well as marked aria-current; nothing is shown by color alone. |
| 1.4.11 Non-text contrast | pass | Search box border #6b7480 on white is 4.8:1; buttons are #0a5a85 on white; focus outlines are #0a5a85 on white or white on the dark header (all above 3:1). |
| 1.4.4 Resize text / 1.4.12 Text spacing | pass | Sizes are in px for body but the layout has no fixed-height text boxes; at the WCAG text-spacing values no box clipped its content (checked on a story page). |
| 1.4.10 Reflow | pass | At 320 px wide the page scrolls only vertically on every page type: measured scrollWidth = 320 on 9 Stories page types (front, a story, browse, places, about, search, a region list, a year list, a story with a late video). |
| 1.4.3 Contrast (minimum) | pass | Measured: body text 16.2:1, secondary text #525c69 6.79:1 on white, footer and notice 14.8:1, header links white on #15191f 17.6:1. |
| 2.4.4 Link purpose | pass | Link text says where it goes or sits next to what it opens ('See the page as it was saved', 'Open the video file' after the caption, 'Email us' with the site's name as the subject). Card links use the title. |
| 2.4.6 Headings and labels | pass | Headings describe their sections; the search box has a visible label. |
| 3.1.1 Language of page | pass | <html lang="en"> on every page. |
| 2.1.1 Keyboard | pass | Everything is a link, button, form field or the browser's video player; tabbed through a story page from the top to the footer. |
| 2.1.2 No keyboard trap | pass | Focus enters and leaves the video player and the bar's menu (Escape closes the menu). |
| 2.4.1 Bypass blocks | pass | A skip link to #main is the first focusable element; header, nav, main, aside and footer landmarks are present. |
| 2.4.3 Focus order | pass | Tab order follows the page; the search page keeps focus where it was while results load. |
| 2.4.7 Focus visible | pass | 3 px outlines on every focusable element by keyboard; the video player's own controls show the browser's focus ring. |
| 2.4.11 Focus not obscured | pass | Nothing on the page is sticky or fixed; the bar and header scroll away. |
| 2.5.8 Target size | pass | Measured at 320 px: list, facet and result links are at least 24 px tall; the few short ones (tag names such as 'TB' at 21 px wide) have more than 24 px between them. |
| 1.4.13 Content on hover or focus | pass | No tooltips or hover popups; the bar's menu opens on click and closes with Escape, focus leaving or a click outside. |
| 2.2.2 Pause, stop, hide | pass | Nothing moves or updates; videos do not play by themselves. |
| 3.2.2 On input | pass | The only form is the search form, which submits on the button. |
| 3.3.2 Labels or instructions | pass | The search box has a visible label on every page that has one. |
| 4.1.2 Name, role, value | pass | Native elements only (links, buttons, details/summary, video); the current page in the menu has aria-current. |
| 4.1.3 Status messages | pass | The result count on the search page is in a role=status, aria-live=polite element. |
| 1.2.2 Captions | n/a | Prerecorded video with speech exists on Stories; the videos are the Wayback Machine's saved copies of USAID's YouTube videos and none of the saved files carries a caption track, so there is nothing to expose. Each player's caption says so. We did not check whether USAID's YouTube pages had captions. |
| 1.2.1 Audio-only and video-only | n/a | Six story videos were saved as video-only files (no sound); each says so under the player. No audio-only media. |
| 1.2.3 / 1.2.5 Audio description | n/a | Archived video made by USAID; no description track in the saved files; stated under each player. |
| 1.2.4 Captions (live) | n/a | No live media. |
| 1.4.2 Audio control | pass | Nothing plays sound by itself; videos have the browser's controls. |
| 1.3.3 Sensory characteristics | pass | No instruction depends on shape, color or position. |
| 1.3.4 Orientation | pass | Responsive layout; no orientation lock. |
| 1.3.5 Identify input purpose | n/a | The search box asks for a search, not the visitor's own details. |
| 1.4.5 Images of text | pass | No pictures of text except the logo. |
| 2.1.4 Character key shortcuts | n/a | No keyboard shortcuts. |
| 2.2.1 Timing adjustable | n/a | No time limits. |
| 2.3.1 Three flashes or below threshold | pass | Nothing flashes. |
| 2.4.2 Page titled | pass | Each page's title names the page and the site. |
| 2.4.5 Multiple ways | pass | Navigation menu, search, lists by year, country, region, priority and focus, and the front page's list. |
| 2.5.1 Pointer gestures | n/a | No gesture-based controls. |
| 2.5.2 Pointer cancellation | pass | Only native controls. |
| 2.5.3 Label in name | pass | Visible text is the accessible name (Search, Email us, the links). |
| 2.5.4 Motion actuation | n/a | No motion-triggered features. |
| 2.5.7 Dragging movements | n/a | Nothing is dragged. |
| 3.1.2 Language of parts | pass | English text throughout the pages checked; names in other languages are proper names. |
| 3.2.1 On focus | pass | Focus changes nothing. |
| 3.2.3 Consistent navigation | pass | The same header menu in the same order on every page. |
| 3.2.4 Consistent identification | pass | Same names for the same controls. |
| 3.2.6 Consistent help | pass | 'Feedback? Email us' is in the footer of every page. |
| 3.3.1 Error identification | n/a | The search form cannot produce an input error; an empty search shows no results and says nothing is found. |
| 3.3.3 Error suggestion | n/a | No input errors. |
| 3.3.4 Error prevention (legal, financial, data) | n/a | Read-only site. |
| 3.3.7 Redundant entry | n/a | No multi-step process. |
| 3.3.8 Accessible authentication (minimum) | n/a | No sign-in. |

</details>

<details><summary>Cleared on review (6)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `A-6ce399` | <video> elements must have captions | `/usaid-stories/the-strawberry-king/ video-caption` | The videos are the Wayback Machine's saved copies of USAID's YouTube videos. No caption track was saved in any of the files, so the explorer has none to expose or hide, and the checker's own guidance for archived media is to fail only when captions exist and are hidden. The page says under every pla |
| `A-c5cfbe` | Focused elements look the same as unfocused ones | `/usaid-stories/the-strawberry-king/` | The element is a <video controls>. Tabbing to it moves focus into the browser's own player controls, which draw their own focus ring (looked at in Chromium: an orange ring around the control that has focus). The host element itself shows no ring because focus is inside its player. Every other focusa |
| `A-7fe326` | <video> elements must have captions | `/usaid-stories/hapsatou-for-senegals-health/ video-caption` | The videos are the Wayback Machine's saved copies of USAID's YouTube videos. No caption track was saved in any of the files, so the explorer has none to expose or hide, and the checker's own guidance for archived media is to fail only when captions exist and are hidden. The page says under every pla |
| `A-20c3a2` | Focused elements look the same as unfocused ones | `/usaid-stories/hapsatou-for-senegals-health/` | The element is a <video controls>. Tabbing to it moves focus into the browser's own player controls, which draw their own focus ring (looked at in Chromium: an orange ring around the control that has focus). The host element itself shows no ring because focus is inside its player. Every other focusa |
| `A-bd5800` | <video> elements must have captions | `/usaid-stories/todays-girls-tomorrows-future/ video-caption` | The videos are the Wayback Machine's saved copies of USAID's YouTube videos. No caption track was saved in any of the files, so the explorer has none to expose or hide, and the checker's own guidance for archived media is to fail only when captions exist and are hidden. The page says under every pla |
| `A-2cb624` | Focused elements look the same as unfocused ones | `/usaid-stories/todays-girls-tomorrows-future/` | The element is a <video controls>. Tabbing to it moves focus into the browser's own player controls, which draw their own focus ring (looked at in Chromium: an orange ring around the control that has focus). The host element itself shows no ring because focus is inside its player. Every other focusa |

</details>

## Advisory (1)

Optional. These items never block a pass.

| Id | Check | Item | Where | Reference | Suggestion |
|---|---|---|---|---|---|
| `S-9022a5` | security | Third-party link without integrity hash: wayback-labs.sf.archive.org/usaid-stories/style.css | `public/404.html:9` | A08:2025 · ASVS V3 | Pin an exact version and add integrity="sha384-..." crossorigin="anonymous", or vendor the file into the repository. |

<!-- explorer-checks:state {"passing": false, "date": "2026-12-03", "commit": "5deb3d79fd7db5748b73c82d0601ee6c9bca01e3", "open": ["A-09417d"], "titles": {"A-09417d": "Story photos have no text description (WCAG 1.1.1)"}} -->
