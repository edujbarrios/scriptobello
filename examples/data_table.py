import scriptobello

@title Explore a Python dataset
@theme light
@hero Service catalogue | Filter and sort a self-contained snapshot.

@python
services = [
    {"Service": "Café API", "Region": "Europe", "Latency (ms)": 42.8},
    {"Service": "Search", "Region": "Asia", "Latency (ms)": 105.2},
    {"Service": "Reports", "Region": "Europe", "Latency (ms)": 9.5},
    {"Service": "Storage", "Region": "Americas", "Latency (ms)": 68.3},
]
@end

@section Services
Try filtering by region or sorting by latency. All rows remain available in the script-free output.

@data-table services | Service latency | Service, Region, Latency (ms)
@download-data services.csv | services | Download the full dataset
