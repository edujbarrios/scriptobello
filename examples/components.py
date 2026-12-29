import scriptobello

@title ScriptoBello components
@logo scriptobello
@color #40E0D0
@hero Your first release

@python
completed = 3
total = 4
@end

@progress completed | total | Release readiness

@section Installation

@tabs Installation commands
@tab Development
```bash
pip install scriptobello
```
@end
@tab Validate
```bash
scriptobello web.py --check-links
```
@end
@end

@section Publish your project

@steps Publishing steps
@step Write
Create a Python document with your content.
@end
@step Preview
Check your site in the browser.
@end
@step Publish
Export HTML with the strict build command.
@end
@end
