import scriptobello

@title Studio analytics
@color #40E0D0
@hero Quarterly performance | Revenue, growth and targets in one report.
@hero-style banner
@width wide

@python
sales = [
    {"Month": "Jan", "Revenue": 18000, "Target": 20000},
    {"Month": "Feb", "Revenue": 26000, "Target": 25000},
    {"Month": "Mar", "Revenue": 34000, "Target": 30000},
]
total = sum(row["Revenue"] for row in sales)
revenue = f"${total:,}"
growth = f"{sales[-1]['Revenue'] / sales[0]['Revenue'] - 1:+.0%}"
attainment = f"{total / sum(row['Target'] for row in sales):.0%}"
@end

@section Performance overview
Revenue increased every month, finishing above the quarterly target.

@columns 3
@metric revenue | Quarterly revenue
@metric growth | Growth since January
@metric attainment | Target attainment
@end

@section Revenue breakdown
@grid spacious
@chart bar | sales | Month | Revenue | Monthly revenue
@chart donut | sales | Month | Revenue | Revenue share
@end

@section Revenue vs target
@chart-series line | sales | Month | Revenue, Target | Actual vs target

@footer Built with ScriptoBello
