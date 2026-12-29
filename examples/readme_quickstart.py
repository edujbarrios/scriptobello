import scriptobello

@title Studio report
@color #40E0D0
@hero A quarter in numbers | A report for humans and AI agents.
@hero-style banner
@heading-links on
@toc-depth 2

@python
sales = [
    {"Month": "Jan", "Sales": 18},
    {"Month": "Feb", "Sales": 26},
    {"Month": "Mar", "Sales": 34},
]
total = sum(row["Sales"] for row in sales)
best = max(row["Sales"] for row in sales)
@end

@section Overview | Python computes these values from the same data.
A simple report using **Markdown** and real Python data.

@columns 2
@metric total | Total sales
@metric best | Best month | March
@end

@section Monthly activity | Three months of sales, visualized directly from Python.
@chart bar | sales | Month | Sales | Quarterly sales

@footer Built with ScriptoBello
