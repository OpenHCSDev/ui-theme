import os
"""Colour values, schemes, the catalog, pywal's file and colour depth."""

import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from ui_theme.catalog import DARK_PALETTE, LIGHT_PALETTE, SCHEMES
from ui_theme.colour import BLUE, TERMINAL_DEFAULT, Rgb, TerminalPaletteRequired
from ui_theme.scheme import (
    BackgroundColour, BlendColour, ColourScheme, CoreColour, ErrorColour, ForegroundColour, MutedColour,
    PrimaryColour, SecondaryColour, BlockCursorBackgroundColour, BlockCursorForegroundColour,
    ElementColour, InputSelectionBackgroundColour, RuleColour, ThemeTextStyle, TIER_GAP, ToneColour,
)
from ui_theme.wal import WalFile

SRC = Path(__file__).parents[1] / "src"

WAL = {
    "wallpaper": "/wallpapers/moss.jpg",
    "alpha": "100",
    "special": {"background": "#0b0b0d", "foreground": "#c3c3c3", "cursor": "#c3c3c3"},
    "colors": {f"color{index}": f"#{index:02x}{index:02x}{index:02x}" for index in range(16)},
}


def test_the_package_imports_no_ui_toolkit_and_nothing_of_comms():
    code = (
        "import sys, pkgutil, importlib, ui_theme\n"
        "for module in pkgutil.walk_packages(ui_theme.__path__, 'ui_theme.'):\n"
        "    importlib.import_module(module.name)\n"
        "from ui_theme.catalog import SCHEMES\n"
        "from ui_theme.splash import loading_splash\n"
        "loading_splash('toad').build(SCHEMES[0])\n"
        "bad = sorted(name for name in sys.modules if name.split('.')[0] in "
        "('toad', 'textual', 'rich', 'agent_comms', 'PyQt6', 'PySide6'))\n"
        "print(','.join(bad))\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            check=True, env={**{k: os.environ[k] for k in ("SYSTEMROOT", "PATH") if k in os.environ}, "PYTHONPATH": os.pathsep.join([str(SRC), *sys.path])})
    assert result.stdout.strip() == ""


def test_wal_file_preserves_accents_and_uses_the_error_role_red(tmp_path):
    path = tmp_path / WalFile.NAME
    path.write_text(json.dumps(WAL))
    scheme = WalFile.read(path).scheme
    assert scheme.name == "wal" and scheme.dark and not scheme.from_terminal
    assert scheme.rgb(BackgroundColour) == Rgb(0x0b, 0x0b, 0x0d)
    assert (scheme.rgb(PrimaryColour), scheme.rgb(SecondaryColour), scheme.rgb(ErrorColour)) == (
        Rgb(4, 4, 4), Rgb(6, 6, 6), Rgb(0xe0, 0x6c, 0x75))
    assert scheme.terminal.ansi[1] == Rgb(1, 1, 1)
    assert scheme.terminal.ansi[15] == Rgb(15, 15, 15)


def test_wal_file_reads_pywal16_checksum_metadata_without_changing_the_palette(tmp_path):
    path = tmp_path / WalFile.NAME
    path.write_text(json.dumps({**WAL, "checksum": "0123456789abcdef0123456789abcdef"}))
    assert WalFile.read(path) == WalFile.decode(WAL)


@pytest.mark.parametrize("missing", WAL)
def test_wal_file_still_requires_palette_fields_with_checksum_metadata(missing):
    data = {**WAL, "checksum": "0123456789abcdef0123456789abcdef"}
    del data[missing]
    with pytest.raises(ValueError):
        WalFile.decode(data)


@pytest.mark.parametrize("change", [
    {"unknown": "x"},
    {"special": {**WAL["special"], "cursor": "red"}},
    {"special": {**WAL["special"], "extra": "#000000"}},
    {"colors": {**WAL["colors"], "color0": "#00000"}},
    {"alpha": 100},
])
@pytest.mark.parametrize("metadata", [{}, {"checksum": "0123456789abcdef0123456789abcdef"}])
def test_wal_file_rejects_what_pywal_does_not_write(change, metadata):
    with pytest.raises(ValueError):
        WalFile.decode({**WAL, **metadata, **change})


def test_wal_directory_honours_pywal_cache_dir():
    assert WalFile.directory({"HOME": "/h"}).as_posix() == "/h/.cache/wal"
    assert WalFile.directory({"HOME": "/h", "PYWAL_CACHE_DIR": "/w"}).as_posix() == "/w"


@pytest.mark.parametrize("environment, depth", [
    ({"TERM": "st-256color", "COLORTERM": "truecolor"}, "truecolor"),
    ({"TERM": "xterm-256color"}, "256"),
    ({"TERM": "xterm-direct"}, "truecolor"),
    ({"TERM": "linux"}, "standard"),
    ({"TERM": "dumb"}, "standard"),
])
def test_colour_depth_of_terminal(environment, depth):
    # terminfo is set up once per process, so each terminal is asked in its own.
    code = ("import json, sys; from ui_theme.depth import ColourDepth; "
            "print(ColourDepth.of_terminal(json.loads(sys.argv[1])).name)")
    result = subprocess.run([sys.executable, "-c", code, json.dumps(environment)],
                            capture_output=True, text=True, check=True,
                            env={**{k: os.environ[k] for k in ("SYSTEMROOT", "PATH") if k in os.environ}, "PYTHONPATH": os.pathsep.join([str(SRC), *sys.path])})
    assert result.stdout.strip() == depth


def test_every_scheme_answers_every_core_and_derived_colour_in_24_bits():
    names = [scheme.name for scheme in SCHEMES]
    assert len(names) == len(set(names)) == 21
    for scheme in SCHEMES:
        if scheme.from_terminal:
            with pytest.raises(TerminalPaletteRequired):
                scheme.rgb(ForegroundColour)
            scheme = replace(scheme, terminal=scheme.terminal.resolve(lambda: LIGHT_PALETTE))
        for colour in CoreColour.members():
            assert isinstance(scheme.rgb(colour), Rgb)
        background, foreground = scheme.rgb(BackgroundColour), scheme.rgb(ForegroundColour)
        for colour in BlendColour.members():
            assert scheme.rgb(colour) == background.blend(
                foreground, colour.blend_amount(background, foreground, scheme.rgb))


def test_terminal_colours_are_read_from_the_palette_for_backends_that_are_not_terminals():
    ansi_dark = next(scheme for scheme in SCHEMES if scheme.name == "ansi-dark")
    assert ansi_dark.from_terminal
    ansi_dark = replace(ansi_dark, terminal=ansi_dark.terminal.resolve(lambda: DARK_PALETTE))
    assert ansi_dark.colours[PrimaryColour] is BLUE
    assert ansi_dark.rgb(PrimaryColour) == DARK_PALETTE.ansi[4]
    assert ansi_dark.colours[ForegroundColour] is TERMINAL_DEFAULT
    assert ansi_dark.rgb(ForegroundColour) == DARK_PALETTE.foreground
    assert ansi_dark.rgb(BackgroundColour) == DARK_PALETTE.background
    muted = ansi_dark.rgb(MutedColour)
    assert muted == DARK_PALETTE.background.blend(DARK_PALETTE.foreground, MutedColour.blend_amount(
        DARK_PALETTE.background, DARK_PALETTE.foreground, ansi_dark.rgb))


def test_element_declarations_preserve_stated_values_and_own_cursor_derivation():
    for scheme in SCHEMES:
        assert all(issubclass(member, (ElementColour, ThemeTextStyle)) for member in scheme.elements)
        assert all(scheme.resolved_elements[member] is value for member, value in scheme.elements.items())
        if BlockCursorForegroundColour not in scheme.elements:
            assert scheme.resolved_elements[BlockCursorForegroundColour] == (
                BlockCursorBackgroundColour.rgb(scheme).contrast_text(0xDD / 255))
    scheme = next(scheme for scheme in SCHEMES if scheme.name == "textual-dark")
    assert scheme.resolved_elements[BlockCursorBackgroundColour] is scheme.colours[PrimaryColour]
    with pytest.raises(KeyError):
        InputSelectionBackgroundColour.value(scheme)


def every_scheme_in_24_bits():
    for scheme in SCHEMES:
        if scheme.from_terminal:
            palette = DARK_PALETTE if scheme.dark else LIGHT_PALETTE
            scheme = replace(scheme, terminal=scheme.terminal.resolve(lambda: palette))
        yield scheme


@pytest.mark.parametrize("scheme", list(every_scheme_in_24_bits()), ids=lambda scheme: scheme.name)
def test_every_area_tone_reads_as_its_own_surface(scheme):
    """Areas that touch differ by a tier of lightness in every scheme, however close its
    foreground is to its background; a fixed share of the way would shrink to nothing."""
    background = scheme.rgb(BackgroundColour)
    for tone in ToneColour.members():
        colour = scheme.rgb(tone)
        assert abs(colour.lightness - background.lightness) >= TIER_GAP, tone.name
        for surface in tone.over:
            assert abs(colour.lightness - scheme.rgb(surface).lightness) >= TIER_GAP, (tone.name, surface.name)


@pytest.mark.parametrize("scheme", list(every_scheme_in_24_bits()), ids=lambda scheme: scheme.name)
def test_muted_text_and_rules_read_on_every_resting_surface_as_far_as_the_foreground_does(scheme):
    foreground = scheme.rgb(ForegroundColour)
    for text in (MutedColour, RuleColour):
        colour = scheme.rgb(text)
        for surface in text.resting_surfaces():
            under = scheme.rgb(surface)
            assert colour.contrast(under) >= min(text.minimum_contrast, foreground.contrast(under)), (
                text.name, surface.name)


def test_lightness_and_contrast_follow_cielab_and_wcag():
    black, white = Rgb.parse("#000000"), Rgb.parse("#ffffff")
    assert black.lightness == 0 and round(white.lightness, 6) == 100
    assert round(black.contrast(white), 6) == 21 and white.contrast(white) == 1
    assert round(Rgb.parse("#777777").lightness, 1) == 50.0


def test_a_scheme_must_state_every_core_colour_and_no_derived_one():
    colours = dict(next(iter(SCHEMES)).colours)
    del colours[ErrorColour]
    with pytest.raises(ValueError, match="error"):
        ColourScheme("x", True, colours, DARK_PALETTE)
    with pytest.raises(ValueError, match="muted"):
        ColourScheme("x", True, {**SCHEMES[0].colours, MutedColour: Rgb(1, 1, 1)}, DARK_PALETTE)



def test_an_effect_shows_every_row_one_frame_unless_it_says_otherwise():
    """A painter passes the row it is drawing and never asks which kind of effect it holds."""
    from ui_theme.effects import NEW_TEXT

    early = NEW_TEXT.duration / 2
    assert NEW_TEXT.at(early, 0.0) == NEW_TEXT.frame(early)
    assert NEW_TEXT.at(early, 1.0) == NEW_TEXT.frame(early)
    assert NEW_TEXT.at(NEW_TEXT.duration, 1.0) == NEW_TEXT.final


def test_a_rows_frame_keeps_the_phase_time_and_the_finished_answer():
    """One body for both, so a row cannot lose what a continuous effect reads from the clock."""
    from ui_theme.clock import AnimationClock
    from ui_theme.effects import CURSOR_BLINK, NEW_TEXT

    class Target:
        animation_visible = True

    clock = AnimationClock(lambda _when: None)
    target = Target()
    blink = clock.start(CURSOR_BLINK, target)
    assert blink.at(0.0) == blink.frame(), "a continuous effect reads the same phase for any row"
    assert blink.at(1.0) == blink.frame()
    text = clock.start(NEW_TEXT, target)
    assert text.at(0.37) == text.frame(), "a plain fade ignores the row"
