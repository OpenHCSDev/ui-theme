Render a Colour Scheme and Animated Effect
==========================================

This tutorial walks through resolving semantic theme colours from the built-in catalog and driving a time-based effect through ``AnimationClock`` without importing any UI toolkit.

Step 1: Resolve Core and Surface Tones
--------------------------------------

Every ``ColourScheme`` in ``ui_theme.catalog.SCHEMES`` states the eight ``CoreColour`` roles and derives contrast-checked ``BlendColour`` tiers automatically:

.. code-block:: python

   from ui_theme.catalog import SCHEMES
   from ui_theme.scheme import BackgroundColour, ForegroundColour, PrimaryColour, SidebarToneColour

   nord = next(scheme for scheme in SCHEMES if scheme.name == "nord")
   bg = nord.rgb(BackgroundColour)
   fg = nord.rgb(ForegroundColour)
   sidebar = nord.rgb(SidebarToneColour)
   assert sidebar.lightness != bg.lightness
   assert nord.rgb(PrimaryColour).hex.startswith("#")

Step 2: Drive an Effect Frame with AnimationClock
-------------------------------------------------

Frontends implement ``Backend`` to convert semantic frames (``Mix``, ``Band``, ``Gradient``, ``TextFrame``) into toolkit-specific paint values while ``AnimationClock`` coordinates tick intervals:

.. code-block:: python

   from ui_theme.clock import AnimationClock
   from ui_theme.effects import NEW_MESSAGE

   scheduled: list[float | None] = []
   clock = AnimationClock(scheduled.append, now=lambda: 10.0)

   class VisibleRow:
       animation_visible = True

       def repaint(self) -> None:
           pass

   anim = clock.start(NEW_MESSAGE, VisibleRow())
   frame = anim.frame()
   assert frame.rgb(nord).hex.startswith("#")
