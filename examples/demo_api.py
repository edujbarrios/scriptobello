"""Small sample package API for the documentation demonstration."""
__all__ = ["normalize", "Report"]


def normalize(value: float, maximum: float = 100.0) -> float:
    """Normalize a measurement to a fraction.

    Args:
        value: Measurement to normalize.
        maximum: Reference maximum, greater than zero.

    Returns:
        The normalized fraction.

    Examples:
        >>> normalize(25)
        0.25
    """
    return value / maximum


class Report:
    """A minimal report object for demonstration."""

    def __init__(self, title: str):
        self._title = title

    @property
    def title(self) -> str:
        """Title shown to readers."""
        return self._title

    def summary(self, count: int = 1) -> str:
        """Describe the report and its number of entries."""
        return f"{self.title}: {count} entries"

    @staticmethod
    def format_count(value: int) -> str:
        """Format an entry count for display."""
        return f"{value:,}"
