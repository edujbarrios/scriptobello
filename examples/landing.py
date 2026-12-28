import scriptobello

@title ScriptoBello
@color #8B5CF6
@description Build documentation, portfolios and scientific reports directly from Python.
@language en
@footer Open publication with ScriptoBello.

@hero Write Python. Publish the web.

One file. One color. Beautiful publications.

@columns 3

@card Documentation
Generate navigable API references directly from imported Python packages.
@button Reference | /reference/
@end

@card Data
Render Python objects such as tables and Matplotlib figures.
@callout tip | Work with your existing scientific Python stack.
@end

@card Websites
Use responsive cards, galleries, links and local images.
@end

@end

@section Example

```python
import scriptobello

def greet(name: str) -> str:
    return f"Hello, {name}!"
```

@page Reference | /reference/
@autodoc scriptobello
