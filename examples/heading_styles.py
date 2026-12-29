import scriptobello

@title Studio handbook
@color #40E0D0
@page Home | /
@hero-style banner
@hero A clear starting point | A single-file guide for the studio.
@actions
@button Read the handbook | /guide/
@button View a report | /report/ | secondary
@end

@page Handbook | /guide/
@hero-style minimal
@heading-links on
@hero Studio handbook | Practical guidelines for the whole team.
@heading 2 | Getting started | Find the tools and conventions you need.
@subsection Project setup | Start with one Python file.
@heading 4 | Naming files
Use a descriptive name for every document.

@page Report | /report/
@hero-style panel
@hero Monthly report | Theme-aware cards and charts.
@python
records = [{"Month": "Jan", "Sales": 18}, {"Month": "Feb", "Sales": 26}]
@end
@heading 2 | Activity | Sales recorded by month.
@chart bar | records | Month | Sales | Monthly sales
