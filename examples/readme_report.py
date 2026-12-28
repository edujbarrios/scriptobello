import matplotlib.pyplot as plt

@title Monthly report
@color #D97706
@hero A quarter of growth

A reproducible report generated from Python data.

@python
months = ["January", "February", "March"]
sales = [120, 185, 240]
records = [{"Month": m, "Sales": s} for m, s in zip(months, sales)]

fig, ax = plt.subplots(figsize=(4.5, 2.5), layout="constrained")
bars = ax.bar(months, sales, color="#D97706")
ax.bar_label(bars, padding=3)
ax.set_ylim(0, 280)
ax.set_ylabel("Sales")
ax.spines[["top", "right"]].set_visible(False)
@end

@columns 2
@card Monthly totals
@table records
@end

@card Sales trend
@plot fig | Sales increased across the quarter.
@end
@end

@callout note | The table and chart share the same Python data.
