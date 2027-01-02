import scriptobello

@title Monthly performance
@color #40E0D0
@width wide
@hero Monthly performance | Example figures for a fictional project.
@python
visits, previous_visits = 1250, 1000
tickets, previous_tickets = 16, 20
starts, previous_starts = 4, 0
visit_target = 1000
@end

@section Compared with last month
@columns 3
@metric-change visits | previous_visits | Visits | Previous month
@metric-change tickets | previous_tickets | Open tickets | Previous month
@metric-change starts | previous_starts | New projects | Previous month
@end

The signs show direction, not whether the change is good or bad.
A percentage is shown only when the baseline is positive.

@metric-goal visits | visit_target | Monthly visits

@footer Made with ScriptoBello
