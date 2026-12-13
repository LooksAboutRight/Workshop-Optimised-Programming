# Changelog

All notable changes to WOP are listed here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/).

Work happens on the branch `dev`; `main` holds released versions only.
Every user-visible change gets a line under `Unreleased` in the same commit.
At a release, `Unreleased` becomes the new version heading with its date.

## [Unreleased]

## [0.2.0] - 2026-12-13

Entries marked (Becksvill) are based on work contributed by Becksvill.

### Added
- Turning along a contour: toolpath limits Z+, Z- and X. The block cuts only inside them; the contour stays as drawn. (Becksvill)
- Finishing allowance in X and in Z (turning, contour turning, grooving); an empty Z is the same as X. (Becksvill)
- Sketch editor: Import also reads a 3D part saved as a STEP file: in a turning contour the outside or a bore, in a drawn raw part the whole half section. (Becksvill)
- Sketch editor: an imported STEP part or DXF drawing gets its relations by itself (horizontal, vertical, tangent, on the axis, origin). (Becksvill)
- Threading: tapered threads, and the pipe threads BSPT (R, Rc) and NPT. The LinuxCNC post still writes G76 for a straight thread and writes a tapered one as G33 passes by itself. A LinuxCNC post you copied earlier needs `[thread_move]` for this (see the shipped post). (Becksvill)
- Threading: a menu of standard threads beside the thread field (metric coarse and fine, trapezoidal, UNC, UNF, BSPT, NPT). (Becksvill)
- Threading: the crest diameter at the end Z (X2) of a tapered thread is shown and can be typed instead of the taper. (Becksvill)
- Threading: an empty thread depth is worked out from the thread form, with a correction for a partial-profile insert (new setting Insert profile of a threading tool). (Becksvill)
- Postprocessors: moves synchronised with the spindle for threads (new concept `[thread_move]`, token `<lead>`, G33 in LinuxCNC; `threading_style = synced_passes` writes every thread that way). The picture and the checks now follow the passes of G76. (Becksvill)
- The target Z of a new facing block is a preference (FACING_TARGET_Z_MM).
- Contour from points: Add block > Contour from points... types a turning contour as a table of corners (X, Z, a radius or chamfer), or pastes them as text; the sketch it makes is fully dimensioned (X as diameters, Z from Z0); Edit as points... on a contour changes it the same way (this replaces relations and dimensions added in the sketch editor). (Becksvill)
- Zoom without a mouse wheel: Ctrl+Up zooms in and Ctrl+Down zooms out in the sketch editor, the 2D picture and the 3D view.
- Sketch editor: Ctrl + drag with the left button moves the picture, for a mouse without a middle button.
- Postprocessors: the new concept `[change_position]` writes the move to the tool change position with the code of the controller for it (for example G28 U0 W0). Without it nothing changes.
- Postprocessors: a speed ramp before every spindle stop for a drive that trips when it is stopped from speed: the settings `spindle_ramp_step`, `spindle_ramp_dwell` and `spindle_ramp_min`, the template `[spindle_ramp_step]` and the token `<spindle ramp>` in front of the stop code. Off in the shipped posts; new example post `linuxcnc_spindle_ramp.post.ini`. A post you made earlier keeps working unchanged.
- Grooving: a chamfer or a fillet on the edge of each groove wall (left: chuck side, right: face side), with the new style "Edges before full depth" for a cut-off with a chamfer or fillet on the part. The edge and the wall are cut in one move (pecked as the form says), a large edge in several passes (at most the one-sided cut). New preferences GROOVE_EDGE_SIZE_MM, GROOVE_EDGE_SKIN_MM and GROOVE_EDGE_RELIEF_MM.
- Window unit: File > Preferences > Program > DISPLAY_UNITS shows lengths, feeds and sketch dimensions in inches or millimetres (after a restart), whatever the unit of the machine. Messages and summaries follow it. A spindle speed field names its unit (RPM, m/min, or ft/min in inch). ISO tool sizes, the values in Preferences and the taper rise per 100 mm stay metric.
- G-code in inches: an imperial machine writes `G20`, lengths and feeds in inches and constant surface speed in feet per minute (new post token `<units code>`, post settings `decimals_inch` and `feed_decimals_inch`).
### Changed
- A thread block for a machine without spindle-synchronised moves is left out of the G-code, with the reason (before: only a message).
- Threading: material beyond the crest is now a warning and the thread is written (before: the block was left out). (Becksvill)
- Threading: the metric thread depth uses the exact ISO fractions (a change below 0.0001 mm). (Becksvill)
- The collision check is much faster on long arcs of large radius (a slightly crowned part: from about 100 s to under 1 s). (Becksvill)
- A new project now has the front of the raw part at Z2 (before: 0) and a new facing block faces to Z0 (before: -1): 2 mm of stock in front of the finished face. The safe Z and tool change Z of a new project move to Z12 with it. Both are in File > Preferences; saved projects do not change.
- Sketch editor: the selection box that adds to the selection is now Ctrl + drag with the right button (before: Ctrl + drag with the left button, which now moves the picture). Ctrl + click still adds or removes one thing, now when the button is released.
- Turning: the material that the rounded nose of the tool cannot reach (the corner of a sharp inner corner) now stays standing after the block, in the picture and for the next block; before, the block took the finished shape as cut. A note names it when it is more than 0.25 mm2.
- Grooving: a cut-off (a groove to the axis) now starts its full-depth cutting at the wall of the part, so the part comes off at its length; before, the first plunge could be one one-sided cut away from it.
- Grooving: the value of the one-sided cut and its mode entry "mm" follow the unit of the window.
- The 2D picture again holds all tool paths, also the moves to the tool change position, but still opens zoomed to the part: zoom out (mouse wheel) to see everything, double click to come back.
- Posts you made or copied before this change do not follow the new inch output. On an imperial machine they still write `G21` in the header (their setup uses `<code units_mm>`) while the numbers are in inches, so they must be updated: add `units_inch = G20` to `[codes]`, `G20` to the `units` group of `[modal_groups]`, and replace `<code units_mm>` with `<units code>` in the setup. Metric machines are not affected.
### Fixed
- Turning along a contour: a shallow plunged pass is left out where a pass coming over a bump takes the same material in one cut. (Becksvill)
- Turning along a contour: the roughing no longer feeds back up a slope towards the front (cutting with the back of the tool), seen on long, slightly crowned parts. A pass over a bump also takes the line behind it, and a dip with no wall behind it is left by rising straight up. (Becksvill)
- Planning no longer hangs for minutes (with gigabytes of memory) on some projects, found with a left-hand turning tool: loops of material with no area are dropped as they arise. The 2D picture no longer fails when the tool of a block was just removed. (Becksvill)
- File > New, Open and Undo no longer crash with "tool T1 is not defined" when a tool was chosen in the Tools view. (Becksvill)
- LinuxCNC post: after a G76 thread the tool now goes back to the start Z before the next move. LinuxCNC's G76 ends at the end Z, so the next rapid started from another place than WOP had planned (with an inside thread it could go through the bore wall). A LinuxCNC post you made or copied earlier needs the line `<code rapid> Z<thread start Z>` after the G76 line in `[thread_cycle]`. (Becksvill)
- Grooving, style "Edges before full depth" in a groove as wide as the blade: the tool now plunges at the groove, cuts the edge and goes straight on to the bottom. Before, it first plunged 0.2 mm past the wall into the part, cut to full depth before the edge and then ran down the wall a second time.
- Grooving: a part-off on a bored part (the groove breaks into the bore and the part comes off) is now treated like a part-off to the axis: the wall of the part is cut first, with its edge in the style "Edges before full depth", and the other styles say that the edge comes too late.
- Grooving: a chamfer or fillet is placed on the diameter at its own wall. Before, it was placed on the largest diameter within reach of the tool, so it could be cut in the air.
- Tools: the picture of the Tools view and the sketch editor now show the touch-off point at the origin, where the G-code takes the tool to be. Before, a tool from a holder code showed the sharp corner of the insert there (up to about 2 mm away). The G-code did not use that point and does not change. The sketch editor moves the drawing there when it opens: a dimension from the origin or the axis takes the new value, another relation to them that no longer fits is removed, and the editor says so.
- Grooving: the pecks of the move down a wall with an edge are counted from where an earlier plunge ended.
- Turning: a start chamfer or fillet now works on the edge of the part also when the target X is the diameter of the bar or more; before, the block refused with "the material is already at or beyond the target radius".
- Turning (simple and along a contour): when the contour ends just inside the material (a shoulder lower than the nose radius of the tool), the finishing pass no longer ends with a move back into the material.
- A machine with a tool change position in machine coordinates (G53) now gets the move before every tool change, also when the previous block ended at that position.
## [0.1.0]

First release.
