# Candidate application matrix

Candidate: **1.0.0-beta.1**, reviewed on Windows on 2026-12-01. The release manifest pins the exact source commit. Release publication requires successful Windows/Linux CI for that commit.

| Environment | Scope | Current result |
| --- | --- | --- |
| Windows GDI | Exact face/name table, all 746 glyph metrics, 184 BMP mappings; process-private font resource | Passed on the beta candidate |
| Windows Chromium 150, headless | TTF/WOFF2 guide/chart rendering; native page controls, copy/manual fallback, keyboard and unavailable states | Passed: 48 guide states, 745 detail forms, 974 copy routes; 24 chart states; 1,072 exact TTF/WOFF2 glyph-pixel comparisons |
| Windows Chromium 150, headless | Four-size WOFF2 specimen and print export | Passed: 2,980 measured samples (745 forms × 14/18/24/32 px), six Letter-landscape PDF pages, three focused/scrolled print comparisons |
| Windows Microsoft Edge 158.0.4370.45, headless | Separate installed-browser lane, Playwright fallback | Passed: all 745 WOFF2 forms at four sizes (2,980 samples), plus both TTF/WOFF2 guide containers; agent-browser startup/navigation hung, so Playwright supplied the successful fresh receipt |
| Windows Microsoft Word | Fresh beta direct/token/Word-alias runs and native PDF output | Environment-blocked: installed Word is unlicensed; no fresh routes or export qualified. Earlier unchanged-layout Word evidence remains historical |
| MuPDF 1.28.0 | Embedded fonts, page bounds, raster presence and rendered page review | Passed: 872 checks, all six pages visually inspected by the automated agent |
| Windows/Linux CI | Reproducible builds, frozen outlines/mappings/meaning/access policies, shaping, licensing, project and release/package guards | Required successful exact-commit [Font checks](https://github.com/TheDaniel166/moira-astro-font/actions/workflows/font-checks.yml) before publication |
| macOS desktop/Safari; Linux desktop; Adobe; physical printers | Application/hardware behavior | Untested for this candidate |

The validation ZIP contains exact-byte receipts. TTF SHA-256: `4ccd319952e982d91b6ce6f91b9a634042a276b3f68bc4d5925bf361b03e258c`. WOFF2 SHA-256: `debfd46160e35641cc3e45efc0d3e52441c4123aa157040cb3298cbc47b17a9d`.

Untested and environment-blocked rows are outside this beta's fresh application-support claim. Chrome and Edge are both Chromium-family engines; these checks do not certify every such application or interactive installation workflow. The GDI lane checks native intake without persistent installation. Word and other applications have different OpenType controls; use the access routes documented in the guide. Most unencoded forms require discretionary ligatures and do not appear as standalone Unicode characters in a system character picker.

## Size review and remaining limits

All 745 forms were measured at 14/18/24/32 px. The automated agent inspected representative zodiac/body, aspect, minor-body, hypothetical, lot-label and historical-star samples in light/dark rendering, plus all six print pages. No drawing change was needed. This is a scoped visual review, not human beta acceptance or a claim that every glyph is equally legible at 14 px.

Use 18 px for ordinary chart symbols, 24 px for denser forms and 32 px when a detailed historical witness must be read. Treat 14 px as a stress size. Longer lot labels retain their natural advances; they are not single-cell icons. Keep names, witnesses and model/formula qualifiers alongside symbols. Actual application use and export feedback is the remaining stable-release gate.
