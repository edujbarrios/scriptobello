import scriptobello

@title Sales channels
@color #40E0D0
@hero A closer look at sales | Compare totals and shares.
@width wide

@python
channels = [
    {"Month": "Jan", "Online": 12, "Retail": 6},
    {"Month": "Feb", "Online": 17, "Retail": 9},
    {"Month": "Mar", "Online": 26, "Retail": 8},
]
total = sum(row["Online"] + row["Retail"] for row in channels)
@end

@section Overview
@metric total | Total sales
@chart-series stacked | channels | Month | Online, Retail | Sales by channel
@chart-series stacked-percent | channels | Month | Online, Retail | Sales mix by channel
@table channels | Original records

@footer Built with ScriptoBello
