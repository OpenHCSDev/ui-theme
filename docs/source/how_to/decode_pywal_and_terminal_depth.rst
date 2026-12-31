Decode pywal Files and Detect Terminal Colour Depth
===================================================

Use ``ui_theme.wal`` and ``ui_theme.depth`` to follow live terminal wallpaper palettes and determine a terminal's advertised colour capability at startup.

Decode a pywal ``colors.json`` File
-----------------------------------

``WalFile.decode`` validates pywal and pywal16 JSON payloads into a 16-slot ``TerminalPalette`` and constructs a ``wal`` ``ColourScheme`` that preserves the failure-red ``ErrorColour``:

.. code-block:: python

   from ui_theme.scheme import ErrorColour, PrimaryColour
   from ui_theme.wal import WalFile

   payload = {
       "wallpaper": "/wallpapers/forest.png",
       "alpha": "100",
       "special": {
           "background": "#101216",
           "foreground": "#e6e8ee",
           "cursor": "#e6e8ee",
       },
       "colors": {f"color{i}": f"#{i * 10:02x}{i * 12:02x}{i * 14:02x}" for i in range(16)},
   }
   wal_scheme = WalFile.decode(payload).scheme
   assert wal_scheme.name == "wal"
   assert wal_scheme.rgb(PrimaryColour) == wal_scheme.terminal.resolve(lambda: wal_scheme.terminal).ansi[4]
   assert wal_scheme.rgb(ErrorColour) == ErrorColour.palette_colour

Detect Terminal Colour Depth from Environment Variables
-------------------------------------------------------

``ColourDepth.of_terminal`` checks ``COLORTERM``, terminfo (when ``curses`` is present), and ``TERM`` suffixes once at launch:

.. code-block:: python

   from ui_theme.depth import Ansi16Depth, ColourDepth, TrueColourDepth

   assert ColourDepth.of_terminal({"COLORTERM": "truecolor", "TERM": "xterm-256color"}) is TrueColourDepth
   assert ColourDepth.of_terminal({"TERM": "dumb"}) is Ansi16Depth
