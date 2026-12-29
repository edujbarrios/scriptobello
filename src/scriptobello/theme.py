"""Generate accessible, single-seed light and dark palettes."""
import colorsys
import re

DEFAULT_COLOR = "#6D5BD0"


def normalize_hex(value: str) -> str:
    """Accept three- or six-digit hexadecimal CSS colors."""
    value = value.strip()
    if not re.fullmatch(r"#[\da-fA-F]{3}(?:[\da-fA-F]{3})?", value, re.ASCII):
        raise ValueError(f"Invalid color {value!r}; use #RGB or #RRGGBB")
    digits = value[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return "#" + digits.upper()


def _rgb(value: str) -> tuple[int, int, int]:
    value = normalize_hex(value)
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def mix(base: str, tint: str, amount: float) -> str:
    """Blend two sRGB colors with a tint fraction between 0 and 1."""
    return "#" + "".join(f"{round(a + (b - a) * amount):02X}"
                         for a, b in zip(_rgb(base), _rgb(tint)))


def luminance(value: str) -> float:
    def linear(channel):
        channel /= 255
        return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
    return sum(weight * linear(channel)
               for weight, channel in zip((0.2126, 0.7152, 0.0722), _rgb(value)))


def contrast(first: str, second: str) -> float:
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _readable(color: str, backgrounds: tuple[str, ...], target: str) -> str:
    """Keep the original hue where possible while meeting 4.5:1."""
    for step in range(101):
        candidate = mix(color, target, step / 100)
        if all(contrast(candidate, background) >= 4.5 for background in backgrounds):
            return candidate
    return target


def palette(seed: str = DEFAULT_COLOR, *, dark: bool = True) -> dict[str, str]:
    """Build semantic colors from the brand seed, without dependencies."""
    seed = normalize_hex(seed)
    neutral = "#FFFFFF" if dark else "#000000"
    if dark:
        background = mix("#101217", seed, .07)
        surface = mix("#191C24", seed, .10)
        hero = mix("#20232C", seed, .18)
        code = mix("#22252D", seed, .10)
        ink = mix("#F5F7FA", seed, .06)
        muted = mix("#ADB8C6", seed, .10)
    else:
        background = mix("#FFFFFF", seed, .024)
        surface = mix("#FFFFFF", seed, .012)
        hero = mix("#F4F6F9", seed, .105)
        code = mix("#EDF1F5", seed, .07)
        ink = mix("#181B22", seed, .06)
        muted = mix("#515965", seed, .12)
    backgrounds = (background, surface, hero, code)
    ink = _readable(ink, backgrounds, neutral)
    muted = _readable(muted, backgrounds, neutral)
    accent = _readable(seed, backgrounds, neutral)
    on_accent = max(("#FFFFFF", "#000000"), key=lambda color: contrast(accent, color))
    hue, _, saturation = colorsys.rgb_to_hls(*(channel / 255 for channel in _rgb(seed)))

    def syntax_color(rotation):
        channels = colorsys.hls_to_rgb((hue + rotation) % 1, .72 if dark else .32,
                                        max(.48, min(.82, saturation)))
        color = "#" + "".join(f"{round(channel * 255):02X}" for channel in channels)
        return _readable(color, (code,), neutral)

    return {
        "syntax-string": syntax_color(-.24),
        "syntax-number": syntax_color(-.43),
        "syntax-property": syntax_color(.21),
        "syntax-variable": syntax_color(.39),
        "seed": seed, "bg": background, "surface": surface,
        "hero": hero, "code": code, "ink": ink, "muted": muted,
        "accent": accent, "on-accent": on_accent,
        "line": mix(surface, ink, .18),
    }


def theme_css(seed: str) -> str:
    def variables(dark):
        return "".join(f"--{name}:{color};" for name, color in palette(seed, dark=dark).items())
    return (":root{color-scheme:dark;" + variables(True) + "}"
            ":root[data-theme=light]{color-scheme:light;" + variables(False) + "}"
            "@media print{:root,:root[data-theme=dark],:root[data-theme=light]{color-scheme:light;"
            + variables(False) + "}}")
