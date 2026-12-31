"""Nominal declaration invariants across all built-in ColourScheme entries."""

from __future__ import annotations

from ui_theme.catalog import SCHEMES
from ui_theme.scheme import ElementColour, ThemeTextStyle


def test_every_stated_scheme_element_belongs_to_element_colour_or_text_style() -> None:
    for scheme in SCHEMES:
        assert all(
            issubclass(member, (ElementColour, ThemeTextStyle))
            for member in scheme.elements
        )
