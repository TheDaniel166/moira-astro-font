# Moira Astro 1.0 release contract

The first release is a Regular/400 astrological symbol and notation font, distributed as TTF and WOFF2 under SIL OFL 1.1, with Reserved Font Name **Moira**.

## Frozen beta repertoire

The candidate retains 746 glyphs (745 usable forms), 225 Unicode mappings, 599 canonical tokens, 132 compatibility aliases and 17 text-presentation sequences. The repertoire includes the twenty aspect multiples added in 0.14.0. It does not add glyphs to reach beta.

`source/v1-contract.json` identifies the unchanged outline/layout contract and fingerprints the route, alias, meaning and model policies separately from the release version. `source/baseline-contract.json` remains unchanged. A version-only update must not replace frozen outlines, metrics, mappings or layout tables.

Existing Unicode identities, exact case-sensitive tokens and aliases remain valid. Sun, Moon, circled-S Spirit and unslashed zero retain their defaults. Ligatures are opt-in; slashed zero uses `zero`. Model qualifiers, lot formulas and historical witnesses remain separate from drawings. Future additions or deliberate refinements need a reviewed contract change and explicit release notes; stable releases must not silently repurpose existing routes.

## Acceptance stages

1. **Repertoire freeze:** preserved glyphs, mappings, tokens, aliases and semantics pass the contract tests.
2. **Visual acceptance:** review 18/24/32 px use, 14 px stress, dense marks, lots, historical forms, full advances and chart/print layouts. Record exact tested font hashes.
3. **Application acceptance:** publish the [application matrix](APPLICATION_MATRIX.md). Only identify applications and features actually tested on this candidate. Build/shaping CI on an OS is not desktop-application certification.
4. **Public beta:** publish the tagged candidate with both fonts, source package, guide, licenses, checksums and limitations. Invite reports using the [feedback guide](BETA_FEEDBACK.md).
5. **Stable 1.0:** resolve blocking issues and accept at least one genuine human beta-use report for these exact candidate fonts. Then prepare stable version metadata, rebuild, rerun qualification and publish a separate stable tag. Preserve the report's actual beta hashes; `qualified_beta_fonts` in stable `release.json` identifies that tested lineage. The immutable outline/layout and semantic/access contracts still apply to the rebuilt stable fonts. An automated test run is not human acceptance.

`python -B tooling/check_stable_ready.py` exits 2 while that final feedback gate is pending. It performs no publication. Record an incomplete gate as pending rather than calling the beta stable.

## Release files

A release contains the TTF, WOFF2, OFL/Unicode/source notices, the complete editable TTX and reproducible project source, searchable guide, chart specimen, changelog, application matrix, validation summary and SHA-256 checksums. Version labels, unique name IDs, font revision, registries, specimens and documentation must agree.

Release tags and assets identify the tested commit and bytes. Website adoption and native engine releases are separate projects.
