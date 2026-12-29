import scriptobello

@title Sales report
@color #40E0D0
@hero A report from one file

@exec analysis | Prepare the data
sales = [
    {"Month": "Jan", "Sales": 18},
    {"Month": "Feb", "Sales": 26},
    {"Month": "Mar", "Sales": 34},
    {"Month": "Apr", "Sales": 29},
]
total = sum(row["Sales"] for row in sales)
print(f"Total sales: {total}")
@end

@metric total | Total sales
@chart bar | sales | Month | Sales | Monthly sales
@chart line | sales | Month | Sales | Sales trend
@chart donut | sales | Month | Sales | Sales by month
