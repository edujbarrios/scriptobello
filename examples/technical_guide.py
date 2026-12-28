import scriptobello

@title Technical guide
@color #40E0D0
@runtime static
@width wide
@hero From example to explanation | Document a change in one file.

@split left
@pane Example
@code python | config.py
timeout = 30
retries = 3
@end
@end
@pane What changed?
Increase the timeout to support slower connections. Add retries for temporary failures.
@end
@end

@properties Configuration
@property **Timeout** | `30` seconds
@property **Retries** | `3` attempts
@property Reference | [Configuration notes](#configuration)
@end

@python
old_config = "timeout = 10\n"
new_config = "timeout = 30\nretries = 3\n"
@end

@diff old_config | new_config | Configuration update
