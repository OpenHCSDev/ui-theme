Semantic Colour Tiers and Display-Rate Cadence
==============================================

``ui-theme`` separates semantic visual intent from rendering toolkits so terminal, desktop Qt, and browser frontends render identical schemes and motion curves.

CIELAB Lightness Tiers and WCAG Contrast Floors
-----------------------------------------------

Fixed percentage blends collapse into unreadable surfaces when a scheme's foreground sits close to its background. ``BlendColour`` solves this through binary search over CIELAB lightness ``L*`` and WCAG luminance contrast:

1. **Area surfaces (`ToneColour`)**: Each resting area steps at least ``TIER_GAP`` (``6.0`` ``L*`` units) away from the background and any adjacent surface listed in ``over``.
2. **Raised states (`SurfaceHoverColour`, `SelectedTabToneColour`, `FloatHoverToneColour`)**: Hover and active-tab states step above their host surface without pushing secondary text contrast higher than the resting areas require.
3. **Readable secondary ink (`TextBlendColour`)**: ``MutedColour`` (4.5:1 floor) and ``RuleColour`` (3.0:1 floor) advance toward the foreground until they satisfy their WCAG contrast target across every resting surface.

Fixed-Rate Colour Steps vs. Display-Rate Motion
-----------------------------------------------

``Cadence`` distinguishes colour fades from spatial motion:

- ``FixedRate`` steps colour mixes at a declared ``frames_per_second`` boundary so whole-cell terminal repaints coalesce cleanly.
- ``DisplayRate`` ticks spatial motion (``CrossingBand``, ``BreathingSweep``, ``Glide``) on every medium refresh interval (such as 60 Hz or 120 Hz) so moving bands never pause on alternating display frames.
