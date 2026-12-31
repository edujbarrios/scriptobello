import scriptobello

@title Studio analytics
@color #40E0D0
@hero Quarterly sales dashboard | Live calculations from one Python dataset.
@hero-style banner
@width wide
@copyright 2026 | Example Studio

@python
sales = [
    {"Month": "Jan", "Sales": 18, "Target": 20},
    {"Month": "Feb", "Sales": 26, "Target": 25},
    {"Month": "Mar", "Sales": 34, "Target": 30},
]
total = sum(row["Sales"] for row in sales)
goal = sum(row["Target"] for row in sales)
attainment = f"{total / goal:.0%}"
best = max(sales, key=lambda row: row["Sales"])["Month"]
@end

@section Performance overview
@columns 3
@metric total | Total sales | Units this quarter
@metric attainment | Target achieved | Sales / target
@metric best | Best month | Highest sales
@end

@grid spacious
@chart bar | sales | Month | Sales | Monthly sales
@chart donut | sales | Month | Sales | Sales share
@end
@chart-series line | sales | Month | Sales, Target | Sales vs target
@download-data sales.csv | sales | Download sales
@footer Built with ScriptoBello
