import scriptobello
import demo_api

@title ScriptoBello
@color #8B5CF6
@page Home | /

@hero A website made from a single file

Publish beautiful pages with plain text, direct macros and Python.

- One executable document
- Dark-first themes and a single brand color
- Search and navigable API references

@callout tip | Try searching for **normalize** in the top navigation.

@button Explore the documentation | /reference/

@section Example data

@python
records = [
    {"Month": "January", "Sales": 120},
    {"Month": "February", "Sales": 185},
    {"Month": "March", "Sales": 240},
]
@end

@table records

@page API reference | /reference/

@hero Python-native documentation

@autodoc scriptobello

@section Example package

@autodoc demo_api
