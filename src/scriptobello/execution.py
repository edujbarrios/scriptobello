"""Execute explicitly trusted Python cells and capture bounded text output."""
from contextlib import redirect_stdout
from io import TextIOBase


OUTPUT_LIMIT = 65536
OUTPUTS_KEY = "__scriptobello_cell_outputs__"


class CellOutput(TextIOBase):
    """Bound retained stdout without interrupting the author's Python program."""

    def __init__(self):
        self.parts = []
        self.remaining = OUTPUT_LIMIT
        self.truncated = False

    @property
    def encoding(self):
        return "utf-8"

    def writable(self):
        return True

    def write(self, text):
        if not isinstance(text, str):
            raise TypeError("Cell output requires text")
        if self.remaining and text:
            self.parts.append(text[:self.remaining])
        if len(text) > self.remaining:
            self.truncated = True
        self.remaining = max(0, self.remaining - len(text))
        return len(text)

    def value(self):
        return "".join(self.parts), self.truncated


def execute_document(document, program, namespace, filename):
    """Run direct document code once, with shared globals and captured cell stdout."""
    cells = {}

    def visit(block):
        if block.kind == "exec":
            code = compile("\n" * block.line + block.code + "\n", filename, "exec")
            cells[block.line] = (block.value.partition("|")[0].strip(), code)
        for child in block.children:
            visit(child)

    for page in document.pages:
        for block in page.blocks:
            visit(block)
    compiled = compile(program, filename, "exec")
    if not cells:
        exec(compiled, namespace)
        return
    outputs = {}

    def run_cell(line):
        name, code = cells[line]
        output = CellOutput()
        with redirect_stdout(output):
            exec(code, namespace)
        outputs[name] = output.value()

    namespace["__scriptobello_run_cell__"] = run_cell
    try:
        exec(compiled, namespace)
    finally:
        namespace.pop("__scriptobello_run_cell__", None)
    namespace[OUTPUTS_KEY] = outputs
