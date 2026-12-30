# ScriptoBello <img src="https://raw.githubusercontent.com/edujbarrios/scriptobello/main/src/scriptobello/assets/logo.png" align="right" width="90" alt="ScriptoBello logo">

**One Python file. One command. A website.**

For humans and AI agents. Build websites, documentation and data reports with Python and Markdown — no frontend framework required.

[Documentation](https://scriptobello.vercel.app) · [Examples](https://github.com/edujbarrios/scriptobello/tree/main/examples) · [PyPI](https://pypi.org/project/scriptobello/)

## See it in action with an example

**1. Install** (Python 3.11+)

```bash
pip install scriptobello
```

**2. Create `report.py`**

```python
import scriptobello

@title Studio report
@color #40E0D0
@copyright 2026 | Example Studio
@hero A quarter in numbers | Sales and performance at a glance.
@hero-style banner
@width wide

@python
sales = [
    {"Month": "Jan", "Sales": 18, "Target": 20},
    {"Month": "Feb", "Sales": 26, "Target": 25},
    {"Month": "Mar", "Sales": 34, "Target": 30},
]
total = sum(row["Sales"] for row in sales)
best = max(sales, key=lambda row: row["Sales"])["Month"]
@end

@section Quarterly results
Sales grew throughout the quarter.

@columns 2
@metric total | Total sales
@metric best | Best month
@end

@grid spacious
@chart bar | sales | Month | Sales | Monthly sales
@chart donut | sales | Month | Sales | Sales share
@end

@chart-series line | sales | Month | Sales, Target | Sales vs target
@footer Built with ScriptoBello
```

![Rendered ScriptoBello dashboard with sales metrics, bar, donut and line charts, and copyright footer](https://raw.githubusercontent.com/edujbarrios/scriptobello/main/docs/images/readme-quickstart-desktop.png)

**3. Run it yourself**

```bash
python -m scriptobello report.py
```

Open the local address shown in your terminal. Changes reload automatically.

[Live expanded dashboard](https://scriptobello.vercel.app/data/#one-file-quickstart) · [Dashboard source](https://github.com/edujbarrios/scriptobello/blob/main/examples/dashboard_quickstart.py)

## Learn more

[Authoring](https://scriptobello.vercel.app/authoring/) · [Deployment](https://scriptobello.vercel.app/publishing/) · [AI agents](https://scriptobello.vercel.app/agents/) · [Changelog](https://github.com/edujbarrios/scriptobello/blob/main/CHANGELOG.md)

Contributions are welcome via [issues](https://github.com/edujbarrios/scriptobello/issues) and pull requests.

Code: [MIT](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE) · Documentation: [CC BY 4.0](https://github.com/edujbarrios/scriptobello/blob/main/LICENSE-CC-BY-4.0) · [Copyright © 2026 Eduardo Barrios](https://github.com/edujbarrios/scriptobello/blob/main/COPYRIGHT.md)
