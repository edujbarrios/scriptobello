## Python variables and dynamic metrics

The leading imports and each `@python` block run in the same namespace. Layout components resolve names from the resulting namespace. Format values with Python before rendering; variable names, not arbitrary expressions, are accepted in data directives.

```python
import scriptobello

@title Dashboard

@python
total = 24
completed = 18
progress = f"{completed / total:.0%}"
records = [{"Month": "January", "Sales": 120},
           {"Month": "February", "Sales": 185}]
@end

@columns 2
@metric completed | Completed
@metric progress | Progress | Share of total work
@end

@table records
```

Use `@metric variable | Label | Optional detail` for an indicator card. Use `@table variable` with a list of mappings or compatible dataframe (including Pandas and Polars). Values are HTML-escaped. The author supplies the data; no dataframe package is required by ScriptoBello itself. Add `| Caption` for an accessible table caption and `| Column A, Column B` to choose and reorder named columns, for example `@table records | Sales overview | Sales, Month`. Omit the caption with an empty middle field if desired.

## Searchable and sortable tables (development preview)

Use `@data-table records | Caption | Column A, Column B` in the unreleased checkout. It accepts the same list of mappings or compatible dataframe as `@table`, including optional caption and column selection.

```python
@python
records = [{"Month": "Jan", "Actual": 18, "Target": 20},
           {"Month": "Feb", "Actual": 26, "Target": 24}]
@end

@data-table records | Monthly comparison | Month, Actual, Target
```

The filter matches all entered words across the displayed cells, ignoring case and accents. For tables with multiple columns, use **Search in** to restrict the filter to one displayed column. In the example below, select **Month** and type `Feb`. Switching columns applies the current query immediately. Escape keeps the chosen column. Reset restores **All columns**.

Click or keyboard-activate a column heading to sort ascending or descending. Python ranks numeric columns using the exact displayed decimals, including large integer IDs and scientific notation. Equal values retain their original order. Mixed columns use locale-aware natural text order. Missing keys and Python `None` appear as empty cells and sort last in either direction. A literal string such as `"None"` remains text.

If a filter finds no rows, the table suggests trying another filter. Press Escape in the filter field to clear the query and keep the current sort. Reset clears the filter and restores the original record order. Each table is independent, has a localized live row count, and requires no network calls or frontend dependencies.

The unfiltered table is still available when JavaScript is disabled or `@runtime static` is set. Printing includes all rows in the current order. CSV/JSON downloads are independently declared and always export the original complete dataset, not the filtered view. The whole displayed dataset is already public in the HTML; filtering is not access control. Use Python to select or aggregate large or sensitive datasets before publication.

[Try the live example below](#compare-multiple-series) or [run the standalone service catalogue](https://github.com/edujbarrios/scriptobello/blob/main/examples/data_table.py). This directive is not part of the 0.1.3 PyPI release.

## Comparing metrics (development preview)

The unreleased `@metric-change current | baseline | Label | Optional baseline label` directive shows the current value, signed absolute difference, relative percentage when the baseline is positive, and the original baseline. Use plain Python variable names, not expressions. Values must be finite `int`, `float` or `Decimal` numbers (booleans are not accepted; nonzero inputs must have decimal exponents between -300 and 300).

Increases and decreases are identified by an arrow and a signed number rather than color alone. The direction is descriptive, not an assessment of good or bad performance. A zero or negative baseline displays the absolute difference only. Values use up to 12 significant digits, and percentages up to four. Calculations and display use an isolated decimal context with round-half-even rounding. Custom precision, exponent limits and rounding traps in document code remain unchanged. It works in static and native Python comment mode.

```python
@python
current, previous = 1250, 1000
@end

@metric-change current | previous | Visits | Previous month
```

[Complete standalone example](https://github.com/edujbarrios/scriptobello/blob/main/examples/metric_change.py). The development preview includes live comparisons below.

## Tracking targets (development preview)

Use `@metric-goal current | target | Label` to show attainment, a native progress bar and the amount remaining or above target. Both names must reference finite Python numbers with the same input limits as comparison metrics. Current must be nonnegative and target must be positive.

```python
@python
visits, target = 1250, 1000
@end
@metric-goal visits | target | Monthly visits
```

This shows 125% and 250 above target. The bar stops at full capacity. Static pages and native Python comments are supported. [See the three goal states](#live-goal-tracking).

## Executable Python cells

Use an explicitly named `@exec cell-id | Optional title` block in a direct document to display syntax-highlighted Python alongside its captured stdout. Cell IDs must be unique. Each cell is a complete top-level Python block, shares the document's namespace and executes exactly once in document order with other Python blocks. Output is captured at build time, escaped, and limited to 65,536 characters per cell. Python exceptions fail the build; the cell is not a sandbox, and stderr is not published.

Normal `@python` blocks execute without displaying code. Fences, `@code` and `@code-file` are inert. `@result variable | Optional label` displays a namespace value as literal text, and `@markdown variable` renders a generated Markdown string without executing directives contained in it. The latter two work in native Python comment mode too.

The CLI runs trusted code when building, checking links or previewing. Use `--check-source` to validate syntax without execution. Programmatic rendering never runs cells; it displays their source and a "Not executed" notice instead. All referenced results must be provided through the namespace when using that API. The exported site works without Python in the browser.

The example below actually executes during the documentation build. [Complete standalone report](https://github.com/edujbarrios/scriptobello/blob/main/examples/executed_report.py).

## Visualizations

Use `@chart bar | records | X column | Y column | Title` for dependency-free charts, with bar, line, scatter, donut, area and horizontal types. Use `@chart-series bar|line|stacked|stacked-percent | records | X column | Y1, Y2 | Title` to compare two to five distinct value columns with a common axis. [Stacked charts](#stacked-and-percentage-charts) compare absolute composition or normalized percentages. Each chart is rendered in Python as SVG with the site's light/dark palette and a native expandable data table. Compact integer bar charts with short labels fit narrow screens; dense chart viewports are keyboard focusable and scroll horizontally without moving the whole page. Single-series charts other than donut accept up to 60 records; grouped and stacked bars accept up to 20 categories and multi-series lines up to 60. Donut charts accept up to five categories and require nonnegative values with a positive total. Scatter uses two numeric axes; line and area charts use record order. Bar and area charts include zero; numeric axes use readable rounded ticks. Compare series measured in the same units. [See the live chart gallery below](#chart-gallery) for copyable code and actual results.

### Matplotlib figures


Install Matplotlib as an optional dependency (or use the plots installation extra).

```python
import matplotlib.pyplot as plt

@title Scientific report
@color #0D9488

@python
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 4, 8])
@end

@plot fig | Growth over time
```

A compatible figure is embedded as a static PNG, with the description used as a caption and alternative text. No plot library is required by the visitor.

## Downloadable data

Use `@download-data filename.csv | variable | Label` or the same directive with a `.json` filename. A download button appears on the page and the file is written into the static site (and included in ZIP exports). Pandas- and Polars-compatible dataframes are converted to records automatically. CSV accepts a nonempty list or tuple of dictionaries with matching string columns and scalar values. Formula-like text and headers are prefixed with an apostrophe to protect spreadsheet users. ScriptoBello 0.1.3 also detects formula prefixes and tab or newline characters after leading whitespace or repeated Unicode byte-order marks. JSON accepts JSON-serializable values with finite numbers and preserves Unicode. Each file is limited to 1 MiB (UTF-8); filenames must be portable and unique within the site.

Downloads are public, opt-in build artifacts. Do not export credentials, private records, or personal data unintentionally. Validate your document with `--check-links` before publishing. See the [live download example](#download-the-example-data) below.

## Automatic documentation

```python
import my_library

@title My library
@page Home | /
@hero My project

@page API reference | /reference/
@autodoc my_library
```

The API renderer reads public functions, classes, signatures, parameter names, kinds, annotations, defaults, return types and docstrings. It includes declared public instance methods, class methods, static methods and properties. Common Google and NumPy field sections become structured lists; unfamiliar docstring formats remain escaped text.

Use `@autodoc my_library.ClassName` or `@autodoc my_library.function_name` for a specific object. Use `@autodoc-package my_library` to discover public submodules recursively. It imports the modules, so only use trusted packages; import failures are shown as warnings. Inherited class members are not yet documented.

The [public API reference](/api/) on this website is generated directly from the installed ScriptoBello package.

## Full examples

- [One-file quickstart with metrics and a chart](#one-file-quickstart)

- [Responsive website](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_website.py)
- [API documentation](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_docs.py)
- [Scientific report](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_report.py)
- [Spanish dashboard](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_advanced.py)
- [Footer and modular docs](https://github.com/edujbarrios/scriptobello/blob/main/website/scriptobello_web.py)
