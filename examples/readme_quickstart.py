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
