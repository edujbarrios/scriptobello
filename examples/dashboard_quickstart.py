import scriptobello

@title Project Atlas
@color #40E0D0
@hero Project Atlas | Final report · Website redesign · Completed
@hero-style banner
@width wide

@python
milestones = [
    {"Phase": "Discovery", "Planned": 10, "Actual": 10},
    {"Phase": "Design", "Planned": 20, "Actual": 18},
    {"Phase": "Build", "Planned": 30, "Actual": 28},
    {"Phase": "Launch", "Planned": 10, "Actual": 9},
]
planned = sum(row["Planned"] for row in milestones)
actual = sum(row["Actual"] for row in milestones)
completed = f"{len(milestones)}/{len(milestones)}"
duration = f"{actual} days"
saving = f"{1 - actual / planned:.0%}"
@end

@section Executive summary
**Project Atlas** is a fictional example of a completed website
redesign. The objective was to simplify navigation, improve the
mobile experience and deliver a maintainable publishing workflow.

@columns 3
@metric completed | Milestones delivered
@metric duration | Total phase duration
@metric saving | Time saved vs plan
@end

@section Delivery results
@grid spacious
@chart-series grouped-bar | milestones | Phase | Planned, Actual | Planned vs actual days
@chart donut | milestones | Phase | Actual | Effort by phase
@end

@section Analysis and conclusions
The project completed all four milestones in **65 phase-days**,
compared with 70 planned. This represents a saving of five days
(approximately 7%).

### What worked well

- Discovery established a clear scope before implementation.
- Design and development finished ahead of their estimates.
- Launch was completed in nine days instead of ten.

### Lessons learned

The build phase accounted for the largest share of total effort.
Future projects should reserve sufficient time for integration
and accessibility testing.

> The delivery figures describe schedule performance, not user
> satisfaction or business impact. Those require separate evidence.

@section Deliverables and next steps

| Deliverable | Status |
| --- | --- |
| Responsive website | Completed |
| Design system | Completed |
| Publishing documentation | Completed |

**Next step:** collect post-launch feedback and measure usability
before planning the next iteration.

@footer Project Atlas · Final project report
