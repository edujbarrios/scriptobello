import scriptobello

@title Studio report
@color #40E0D0
@hero A quarter in numbers | Sales, targets, plus monthly contribution.
@hero-style banner
@heading-links on
@toc-depth 2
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

@section Overview
Monthly sales rose throughout the quarter, exceeding the target in February and March. The figures below use one Python dataset for every metric and visualization.

@columns 2
@metric total | Total sales
@metric best | Best month
@end

@section Monthly activity
@grid spacious
@chart bar | sales | Month | Sales | Quarterly sales
@chart donut | sales | Month | Sales | Share of quarterly sales
@end

@section Performance vs target
@chart-series line | sales | Month | Sales, Target | Sales vs target

@footer Built with ScriptoBello
