## Python variables and dynamic metrics

The leading imports and each `@python` block run in the same namespace. Layout components resolve names from the resulting namespace. Format values with Python before rendering; variable names, not arbitrary expressions, are accepted in data directives.

```python
import scriptobello

@title Dashboard

@python
total = 24
completed = 18
progress = f"{completed / total:.0%}"
records = [{"Month": "January", "Sales": 120},
           {"Month": "February", "Sales": 185}]
@end

@columns 2
@metric completed | Completed
@metric progress | Progress | Share of total work
@end

@table records
```

Use `@metric variable | Label | Optional detail` for an indicator card. Use `@table variable` with a list of mappings or compatible dataframe (including Pandas and Polars). Values are HTML-escaped. The author supplies the data; no dataframe package is required by ScriptoBello itself.

## Visualizations

Install Matplotlib as an optional dependency (or use the plots installation extra).

```python
import matplotlib.pyplot as plt

@title Scientific report
@color #0D9488

@python
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [2, 4, 8])
@end

@plot fig | Growth over time
```

A compatible figure is embedded as a static PNG, with the description used as a caption and alternative text. No plot library is required by the visitor.

## Automatic documentation

```python
import my_library

@title My library
@page Home | /
@hero My project

@page API reference | /reference/
@autodoc my_library
```

The API renderer reads public functions, classes, signatures, parameter names, kinds, annotations, defaults, return types and docstrings. It includes declared public instance methods, class methods, static methods and properties. Common Google and NumPy field sections become structured lists; unfamiliar docstring formats remain escaped text.

Use `@autodoc my_library.ClassName` or `@autodoc my_library.function_name` for a specific object. Use `@autodoc-package my_library` to discover public submodules recursively. It imports the modules, so only use trusted packages; import failures are shown as warnings. Inherited class members are not yet documented.

The [public API reference](/api/) on this website is generated directly from the installed ScriptoBello package.

## Full examples

- [Responsive website](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_website.py)
- [API documentation](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_docs.py)
- [Scientific report](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_report.py)
- [Spanish dashboard](https://github.com/edujbarrios/scriptobello/blob/main/examples/readme_advanced.py)
- [Footer and modular docs](https://github.com/edujbarrios/scriptobello/blob/main/website/scriptobello_web.py)
