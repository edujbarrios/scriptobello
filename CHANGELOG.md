# Changelog

## Unreleased

- Highlight Semauri snippets, recognize `.suri` files and add inert direct blocks for Semauri, TypeScript, JavaScript, CSS and HTML. Include examples in the macro catalog and authoring guide.

- Preserve heading and author-defined fragments when they coincide with FAQ or data table script IDs. Strict builds now pass for these pages.

- Browse all site search matches in batches of ten with localized controls, keyboard navigation and a running result count.

- Create a dashboard from one dataset with `--init --template dashboard`, including a target, week-over-week comparison, grouped chart, interactive table and CSV download.

- Expand or collapse all answers in an interactive FAQ with one localized keyboard and touch control. Static pages retain native disclosures.

- Add `@metric-goal` for script-free goal cards with remaining amounts, exact completion and above-target results.

- Look up individual macros or name prefixes with `--macro`. Include examples for tables, progress and multi-series charts in the catalog.

- Filter interactive tables by a single displayed column with a localized keyboard-accessible selector. Reset restores all columns and the original row order.

- Isolate comparison KPI calculations from custom decimal settings so strict rounding traps and narrow exponent ranges in reports no longer break rendering.

- Suggest close route and anchor matches in offline link audits while keeping strict validation intact.

- Fix sorting of large integers and high-precision decimals in `@data-table`. Keep missing values last, show a localized message for empty searches and let readers press Escape to clear a filter without losing the sort order.

- Add opt-in `@data-table` with accent-insensitive row filtering, stable numeric or natural-text column sorting, reset, localized live counts and mobile-friendly keyboard controls. Preserve the full semantic table when JavaScript is disabled and when printing.
- Validate `@table` and `@data-table` syntax in source-only diagnostics, and include the explorable table in the report starter, schema, live data gallery and a standalone example.

- Add `@metric-change` for accessible, script-free KPI comparisons with signed absolute and relative changes, explicit baselines, English/Spanish labels and source diagnostics.
- Add a two-page portfolio starter and enhance the report starter with a comparison KPI and chart; expose available starter names in the agent schema.
- Prefer exact and contiguous heading matches in search while retaining accent-insensitive matching, safe highlighting and keyboard navigation.
- Rework the README around the real product output, clear use cases, a short runnable first report and the published package's capabilities.

## 0.1.3 - 2026-12-31

- Polish image galleries, figure captions, FAQs and accordions with responsive spacing, clearer open states, keyboard focus and print-friendly figures.

- Refine contributor profiles, resource directories and editorial banners with container-responsive layouts, clearer links, accessible focus and print styling.

- Refine executable report cells and code examples with larger controls, clearer output labels, keyboard focus, high-contrast states and improved print pagination.

- Improve documentation search result layout, keyboard focus, high-contrast match highlighting, breadcrumb readability and responsive technical panels.

- Polish project-report timelines, progress indicators, callouts and footnote navigation, including responsive spacing, logical timeline alignment and print pagination.

- Refine dashboard metric typography with container-relative sizing, improve responsive tabs and keyboard focus, align chart disclosure indicators, and polish table links, forced-colors support and metric print layouts.

- Add `@nav-label`, `@toc-state` and `@details-open` to customize menu labels and initial disclosure states, with a matching table-of-contents indicator, source diagnostics and schema examples.

- Refine expandable details, FAQ and accordion styling with consistent indicators and larger touch targets. Wrap API signatures on narrow screens and refresh the official branded hero.

- Add `@comparison` and `@compare` for accessible, horizontally scrollable comparison tables, plus `@glossary` for responsive semantic definition lists. Validate definition syntax during source-only diagnosis.

- Improve mobile search, table of contents and previous/next navigation, with larger touch targets, aligned search results, clearer focus and simplified link cards.

- Add responsive `@highlights` and `@highlight` lists with inline Markdown. Align the documentation header, introduction and installation panel across desktop and mobile layouts.

- Improve hero contrast and line spacing, enlarge mobile heading links and add `@hero-size compact` for guides and reference pages.

- Add per-example line wrapping for long code samples, clipboard confirmation styling, print wrapping and clearer mobile navigation.

- Refine spotlight hero typography, responsive actions and image layouts. Add a copyable hero command, clearer card feedback and larger mobile copy targets.

- Add automatic section shortcuts in inline and list layouts, visible fragment targets and a narrower reading width for articles.

- Add script-free compact resource navigation, neutral and accent content banners, and page-specific compact spacing. Showcase the components on the official documentation site.

- Add spotlight heroes, page-specific hero alignment, plain-text eyebrow labels, portable calls to action, responsive hero images, and ghost buttons. Showcase the composed hero on the development documentation homepage.

- Add native grouped accordion panels with exclusive disclosure, page-specific browser titles and page-level noindex controls across metadata, sitemap, HTTP headers and diagnostics.

- Add page-specific section heading styles, responsive mobile reading gutters, and per-page SEO title, description and social image overrides.

- Improve official documentation mobile reading margins and section headings; retain legal-review notices only in the relevant legal pages.

- Harden CSV export against formula-like strings hidden behind repeated Unicode byte-order marks and leading whitespace.

- Expand the AI agent schema with legal footer, SEO and data-download examples, including native Python comment syntax for compatible macros.

- Improve the official homepage introduction and link readers to the API, authoring, agent resources, publishing guide and complete changelog.

- Showcase a compact Python dashboard with copyright, computed metrics and three charts in the README, while retaining the simple website starter guide.

## 0.1.2 — responsive reading, navigation and Markdown fixes

- Justify opt-in prose and ordinary Markdown list items on desktop and mobile, with normal final-line alignment and language-aware hyphenation; keep the existing layout and UI alignment.
- Remove the full-page focus outline without losing keyboard focus cues for skip and back-to-top links. Verify the official site in Chromium and iPhone-sized WebKit.
- Simplify the README to a minimal getting-started example; retain the complete interactive dashboard as a separate example.
- Rewrite explicit generated `/route/index.html` links to portable relative paths, retaining queries and section fragments on nested pages.
- Support safe angle-bracket autolinks and multi-backtick inline code spans, including literal pipes in Markdown table cells.
- Highlight the current reading section in the table of contents on interactive pages, with native links retained in script-free mode.

## 0.1.1 — library, UI and publishing improvements

- Make repeated static builds incremental: leave byte-identical pages, download assets and the manifest untouched while retaining ownership and stale-file safeguards.

- Improve built-in search with highlighted matching words, contextual excerpts for deep matches, clearer result rows, and faster repeated queries.

- Enforce the 1 MiB UTF-8 data export budget incrementally for CSV and JSON, including headers and line endings.

- Refine chart grids with aligned data disclosures, compact donut plots, responsive small multi-series lines, wrapping legends, and line-pattern swatches that do not rely on color alone.

- Showcase three charts from one Python dataset in the README quickstart; validate the example and capture previews using the pinned public package.

- Fix repeated fragment links to hidden tabs and nested disclosures. Make horizontally scrollable code regions keyboard-focusable with localized accessible labels, plus improve toolbar wrapping on mobile.

- Add site-wide and per-page prose alignment with `@text-align` and `@page-text-align`, responsive justification, readable line lengths, plus the script-free `@back-to-top` navigation helper.

- Add `@checklist` and `@check` for responsive, accessible, localized read-only task lists with automatic completion counts, available in the agent catalog and script-free runtime.

- Clarify the first-run experience: install, create one Python document, then run it. Simplify the README and synchronize the official quickstart.

- Improve narrow-screen documentation navigation with a native, keyboard-accessible page menu and current page label.
- Preserve semantic tables inside focusable scroll regions, with clearer headings and data rows.
- Fix search reopening after Escape and accurately describe the truncated result list.
- Keep Vercel production pinned to the verified PyPI revision while pull-request previews can render unreleased code.

## 0.1.0 — initial public beta

- Initial PyPI release, with MIT source code and CC BY 4.0 official documentation.
- Python-native web publishing for humans and AI agents, including visual reports, documentation, a versioned authoring catalog and structured diagnostics.
- Public installation and contribution guidance; future releases will focus on functionality, UI/accessibility, performance and bug fixes.

## Human and agent authoring

- Add a versioned JSON authoring catalog and safe source diagnostic reports through Python and the CLI.
- Serve version-matched agent documentation, llms.txt and schema.json through the official Python application.
- Refine heading hierarchy, metric cards, charts and responsive layouts. Refresh the one-file README example and keep only its referenced screenshots in Git.
- Narrow the Vercel function bundle to runtime sources and required documentation.

## Permanent links and documentation references

- Add `@heading-id` and `@anchor` for author-selected stable fragments, with page-local duplicate and reserved-ID validation and collision-free automatic anchors.
- Add `@footnote` definitions and Markdown footnote references, first-reference numbering, localized accessible backlinks, and strict reporting of missing or unused definitions.
- Add `@toc-depth 2|3|4` and report explicit anchors and table-of-contents depth in document inspection.
- Update the live documentation, executable example, Python tests and browser checks. All features work without runtime scripts.

## Publication dates and breadcrumb navigation

- Add `@updated`, `@published` and `@reviewed` for explicit, localized section dates with semantic time elements and optional custom labels.
- Add `@page-updated` for a visible page-level date, document inspection and opt-in sitemap lastmod. Never infer modification dates from deployment time.
- Add native `@breadcrumbs` and `@crumb` with accessible current-page markers and portable, audited links.
- Demonstrate the new macros in the official documentation and a standalone example; cover native Python, script-free output, calendar validation, sitemap and browser behavior.

## Heading design and presentation

- Refine responsive navigation, page typography, hero spacing, focus states and surface styling across both color modes.
- Add per-page `@hero-style panel|minimal|banner` and `@heading-links on|off`, plus `@heading` with levels 2–4 and optional descriptions, and `@subsection` as a level-three shortcut.
- Preserve unique anchors, search text, native semantics and static output; update the official site, guide and visual regression checks.

## Social preview metadata

- Integrate the optional SEO and Open Graph directives with the existing canonical URLs, sitemap, robots and page description system. Validate absolute image URLs and escape metadata.

## Stacked charts and document search controls

- Add dependency-free stacked and 100% stacked bar charts with signed baselines, normalized percentages, exact data tables and localized accessible descriptions.
- Add per-page `@search on|off` and report search inclusion through document inspection. Exclude the official legal pages from the internal index without restricting access.
- Improve keyboard search dismissal and suggest close macro names when source validation encounters a typo.
- Update live examples, documentation, release tests and the minimal README.

## Refined publishing UI and quickstart

- Polish the visual hierarchy with a refreshed hero, heading rhythm, cards, buttons, metrics and chart panels.
- Make the table of contents a native collapsible disclosure, with compact access above content on narrow layouts.
- Add keyboard-focusable chart viewports, compact mobile bar charts, improved data-table disclosure and streamlined single-page navigation.
- Introduce a short one-file quickstart combining sections, Markdown, Python metrics and a chart, with a matching live documentation example and real browser capture.

## In-memory development and HTTP polish

- Replace temporary HTML live-preview builds with isolated Python subprocess snapshots transported entirely in memory, including opt-in source and data downloads. Keep the last valid application on rebuild failure.
- Share routes and download handling between local live preview and production WSGI, including proper methods, redirects and removal of stale routes.
- Add responsive, localized, brand-aware 404 and 405 pages with a safe homepage link and no browser scripts.
- Add optional private browser cache revalidation with content-based ETags and body-free 304 responses; default to no-store.
- Add Python regression and browser coverage, and document both memory-only server modes.

## Python-native hosting

- Add a standard-library WSGI application factory and the CLI --serve mode, with no HTML output directory.
- Serve declared pages, source/data downloads and sitemaps from memory; validate links and reject unknown paths and unsupported methods.
- Move the official Vercel site to a Python function and maintain its release approval and source freshness gates.
- Test the official application directly in Python and Chromium; retain opt-in static export.

## Technical guide composition

- Add responsive two-pane split layouts with optional 60/40 proportions, semantic property lists and automatic unified code diffs from Python strings.
- Include bounded, escaped, localized diff rendering with context, change counts and final-newline handling, without executing the compared text.
- Add a standalone technical guide, live examples, source validation and Python-only regression and browser coverage.

## Responsive UI composition

- Add auto-fitting component grids, fully clickable link cards, profile cards with optional portraits, ordered timelines and native FAQs.
- Improve the official homepage with a wider layout, clearer navigation cards and a first-page quickstart.
- Add keyboard-accessible, theme-aware components that work without browser scripts.
- Include a standalone UI example and live component gallery.
- Add `inspect_document()` and `--inspect` to report document structure and output paths as JSON without running Python code.

## Technical documentation components

- Render display-only nested project trees, HTTP endpoint reference cards and keyboard shortcut labels from Python document macros.
- Add an optional wide layout for data-heavy pages without changing the existing default.
- Demonstrate every new component in the official documentation; all four options work without browser scripts.

## Comparative charts and polished data reports

- Add native area and horizontal bar charts, plus grouped bars and multi-series lines through `@chart-series`, with adaptive legends and exact data tables.
- Improve axis scales with rounded ticks, accurate handling of small and tightly clustered numeric ranges, and responsive label spacing.
- Add optional table captions and explicit column selection/reordering.
- Support Pandas- and Polars-compatible dataframe exports and enforce the JSON limit during serialization.
- Expand the official gallery and Python-only regression and browser coverage.

## Structured guides and downloadable data

- Organize documentation sidebar pages with group headings and optional previous/next links; hide the table of contents per page.
- Publish explicit CSV and JSON downloads from Python variables, with portable links, spreadsheet formula protection, a 1 MiB limit and generated-file ownership safeguards.
- Include exported data in ZIP bundles and validate it before writing output.
- Add live downloadable chart data to the official documentation.

## Native charts and documentation navigation

- Render bar, line, scatter and donut charts from Python records without optional plotting packages, using adaptive theme colors and expandable exact-value tables.
- Add an optional documentation sidebar with responsive navigation and grouped primary/secondary actions.
- Publish a live chart gallery with the exact code and data for every graph.
- Streamline the README around the one-file workflow, executable reports and package documentation.

## Executable documents and refined UI

- Add uniquely named build-time Python cells with syntax highlighting, bounded captured stdout, clear failure behavior and explicit non-executing API fallback.
- Add inert code macros, namespace results and generated Markdown, with escaped output and shared Python state.
- Add nested Markdown lists, multi-line quotes, GitHub-style alerts and filename-labelled fences.
- Add lead paragraphs, structured admonitions, badges, quotes, definitions, hero subtitles and secondary buttons.
- Refine responsive navigation, page typography, hero presentation, cards, tables of contents, print styles and output panels.
- Demonstrate actual cell execution in the official documentation and verify the example using Python-only tests.

## Python-first publishing

- Add script-free output with `@runtime static`, including a strict browser script policy and native HTML fallbacks.
- Add `@theme dark|light` to choose the initial palette without changing the existing dark default.
- Export deterministic, link-audited ZIP bundles via `--archive` and `export_zip()`.
- Remove injected JavaScript from browser quality checks; exercise clipboard, layout and image checks through Python. Add a regression test that prevents JS test files and script injection.
- Preserve manual-refresh live development for script-free previews. Update the standalone official guide and examples.

## Component toolkit and identity

- Add keyboard-accessible tabs with no-script and deep-link support, numbered steps and native progress bars.
- Expose public Python functions for starter creation, in-memory HTML rendering, no-write link validation and theme palette generation.
- Include external code snippets from explicitly selected local text files and optional line ranges, without executing them.
- Add an original bundled ScriptoBello logo and support custom logos/favicons.
- Make exported source links downloadable even on ordinary static hosts.
- Watch more local code formats during preview; synchronize the documentation with bundled brand assets.
- Simplify the README and document the new components with a live gallery.

## Language-aware publishing and Python-only quality checks

- Highlight fenced code by language in Python: Python, JavaScript, TypeScript, Shell, JSON, HTML/XML, CSS, SQL, YAML, TOML and R; preserve the original source with safe plain-text fallback.
- Add language labels, adaptive syntax palettes, clearer code toolbars, aligned cards and responsive navigation.
- Add opt-in source downloads with portable relative links and generated-file ownership safeguards.
- Brand the official public preview with #40E0D0 and offer its standalone documentation source as a download.
- Replace standalone JavaScript tests and Node setup with Python-based Chromium integration tests; validate the same strict hosting build in CI.
- Keep the Vercel editable build isolated using managed uv; the final PyPI release remains gated.

## Authoring toolkit and public documentation preview

- Add three scaffold templates in direct or native Python mode: website, docs and report.
- Add non-executing source checks and strict static builds that audit links before writing output.
- Add deployment metadata, per-page descriptions, opt-in XML sitemaps and draft noindex directives.
- Add aligned Markdown tables, read-only checklists and strikethrough.
- Improve preflight for output parent-file collisions and detect unclosed fences during source validation.
- Prepare the approved public development preview on Vercel using the editable repository, with the final PyPI release pathway still separately gated.

## Official documentation and legal footer

- Preserve site-wide copyright, rights, license, terms, privacy, cookies, legal notice and contact macros with localized links; add repeatable custom footer links and pages excluded from the primary menu.
- Add safe, local Markdown includes and correct nested backtick fence handling.
- Generate the complete standalone `website/scriptobello_web.py` document from modular guides, release notes and package version.
- Require documentation synchronization with every runtime source change and verify the link audit and standalone wheel build in CI.
- Prepare a static Vercel project configuration locked to an approved PyPI release and legal review; no deployment or package upload.

## Advanced publishing polish

- Add calculated metric cards (`@metric`) and accessible expandable sections (`@details`).
- Localize generated interface labels and API chrome in English and Spanish.
- Render common Google and NumPy docstring fields as structured descriptions, with an escaped-text fallback for unfamiliar forms.
- Add copy controls to fenced code, a skip-to-content link and keyboard search.
- Add offline `--check-links` validation of generated pages, anchors and duplicate IDs.
- Protect runtime element IDs and reject case-colliding or Windows-reserved routes for portable exports.
- Add optional `plots` and `dev` installation extras; default install remains dependency-free.
- Add a runnable Spanish dashboard and regenerate real README screenshots.
- Keep the private initial release at 0.1.0; no package upload.

## Documentation polish

- Rewrite the README around the project's strengths and three runnable Python-document examples.
- Include five real browser screenshots (desktop themes, mobile layout, API reference and data report).
- Move the detailed usage material into the user guide and add screenshot regeneration to CI.
- No runtime API or version changes.

## 0.1.0 (stable initial version; private)

- Promote the release candidate after its full compatibility matrix, Chromium
  smoke test, wheel installation and distribution metadata validation passed.
- No functional changes from `0.1.0rc1`; the public release is still pending.

## 0.1.0rc1 (private release candidate)

- Make all direct-document README examples Python-highlighted code fences.
- Add responsive nested cards, columns and galleries, plus portable images.
- Add document description, language and footer macros.
- Add safe Python token highlighting in rendered fenced code blocks.
- Add `--check` and `--version` CLI switches.
- Track generated pages with a manifest and protect unrelated or manually edited output.
- Expand packaging checks and add a release checklist. No publication.

## 0.1.0.dev4 (private development)

- Default CLI preview now reloads after source or local dependency changes.
- Rebuilds run in an isolated interpreter and retain the last successful site after errors.
- Preview-only reload script is never included in static exports.
- Add opt-in recursive `@autodoc-package` with public submodule discovery and visible import errors.
- Add wheel build and clean-environment installation verification.
- Add integration tests for preview recovery and package documentation.
- No publication or open-source license assignment.

## 0.1.0.dev3

- Primary document extension is `.py`; legacy `.sbd` is still accepted.
- Both native Python and direct macro documents are detected automatically.

## 0.1.0.dev2

- API references with signatures, class methods and properties.
- Static search, section anchors, table of contents, portable relative links.
- Expanded Markdown subset, callouts and optional Matplotlib graphics.

## 0.1.0.dev1

- Direct macro syntax.
- Single-color palette generation, dark-first themes and a persistent theme toggle.

## 0.1.0.dev0

- Initial editable package with native Python comments, HTML export, tables,
  navigation and introductory API documentation.
