import scriptobello

@title Executable report
@color #40E0D0
@runtime static
@hero A report that runs | From Python calculations to readable documentation
@lead Run your analysis at build time and share the output as ordinary HTML.
@badge success | Reproducible example

@section Calculate the result

@exec analysis | Calculate the average
from statistics import mean

scores = [82, 91, 94, 97]
average = mean(scores)
print(f"Mean score: {average:.1f}")
@end

@result average | Average score

@python
summary = f"**Summary:** {len(scores)} observations were included."
@end
@markdown summary

@admonition tip | Why is this reproducible?
The code runs exactly once in document order. The resulting page works without Python or JavaScript in the browser.

- Inputs
  - Four example scores
- Output
  1. Mean score
  2. A published report
@end

> [!NOTE]
> The numbers are illustrative, not real project measurements.

@definition Build-time | Python runs when the site is generated.

@section Inspect a second cell
@exec followup | Reuse the earlier calculation
print(f"Maximum: {max(scores)}")
@end
