# Explorer validation report: USAID Stories, Rebuilt

| | |
|---|---|
| Explorer | USAID Stories, Rebuilt |
| Live address | https://wayback-labs.sf.archive.org/usaid-stories/ (not live yet when this was written) |
| Date | 2026-12-03 |
| Checked | the working copy that is committed on `main` of this repository, served locally with the photos and videos in place |
| Tools | the explorer-checks skill (axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium) and a read of the code and pages against its two written checklists |
| Full report | `security-accessibility-checks.md` |

## Summary

| Category | Must fix | Issues filed |
|---|---:|---|
| Accessibility | 1 | none filed |
| Security | 0 | n/a |
| Code validity | 0 | n/a |
| Best practices: missing element | 0 (the design checker was not run) | n/a |

## Findings

| What | Category | Where | Issue |
|---|---|---|---|
| All 1,112 story photos have no text description of their own (each is labeled “Photo n of m from <story>”). Six of the 55 videos were saved only as video-only files (no sound) and say so under the player.  | Accessibility, WCAG 1.1.1 Non-text content | `tools/build.py` (`figure_grid()`) | not filed |

## Looked at, not failing

- **Code validity.** Every built page parses cleanly (all 127 pages were scanned). Python lints clean. The pages load with no failed request except the browser cancelling video downloads when the checker closes a page, which was checked by loading the videos in a browser. The checker reads Pagefind's generated search module as a plain script and stops at `import.meta`; the search works in the browser.
- **Code security.** No credentials in the files or history. Every value from the saved pages is escaped or goes through an allow-list of HTML elements; the only script that handles data builds nodes with `textContent`; no third-party code or host is contacted by a page; no `http:` link in any built page. The first Pillow version pinned (12.2.0) had 54 known vulnerabilities and was replaced by 13.0.0, which has none (pip-audit, 2026-12-03). The site has no server code.
- **Accessibility.** Reflow at 320 px, contrast (measured), keyboard use, focus, skip link and landmarks, headings, status messages, target size and text spacing were looked at on every page type. Video: see below.

## Not decided, for the owners

- **Photo descriptions.** 1,112 of the 1,112 story photos. Writing them means looking at each photo; whether to do that, who does it, and whether AI-written descriptions are acceptable here is the owner's decision. Until then the About page states the count and the photos are labeled as having no description.
- **Captions.** None of the saved video files carries a caption track (and six were saved without any sound track). Whether to look for captions in the Wayback Machine's copies of USAID's YouTube pages is the owner's decision.
- **The accessibility statement** is not on the pages and will not be until the photo descriptions are written and this check passes.

## Could not check

- The host the site will run on (the studio): ports, TLS, the web server's own configuration.
- The site as served from the studio: it was checked from the local files served on this Mac.
- Pages not in the checked list: all 127 pages were scanned for markup errors and links, but axe and the browser checks ran on the 12 pages named in the report.
