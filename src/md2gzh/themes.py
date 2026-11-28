"""Built-in inline CSS themes and validation for user theme overrides.

Keys are HTML tag names, plus ``body`` (the fragment's outer section),
``caption`` (generated image captions), and ``pre code`` (block code).
"""

from typing import Dict, Mapping


CLASSIC: Dict[str, str] = {
    "body": "font-family: Georgia, 'Noto Serif SC', 'Songti SC', serif; font-size: 15px; line-height: 1.8; color: #333333; overflow-wrap: break-word;",
    "h1": "font-size: 26px; font-weight: bold; color: #1a7f37; margin: 1.2em 0 0.6em; line-height: 1.4;",
    "h2": "font-size: 22px; font-weight: bold; color: #1a7f37; margin: 1.2em 0 0.6em; line-height: 1.4;",
    "h3": "font-size: 19px; font-weight: bold; color: #1a7f37; margin: 1em 0 0.5em; line-height: 1.5;",
    "h4": "font-size: 17px; font-weight: bold; color: #1a7f37; margin: 1em 0 0.5em; line-height: 1.5;",
    "h5": "font-size: 16px; font-weight: bold; color: #1a7f37; margin: 1em 0 0.5em;",
    "h6": "font-size: 15px; font-weight: bold; color: #666666; margin: 1em 0 0.5em;",
    "p": "margin: 0 0 1em; line-height: 1.8;",
    "a": "color: #1a7f37; text-decoration: underline; overflow-wrap: anywhere;",
    "strong": "font-weight: bold; color: #1a7f37;",
    "em": "font-style: italic;",
    "blockquote": "border-left: 3px solid #1a7f37; margin: 1em 0; padding: 0.6em 1em; color: #666666; background-color: #f6f8fa;",
    "ul": "list-style-type: disc; padding-left: 1.6em; margin: 0 0 1em;",
    "ol": "list-style-type: decimal; padding-left: 1.6em; margin: 0 0 1em;",
    "li": "margin: 0.3em 0; line-height: 1.8;",
    "hr": "border: 0; border-top: 1px solid #dddddd; margin: 2em 0;",
    "img": "max-width: 100%; height: auto; display: block; margin: 1em auto 0.4em;",
    "caption": "display: block; text-align: center; font-size: 12px; line-height: 1.5; color: #888888; margin: 0.4em 0 1em;",
    "table": "border-collapse: collapse; width: 100%; margin: 1em 0; font-size: 14px;",
    "th": "border: 1px solid #dddddd; padding: 8px 12px; text-align: left; font-weight: bold; background-color: #f0f5f1;",
    "td": "border: 1px solid #dddddd; padding: 8px 12px; text-align: left;",
    "code": "font-family: Consolas, Menlo, monospace; font-size: 0.9em; color: #ad3156; background-color: #f6f8fa; padding: 0.15em 0.35em; border-radius: 3px;",
    "pre": "font-family: Consolas, Menlo, monospace; font-size: 13px; line-height: 1.6; white-space: pre; overflow-x: auto; padding: 16px; margin: 1em 0; background-color: #f6f8fa; color: #333333; border-radius: 4px;",
    "pre code": "font-family: inherit; font-size: inherit; color: inherit; background-color: transparent; padding: 0; white-space: pre;",
    "sup": "font-size: 0.75em; line-height: 0; vertical-align: super; color: #1a7f37;",
    "section": "margin: 1em 0;",
}

MINIMAL: Dict[str, str] = {
    **CLASSIC,
    "body": "font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', sans-serif; font-size: 14px; line-height: 1.65; color: #444444; overflow-wrap: break-word;",
    "p": "margin: 0 0 0.8em; line-height: 1.65;",
    "a": "color: #555555; text-decoration: underline; overflow-wrap: anywhere;",
    "strong": "font-weight: bold; color: #222222;",
    "blockquote": "border-left: 2px solid #aaaaaa; margin: 0.8em 0; padding: 0.4em 1em; color: #777777; background-color: #fafafa;",
    "li": "margin: 0.2em 0; line-height: 1.65;",
    "th": "border: 1px solid #dddddd; padding: 8px 12px; text-align: left; font-weight: bold; background-color: #f5f5f5;",
    "code": "font-family: Consolas, Menlo, monospace; font-size: 0.9em; color: #444444; background-color: #f3f3f3; padding: 0.15em 0.35em; border-radius: 3px;",
    "sup": "font-size: 0.75em; line-height: 0; vertical-align: super; color: #555555;",
}

INK: Dict[str, str] = {
    **CLASSIC,
    "body": "font-family: Georgia, 'Noto Serif SC', 'Songti SC', serif; font-size: 16px; line-height: 2; color: #3e352e; background-color: #faf7ef; overflow-wrap: break-word;",
    "p": "margin: 0 0 1.2em; line-height: 2;",
    "a": "color: #b03a2e; text-decoration: underline; overflow-wrap: anywhere;",
    "strong": "font-weight: bold; color: #b03a2e;",
    "em": "font-style: italic; color: #b03a2e;",
    "blockquote": "border-left: 3px solid #b03a2e; margin: 1.2em 0; padding: 0.8em 1.2em; color: #756758; background-color: #f2ecdf;",
    "li": "margin: 0.4em 0; line-height: 2;",
    "hr": "border: 0; border-top: 1px solid #d8cebd; margin: 2em 0;",
    "caption": "display: block; text-align: center; font-size: 12px; line-height: 1.6; color: #887b6a; margin: 0.4em 0 1.2em;",
    "th": "border: 1px solid #d8cebd; padding: 8px 12px; text-align: left; font-weight: bold; background-color: #f2ecdf;",
    "td": "border: 1px solid #d8cebd; padding: 8px 12px; text-align: left;",
    "code": "font-family: Consolas, Menlo, monospace; font-size: 0.9em; color: #b03a2e; background-color: #f2ecdf; padding: 0.15em 0.35em; border-radius: 3px;",
    "pre": "font-family: Consolas, Menlo, monospace; font-size: 13px; line-height: 1.7; white-space: pre; overflow-x: auto; padding: 16px; margin: 1.2em 0; background-color: #f2ecdf; color: #3e352e; border-radius: 4px;",
    "sup": "font-size: 0.75em; line-height: 0; vertical-align: super; color: #b03a2e;",
}

for _level in range(1, 7):
    _key = "h" + str(_level)
    MINIMAL[_key] = CLASSIC[_key].replace("#1a7f37", "#222222")
    INK[_key] = CLASSIC[_key].replace("#1a7f37", "#b03a2e")

THEMES: Dict[str, Dict[str, str]] = {
    "classic": CLASSIC,
    "minimal": MINIMAL,
    "ink": INK,
}


def validate_theme(theme: object) -> Dict[str, str]:
    """Return a copy of a theme mapping, rejecting non-string CSS values."""
    if not isinstance(theme, Mapping) or not all(
        isinstance(key, str) and isinstance(value, str)
        for key, value in theme.items()
    ):
        raise ValueError("theme must be a JSON object mapping element names to CSS strings")
    size = 0
    try:
        for key, value in theme.items():
            # UTF-8 needs at least one byte per character. Reject oversized
            # entries before allocating encoded copies, and stop at the budget.
            if len(key) + len(value) > 256 * 1024 - size:
                raise ValueError("theme exceeds size limit")
            size += len(key.encode("utf-8")) + len(value.encode("utf-8"))
            if size > 256 * 1024:
                raise ValueError("theme exceeds size limit")
    except UnicodeEncodeError as exc:
        raise ValueError("theme must contain valid UTF-8 text") from exc
    return dict(theme)


def get_theme(name: str = "classic", overrides: object = None) -> Dict[str, str]:
    """Get an independent theme dictionary with optional per-key overrides."""
    if name not in THEMES:
        available = ", ".join(THEMES)
        raise ValueError(f"unknown theme {name!r}; available themes: {available}")
    result = THEMES[name].copy()
    if overrides is not None:
        result.update(validate_theme(overrides))
    return result
