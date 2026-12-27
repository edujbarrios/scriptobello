import scriptobello

# @title: ScriptoBello
# @page: Home | /
# @hero: Write Python. Publish the web.
#
# A small site written in a single **executable Python file**.
# @button: Read the docs | /reference/
#
# ## Example data

records = [
    {"Month": "January", "Sales": 120},
    {"Month": "February", "Sales": 185},
]

# @table: records
#
# @page: API reference | /reference/
# @autodoc: scriptobello

if __name__ == "__main__":
    scriptobello.run()
