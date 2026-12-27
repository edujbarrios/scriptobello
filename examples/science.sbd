import matplotlib.pyplot as plt

@title Scientific report
@color #0D9488

@hero Monthly results

This executable report combines Python data with a chart.

@python
labels = ["Jan", "Feb", "Mar"]
values = [120, 185, 240]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.bar(labels, values, color="#0D9488")
ax.set_ylabel("Sales")
ax.set_title("Monthly sales")
fig.tight_layout()
@end

@plot fig | Sales increased from January to March.

@callout note | Matplotlib is optional; the chart is embedded in the exported HTML.
