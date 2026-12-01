# Validation

Copyright 2026 Moira Astro contributors. Licensed under SIL OFL 1.1; see [OFL.txt](OFL.txt).

Run `python -B validate.py` to verify the active font. The 1.0.0-beta.1 source passes 6,413 checks: two byte-identical builds from complete TTX source, both distributed containers, exact frozen outlines/hints/metrics, stable cmap/layout tables, full embedded OFL metadata, token enable/disable behavior and direct mappings. The report is written to `build/checks.json`.

Run `python -B tests/check_project.py` for archive hash integrity, SVG parsing, current documentation links, source presence and project layout. The report is written to `build/project-checks.json`.

On Windows, `python -B native_smoke.py` checks the exact loaded name table, all 746 glyph metrics and 184 BMP mappings using a process-private font resource. The resource is removed afterward. The report goes to `build/native-checks.json`.

Run `python -B tests/check_chart_pilot.py` for the declared chart fixtures: deterministic JSON/JS generation, explicit model/formula labels, preserved star witnesses/satellite compositions and valid glyph access in both font containers. Its report goes to `build/chart-pilot/fixture-checks.json`. See [the chart pilot guide](docs/CHART_PILOT.md) for independent browser and PDF review commands and their scope.

Run `python -B tests/check_character_guide.py` for deterministic catalog generation, full 745-form coverage, all canonical/alias/Unicode/variation/feature routes, preserved context and related-form records, and independent shaping in both fonts. Its report is `build/character-guide/catalog-checks.json`. See [the guide documentation](docs/CHARACTER_GUIDE.md) for browser copy, keyboard, failure-state and pixel validation.

GitHub Actions runs the source/encoding/project/chart-fixture/character-guide checks and JavaScript syntax checks on Windows and Linux. Windows additionally runs GDI intake. A clean tracked-tree check catches accidental changes made by validation. Browser pixel and printed-page reviews are separate local receipts, not silently represented as CI application certification.

Run `python -B tests/check_release.py` for version consistency, the frozen v1 semantic/access contract and genuine-human-feedback promotion rules. Run `python -B tests/check_release_package.py` for deterministic evidence archives, safe asset paths, corruption detection and rejection of unlisted files. These checks run on both CI operating systems.

The original dated font release report and manifest are retained under `provenance/`. They document the source release before repository adaptation. Earlier Word reviews remain historical. Fresh beta qualification and its limitations are recorded in [the application matrix](docs/APPLICATION_MATRIX.md). Neither CI nor browser PDF export implies certification of Word, macOS/Linux desktop, Adobe, physical printers or every rasterizer.

See [the release procedure](docs/RELEASING.md) for the exact-commit package, checksum verification, CI publication gate and stable-feedback audit.

The preserved SVG/research material is not the active build pipeline. Complete editable font source and shaping logic are in [the TTX](source/MoiraAstro-Regular.ttx); see [the archive guide](docs/DESIGN_ARCHIVE.md) and [contribution rules](CONTRIBUTING.md).
