import scriptobello

@title My first report
@color #40E0D0
@hero Hello, Python! | A report made from one file.

@python
sales = [{"Month": "Jan", "Sales": 18}, {"Month": "Feb", "Sales": 26}]
total = sum(row["Sales"] for row in sales)
@end

## Results
@metric total | Total sales
@chart bar | sales | Month | Sales | Monthly sales
