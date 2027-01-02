Search results use the full toolbar width on phones. Previous and next page links stack on narrow displays, and navigation links and table-of-contents entries have larger touch targets.

Expandable details, FAQs and accordions share a consistent disclosure indicator and keyboard focus style. API signatures wrap long declarations within the reading area.

Section headings appear in a collapsible **On this page** navigation panel when the page table of contents is enabled. It works with keyboard controls and without browser scripts. In interactive pages the panel highlights the section you are reading, without changing your scroll position or URL.

## Site settings and navigation

The development checkout improves search ranking: exact heading matches and contiguous title phrases are preferred over unordered body matches. Search remains accent-insensitive and continues to match all entered terms. The first ten results appear immediately. Choose **Show more results** to reveal the next ten and focus the first new link. Arrow keys move between links and the button. Changing the query starts a fresh list. This feature is available in the development checkout.

Metadata directives apply to the entire site.

- `@title Project name` sets the site name; `@site` is an alias.
- `@color #8B5CF6` derives contrasting palettes automatically from a single HEX value (#RGB or #RRGGBB). New visitors see dark mode first.
- `@navigation sidebar` switches to a documentation-style sidebar; `@navigation top` is the default. On narrow screens the sidebar becomes a compact expandable page menu.
- `@nav-label API` optionally shortens the page label in the top navigation, sidebar and mobile menu. The full title remains in search, browser metadata and previous/next navigation. Place it after the page directive.
- `@nav-group Guides` groups consecutive visible pages under a sidebar heading. Put it after each relevant `@page` directive.
- `@pagination on` enables previous/next links at the bottom of visible pages (off by default). Hidden pages do not appear in the sequence.
- `@text-align justify` justifies paragraphs and ordinary Markdown list items on desktop and mobile, including full-width explanatory blocks. The last line stays start-aligned; language-aware hyphenation helps avoid large gaps without changing the layout. The default `@text-align start` keeps the conventional reading alignment. Use `@page-text-align start` or `@page-text-align justify` after a page directive to override the site setting. Headings, cards, code blocks, tables, checklists and navigation retain their original alignment.
- `@back-to-top on` adds an accessible link back to the main content at the end of each page. Use `@back-to-top off` (default) to omit it. It works without scripts.
- `@width wide` allows a wider main content area for dashboards, chart galleries and tables. Put it after the relevant `@page` directive; `@width normal` is the default.
- `@toc-state closed` starts the current page’s table of contents collapsed. Readers can open it with the keyboard or pointer. The default is `@toc-state open`. This setting has no effect if `@toc off` is set.
- `@toc off` hides the current page's table of contents; `@toc on` restores it. Heading anchors and search still work.
- `@search off` excludes the current page from the internal search index; `@search on` restores inclusion. Place it after the relevant page directive. The page remains published and accessible, including through its links; this is not privacy or authentication.
- `@theme dark` (default) or `@theme light` sets the initial palette; interactive viewers can still switch themes.
- `@runtime static` generates script-free pages with no browser-script controls. Native links, details, progress, all tab panels and language-aware code remain readable. Default `@runtime interactive` adds search, code copying, keyboard tabs and a theme toggle. The development checkout also supports [interactive data tables](/data/#searchable-and-sortable-tables-development-preview), with the original rows retained in static mode.
- `@description Text` sets the fallback HTML description.
- `@page-description Text` overrides the description of the current page; put it after the page directive.
- `@base-url https://example.com/docs/` enables canonical URLs, social metadata and a sitemap for a known deployment address.
- `@robots noindex` requests that crawlers not index a draft and omits the sitemap. It is not access control.
- `@language es` sets the document language and, for English or Spanish, localizes the built-in controls. Other tags fall back to English labels; author text remains unchanged.
- `@page Label | /route/` creates a page. The first page must be /. Paths are portable, ASCII routes and unique ignoring case; Windows-reserved names are rejected.
- `@page Label | /route/ | hidden` keeps a page out of the primary menu while still building it, indexing it for search by default, and allowing links. It is not an access control.
- `@hero Heading | Optional subtitle` creates a primary heading with an optional introduction; `@section Heading` creates a section heading.

Known internal links are rewritten to relative index.html paths for portable static hosting. Heading anchors and a table of contents are generated automatically.

## Section shortcuts and reading width

In ScriptoBello 0.1.3, place `@section-index inline` where readers should see a row of shortcuts. Choose `@section-index list` for longer titles. Both layouts stack on narrow phones and work without JavaScript. The [homepage](/) shows the list layout.

```python
@width reading
@toc off
@hero Field notes
@section-index inline
@section Observations
Record what you saw.
@heading-id 2 | next | Next steps
Plan the next visit.
```

The index uses every level-two heading on the page, including Markdown headings, in document order. It follows custom IDs and disambiguates repeated headings. It disappears when there are no matching headings. Use it once per page outside layout blocks. The sidebar table of contents remains independently configurable.

For articles, `@width reading` limits the main column to 42 rem on screen. It keeps the existing phone gutters and leaves print layout unchanged. The [release notes](/releases/) use this setting.

## Responsive UI compositions

- `@grid compact|balanced|spacious` creates an automatically wrapping grid (balanced by default). Each direct child block is a cell; close with `@end`.
- `@split equal|left|right` arranges exactly two `@pane Title` blocks. The default is equal; left or right gives that pane 60% of the available width after the gap. Titles are optional. Close each pane and the split with `@end`; on narrower screens panels stack.
- `@link-card Title | URL | Description` creates a full-card link with plain-text title and optional description. Internal links and explicitly exported downloads are rewritten portably.
- `@profile Name | Role | Image` opens a profile with optional role and image path or HTTP(S) URL. The portrait uses initials when omitted. Add any body components and close with `@end`.
- `@timeline Title` contains one or more `@event Date | Title` blocks, each closed by `@end`; close the timeline too. Dates are text and events retain author order.
- `@faq Title` contains `@question Question` blocks with answers and matching `@end`. Add `| open` to an individual question for an initially expanded answer. The native disclosure is keyboard accessible and needs no scripts. In the development preview, interactive FAQs with two or more questions also offer a button to expand or collapse all answers in that group. The button follows individual changes and leaves nested groups independent.

ScriptoBello 0.1.3 also supports an exclusive accordion: open one panel at a time in browsers supporting native grouped disclosures. Older browsers retain independently expandable panels. Each group is independent, and nested headings remain linkable.

```python
@accordion Configuration
@panel Basic options | open
Use the defaults to get started.
@end
@panel Advanced options
Adjust additional settings here.
@end
@end
```

The optional `| open` marker may occur on at most one panel in each accordion. The component works in static and native Python comment modes.


### Compact resource layouts

- `@link-list Title` creates a named navigation section. Add one or more `@link-item Label | URL | Optional description` rows, then close with `@end`. The entire row is focusable and clickable; labels and descriptions are escaped plain text. Internal links and opted-in downloads remain portable.
- `@banner Title | neutral or accent` creates an inline content panel with an accessible heading. The tone defaults to neutral. Include Markdown, actions or other nested components and close with `@end`. Banner titles are plain text.
- `@page-density compact` reduces spacing between sections, cards and grids without shrinking type or touch targets. Set it after `@page` (or before content in a one-page document). Other pages retain the comfortable default; `@page-density comfortable` explicitly selects that layout.

All three features are available in ScriptoBello 0.1.3 and work in static or native Python comment mode.

See the [live responsive UI component gallery](#responsive-ui-components).

## Technical documentation

- `@properties Heading` contains one or more `@property Name | Value` lines. Both fields support inline Markdown; the optional heading becomes a section anchor. Close the list with `@end`.
- `@diff before | after | Title` compares two Python string variables and renders a unified diff with context, addition/removal counts, and final-newline changes. The title is optional; the component reads no files and executes neither string. Each input is limited to 500 lines and 128,000 characters, and CRLF/CR line endings are normalized.
- `@file-tree paths | Caption` renders a nested tree from a Python list of relative path strings. End a directory path with `/`. Paths are display-only: no file is read. Folders sort before files; up to 150 paths and eight levels are accepted.
- `@endpoint GET | /v1/projects/{id} | Summary` opens an HTTP reference entry. Add explanatory Markdown, tables, code or other components, then close with `@end`. The heading gets a linkable anchor. This is documentation, not a live API request.
- `@shortcut Ctrl+K | Search` displays a keyboard shortcut with semantic key labels. Use plus signs to separate up to five keys.

See the [live technical component gallery](#technical-documentation-components) and [split layouts, properties and code diffs](#split-layouts-properties-and-code-diffs).

## Footer and legal links

```python
import scriptobello

@title My project
@footer Made with ScriptoBello
@copyright 2026 | Your name
@terms /terms/
@privacy /privacy/

@hero Welcome

@page Terms | /terms/ | hidden
# Terms of use
Your own reviewed terms.

@page Privacy | /privacy/ | hidden
# Privacy notice
Your own reviewed privacy information.
```

The footer is shared by every page. Add optional rights and license labels with `@rights` and `@license`. Use `@terms`, `@privacy`, `@cookies`, `@legal` and `@contact` for standard legal links with English or Spanish labels. Contact accepts an email address or URL. Use the repeatable `@footer-link` directive for custom links, including a copyright page or source repository. Use `@footer` for custom text. Copyright text and footer links are opt-in: ScriptoBello never assigns an owner or legal terms to your site. The copyright string is plain text; the footer supports the Markdown inline subset. Use your actual rights holder and reviewed documents.

## Markdown and code

Prose supports headings, bold, emphasis, links, lists, blockquotes, horizontal rules, inline code, and fenced code blocks. Raw HTML is escaped. Fenced code gets language-specific syntax highlighting, a language label, a focusable code region for keyboard scrolling, and a copy button (or manual selection if clipboard access is unavailable). Python uses the standard-library tokenizer; other supported languages use lexical highlighting generated in Python, not an external frontend library. Unknown languages remain plain, escaped text. This is a limited Markdown subset, not full CommonMark. Angle-bracket HTTP, HTTPS and mailto URLs become clickable links. Raw HTML and other schemes stay escaped. Inline code supports matching runs of one to 32 backticks, so a longer delimiter can contain literal backticks. Use padding spaces around a code span containing backticks at either edge.

### Semauri and web code blocks

**Development preview.** In a direct document, start a display-only block with the language name and close it with `@end` on its own line. The filename after the pipe is optional.

```text
@semauri | welcome.suri
let name be "Ada".
print "Welcome, " joined with name.
@end
```

Use `@semauri` or `@suri` for [Semauri](https://github.com/edujbarrios/semauri), `@typescript`, `@ts` or `@tsx` for TypeScript, `@javascript`, `@js` or `@jsx` for JavaScript, and `@css` or `@html` for styles and markup. These shortcuts display code without running it. The existing `@python` directive executes trusted Python. To display Python, use `@code python` or a Markdown fence.

For direct and native comment documents, label a Markdown fence with `semauri` or `suri`. The development checkout also recognizes `@code semauri` in direct documents and infers Semauri from `@code-file welcome.suri`. Use fences to show a literal line containing `@end`.

#### Rendered examples

```semauri | welcome.suri
# A greeting for each reader
let names be a list of "Ada", "Lin".
for each name in names:
    print "Welcome, " joined with name.
end.
```

```typescript | greeting.ts
interface Reader { name: string }
const welcome = (reader: Reader) => "Welcome, " + reader.name;
```

```css | greeting.css
.greeting { color: #0d9488; font-weight: 600; }
```

```html | greeting.html
<p class="greeting">Welcome, Ada</p>
```

### Reading long examples

In ScriptoBello 0.1.3, **Wrap lines** appears when a code sample is wider than its panel. Toggle it with a click, Enter or Space. Each example keeps its own setting. **Copy code** preserves the original line breaks and indentation even while wrapping is on. Printed examples wrap automatically.

Try narrowing the window and toggling the following example.

```python | report.py
report = {"title": "Quarterly observations", "columns": ["station", "sample_count", "average_temperature", "last_updated"]}
```

With scripts disabled, focus the code region and use the arrow keys to scroll. The mobile navigation menu also works without scripts. Its chevron points up while the menu is open.

### Supported languages

Python (`py`), JavaScript (`js`, `jsx`), TypeScript (`ts`, `tsx`), shell (`bash`, `sh`, `shell`), JSON, HTML/XML/SVG, CSS, SQL, YAML (`yml`), TOML and R are supported. Add the language immediately after the opening fence. Here are several examples as rendered by ScriptoBello:

```python
from statistics import mean

scores = [80, 91, 94]
print(mean(scores))
```

```javascript
const project = { name: "ScriptoBello", stable: false };
console.log(project.name);
```

```json
{"theme": "dark", "color": "#40E0D0", "version": 1}
```

```bash
scriptobello web.py --build --strict --output public
```

```sql
SELECT name, version
FROM packages
WHERE language = 'Python';
```

Syntax colors derive from the same HEX seed as the interface; switch the theme to see the accessible light palette. Code examples are inert, and copying returns the original snippet without markup.

### Rich Markdown and code labels

Indent adjacent list items to build nested lists (up to eight levels). Use a blockquote starting with `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]` or `> [!CAUTION]` for GitHub-style alerts. Consecutive quote lines form paragraphs. Add `| filename.py` after the language of a fenced code block to label it.

In direct document mode, use `@code python | example.py` and `@end` for explicitly inert code, or `@exec cell-id | Optional title` and `@end` for trusted executable cells. See [the executable example](/data/#executable-python-cells) for the distinction. Native Python comment documents can use fenced code and result macros.

### Downloadable source

Use `@download-source document.py` to export the complete source document, then `@button Download source | /document.py` to link to it. This is opt-in. The output is an exact copy, including all code and comments: review and remove secrets or private information before publishing. Use an output directory separate from the input file. This documentation uses this feature to make its own [standalone source](/scriptobello_web.py) available.

Use `@include content/guide.md` to organize a larger site into document-relative UTF-8 Markdown fragments. Includes are limited to 1 MiB and must remain within the document directory. They are rendered as Markdown only: Python blocks and macros inside a fragment are not executed. Links inside fragments use the same site-page link rules, not the fragment's filesystem directory.

### Tables, checklists and strikethrough

| Feature | Status | Count |
| --- | :---: | ---: |
| Starter templates | Ready | 3 |
| Documentation pages | Ready | 10 |

Use pipe-delimited rows with a colon at both ends of a separator for centered values, or a trailing colon for right alignment. Escape a pipe with a backslash or put it inside inline code. All rows must have the same number of cells.

- [x] Create the document
- [x] Validate the source
- [ ] Review the publication

Use Markdown task markers for read-only checklists, and `~~old text~~` for strikethrough: ~~old text~~. Status labels are localized in English and Spanish. The checkboxes are not interactive.

## Layouts and reusable components

```python
import scriptobello

@title Layout example

@columns 2
@card Start here
Read the documentation.
@button View docs | https://example.com/
@end

@card More
@details What is ScriptoBello?
It creates portable HTML from Python documents.
@end
@end
@end

@callout tip | Use @end to close every nested layout.
```

- `@button Label | URL` creates a primary link styled as a button; add `| secondary` for an outlined alternative. Group buttons or data downloads horizontally with `@actions` and close with `@end`.
- `@lead Text` creates introductory prose; `@badge success | Ready` adds a labeled status pill (neutral, info, success, warning, danger).
- `@quote Text | Attribution` and `@definition Term | Definition` create semantic quote and definition blocks.
- `@admonition tip | Optional title` opens an alert that can contain Markdown and other components. Close it with `@end`. Types: note, tip, info, warning, important, caution.
- `@callout note | Text` highlights a note, tip, info or warning.
- `@columns 2` (2, 3 or 4) and `@end` create responsive content groups.
- `@card Title` and `@end` create a card; the title is optional.
- `@details Title` and `@end` create an accessible expandable section. Use `@details-open Title` with the same body and closing directive to start expanded. Both work in the static runtime.
- `@gallery 3` and `@end` create a responsive image gallery (2–4 columns).
- `@image path.png | Alt text | Optional caption` embeds media. Local PNG, JPEG, GIF, WebP and AVIF files up to 10 MiB must stay inside the document directory. Explicit HTTP(S) image URLs also work, but require a network connection.
- `@end` closes the current layout or Python block.

## Additional components

Use these macros to add structured content, keeping authoring entirely in Python documents.

- `@logo scriptobello` uses the bundled project logo in the site navigation and as the favicon. For your own brand, give a local image path (or explicit HTTP(S) image URL). The site title remains accessible; the logo is decorative.
- `@tabs Label` contains one or more `@tab Title` blocks, each closed by `@end`; close the parent with another `@end`. Tabs support arrow keys, Home and End, and deep links to a heading open the appropriate panel. All panels remain readable if JavaScript is unavailable.
- In interactive mode, links to headings nested inside tabs or expandable details reveal every enclosing panel automatically, including when revisiting the same fragment.
- `@steps Label` contains `@step Title` blocks and presents a numbered, semantic ordered list.
- `@progress value | maximum | Label` renders a native accessible progress indicator. Use finite numbers or names of Python variables; values must be between zero and the positive maximum.
- `@checklist Title` contains one or more `@check done|pending|blocked | Label | Description (optional)` directives, closed with `@end`. The accessible progress indicator counts completed tasks; the states are author-defined and read-only. Labels and descriptions support inline Markdown.
- `@code-file examples/demo.py | python | 2:8` shows lines 2–8 from a document-relative source file without executing it. Both the language and inclusive range are optional; leave the language field empty to infer it, e.g. `@code-file demo.py | | 2:8`. Supported text/code files must be UTF-8, no larger than 256 KiB, and inside the document directory. Review their contents before publishing; the chosen lines are displayed publicly.

The live gallery below demonstrates tabs, steps, a progress indicator and checklists. For a standalone example, see [components.py](https://github.com/edujbarrios/scriptobello/blob/main/examples/components.py).

## Accessible controls

All pages have a skip-to-content link and responsive layouts. Interactive mode adds theme switching and local search. Open search with Ctrl/Cmd+K; use arrow keys and Enter to navigate results. Search covers included page titles, headings and the first 1,500 characters of text within each section. If every page opts out, the search control is omitted automatically. The theme toggle remains available.

See [data components and automated API documentation](/data/) for `@python`, `@metric`, `@table`, `@plot`, `@autodoc` and `@autodoc-package`.

## Troubleshooting

- If a layout reports an unclosed block, close each card, column group, details section or gallery with its own end directive.
- If a variable cannot be found, define it in a Python block or a leading import before building. Check spelling and remember that data components accept variable names, not arbitrary Python expressions.
- If a local file cannot be found, resolve it from the document directory. Includes must be regular local Markdown files; media paths must also remain inside the document directory.
- If a code sample contains a fenced block, use four or more backticks for its outer fence. A shorter inner fence remains literal.
- If the link audit finds an invalid path or anchor, use an existing page route or generated heading anchor and run the audit again.


## Comparison tables and glossaries

Use `@comparison Title | Row heading | Option A | Option B` to compare two to five options. Each `@compare Feature | Value A | Value B` row must supply a nonempty value for every option. All cells support inline Markdown. Reserve the pipe character for separating cells. The table has semantic row and column headers, and its scroll region is keyboard-accessible on narrow screens.

Use `@glossary Title` to group one or more `@definition Term | Explanation` entries in one semantic definition list. Terms appear alongside explanations when space allows and stack on narrow screens. Both components work without JavaScript.

```python
@comparison Compare publishing modes | Feature | Static HTML | Python server
@compare Hosting | Static host | Python runtime
@compare Python execution | At build time | When the application builds the document
@compare Interactive controls | Available by default | Available by default
@end

@glossary Publishing terminology
@definition Macro | A declarative directive such as `@hero`.
@definition Static export | HTML files generated using `--build`.
@definition Preview server | A local server that refreshes as the source changes.
@end
```

## Highlight lists

Use `@highlights Title` to group short takeaways. Each `@highlight Label | Description` creates one list item. Labels and descriptions support inline Markdown. The list adapts to the available width and works in static HTML.

```python
@highlights Publishing options
@highlight Preview | Check your changes locally with `--serve`.
@highlight Export | Build portable HTML with `--build`.
@highlight Deploy | Serve the site from a [Python application](/publishing/).
@end
```

Include at least one item, then close the list with `@end`.

## Page headings and hero styles

Use a page-level setting immediately after its page directive (or before content in a one-page document).

```python
@hero-style minimal
@heading-links on
@hero Getting started | Everything you need to publish.
@heading 2 | Installation | Install the library from PyPI.
@subsection First document | Save a single Python file.
@heading 4 | Troubleshooting
```

- **panel** (default): theme-aware visual panel.
- **minimal**: understated documentation title and fine divider.
- **banner**: centered presentation with the same automatic palette.
- **spotlight**: a spacious, accent-lit presentation with a subtle top rule.

### Rich hero composition

Use `@hero-size compact` on a guide or reference page to reduce the title size and vertical spacing while keeping buttons easy to tap. The default is `@hero-size standard`. Set the size once per page. It applies only to the first top-level hero.

```python
@page Guide | /guide/
@hero-style banner
@hero-size compact
@hero Installation | Set up your first Python project.
```

Use `@hero-command pip install scriptobello` to place a single copyable command below the actions in the first hero. The command appears as literal text and is never executed. The interactive runtime includes a localized copy button. Static builds keep the command selectable. Use this setting once per page.

The spotlight style balances the title and subtitle above the actions. On narrow screens the actions stack, and image layouts also adapt to the available space inside a sidebar.

The first top-level hero on a page can include a short eyebrow label, an optional image and up to four calls to action. These settings are page-specific; on mobile, the image stacks below the content and buttons become full-width on narrow phones.

```python
@page Home | /
@hero-style spotlight
@hero-align center
@hero-kicker Python-native documentation
@hero-command pip install scriptobello
@hero-action Get started | /guide/ | primary
@hero-action Source | https://example.com/project | secondary
@hero-action Learn more | #overview | ghost
@hero-image cover.png | Screenshot of the project
@hero Build with Python | Publish your project from a single file.
@section Overview
Project overview.
@page Guide | /guide/
@hero Installation guide
```

Use `@hero-align start|center` to override the style's default alignment. `@hero-kicker` and action labels are plain text. `@hero-image` accepts a document-relative PNG, JPEG, GIF, WebP or AVIF (embedded locally) or an HTTP(S) URL, with required alternative text. No image is fetched by Python. Omit the image for a text-only hero. The optional **ghost** variant is also available on ordinary `@button` links for lower-priority actions. These features require ScriptoBello 0.1.3 or later and work without JavaScript.

### Heading styles and anchors

In the development checkout, FAQ and data table scripts automatically take a different ID when a heading or explicit anchor already uses their default ID.

- `@heading 2|3|4 | Title | Optional description` and `@subsection Title | Optional description` use real headings with stable unique anchors. The latter is a shortcut for level 3.
- `@heading-links on` adds keyboard-focusable links beside level 2–4 headings, including Markdown and generated reference headings. Turn it off with `@heading-links off` (the default).

Descriptions accept inline Markdown and appear in the search index, while only the heading title appears in the table of contents. These directives work in native Python comment mode and without runtime scripts.

ScriptoBello 0.1.3 adds a page-level section treatment: `@section-style line` (default divider), `@section-style plain` (no divider), or `@section-style accent` (a theme-colored vertical rule). The H2 headings, descriptions and anchors retain their semantics. Mobile pages also receive wider, responsive reading gutters.


## Section and page dates

Place a date directly after any section, subsection, Markdown heading or paragraph.

```python
@section Installation
@published 2026-12-01
@updated 2026-12-29
@reviewed 2026-12-20 | Technical review
```

Each macro accepts a real calendar date in YYYY-MM-DD format and an optional plain-text label. It displays a localized machine-readable time element. English and Spanish are supported, including regional language tags; other languages use English labels and dates. A date is explicit rather than the time of rendering, so a rebuild cannot accidentally claim a content update.

Use `@page-updated 2026-12-29` after the page directive (or before content on a one-page site) to display the page's modification date in its first hero, or at the beginning of the content without a hero. This value is included in document inspection and in the page's sitemap lastmod if sitemap generation is enabled. Individual section dates do not automatically change the page's date.

## Breadcrumb navigation

```python
@breadcrumbs
@crumb Home | /
@crumb Documentation | /docs/
@crumb Installation
@end
```

Use one top-level breadcrumb trail per page, normally before the hero. A trail has two to eight items. All except its final item require safe URLs; the last item identifies the current page without a link. Internal links are portable and checked by the existing link audit. Breadcrumbs and dates also work in native Python comment mode and script-free output.

 
## Permanent section links and notes

```python
@heading-id 2 | install | Installation guide | Set up the package.
A sentence with a footnote[^source].
Another reference to the same note[^source].
@footnote source | See the [installation guide](/start/).
@anchor manual-location
@toc-depth 3
```

Use `@heading-id Level | ID | Title | Optional description` for a level-two, level-three or level-four heading whose fragment URL does not depend on its title. Use `@anchor ID` to mark an arbitrary location without adding a heading. The IDs must start with a lowercase ASCII letter, use at most 64 lowercase letters, digits, hyphens or underscores, and be unique on the current page. Runtime-reserved IDs are rejected; automatic headings and generated controls avoid explicitly reserved IDs.

Write Markdown references like `[^source]` in body paragraphs, lists, table cells or blockquotes. Define each note once per page with `@footnote source | Note text`, before or after its references. The note text accepts inline Markdown, including links. Notes are numbered in first-reference order and added to an automatic notes section after the page content, with an accessible backlink for every occurrence. Fenced and inline code remain literal. References inside headings, other macro labels or nested inline formatting are not interpreted as footnotes. Missing and unused definitions are reported during rendering, so run the link audit before publishing.

Use `@toc-depth 2|3|4` after the relevant page directive, or before content in a one-page document. Four is the default; two shows only level-two headings. The setting affects the table of contents, not search or fragment links. All four macros also work in script-free and native Python comment mode. See the [live example](#references-and-permanent-links).

### Responsive navigation and tables

In ScriptoBello 0.1.3, sidebar navigation becomes a compact native page menu on narrow screens. It shows the current page and works without scripts. Markdown tables, Python record tables and chart data retain native table semantics inside keyboard-focusable horizontal scroll regions. Use Tab to focus a wide table and arrow keys to navigate its overflow.
