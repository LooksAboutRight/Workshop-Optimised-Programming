# WOP (Workshop Optimised Programming) for LinuxCNC Lathe – Design Notes

Decisions, limits and guesses: the current state only. What calls what: `wop_04_code_tour.md`. Requirements: `wop_02_requirements.md`. Conventions: `wop_03_conventions.md`. A value marked GUESS is not from a standard or a measurement; the user corrects it.

## 1. Goal
- Workshop-style programming for LinuxCNC XZ lathes: blocks on a raw part, contours, tools, collision checks, 2D and 3D picture, posts.
- A standalone app; no LinuxCNC integration in the first release. Controller independent through posts, LinuxCNC first.
- A quick workshop tool, not a CAM package. Not wanted (the user's decisions): a hand-written G-code block, suggested cutting data, stick-out from step jaws, acceleration and rapid checks, accept / refuse buttons for findings, the spindle number of G76.
- Own code from scratch (Andy Pugh's Lathe Macros are only an inspiration); values of standards are typed in as numbers, no standard text copied. Licence MIT; `THIRD_PARTY_NOTICES.md`.
- Must not block later C axis, live tooling, milling.

## 2. Architecture
- Layers: core (pure Python) -> post -> adapters (files) -> ui (`AppModel`, forms, pictures, no toolkit) -> `ui/qt` (thin). Checked by `tools/check_conventions.py`.
- Blocks, tool types, workholding and block styles register themselves: a new file in the folder, no other change.
- Hot modules (`wop/core/compiled.py`) can be compiled with mypyc; without the build the same code runs.
- Python 3.11+, PySide6 6.6+ (Debian 12 and later); developed on Windows.

## 3. Conventions
- In `wop_03_conventions.md`.

## 4. Data model
- `Project`: settings (title, X mode, work offset), `Program`, a copy of the machine.
- `Program`: raw part, safe and tool change positions, ordered blocks, contours, its own tools and workholding.
- The program and the files are in mm; x is the radius, z axial.
- A new project has the raw front at `DEFAULT_FRONT_Z_MM` (2: stock in front of the face at Z0); the shipped examples keep the face at Z0.
- Every block works on the material left by the blocks before it.

## 5. Contours, sketch editor, import
- A turning contour is a chain of lines and arcs from highest to lowest Z.
- One sketch editor (own solver, `wop/core/sketch/`) for part contour, tool, workholding, raw part and custom path.
- Everything works without a wheel or middle button (Ctrl+Up / Down zoom, Ctrl + drag pan).
- Limits the user accepts: no offset or rotate of a whole outline, mirror or move of a whole shape only by hand, no step list.
- Points table: rows X, Z with R or C; makes a fully dimensioned sketch. OK replaces the sketch, so relations added in the editor are lost.
- An invalid or missing contour leaves its block out; the G-code says "INCOMPLETE - DO NOT RUN".
- DXF: lines, arcs, polylines, points and text; the rest is counted in a note. A part contour is turned and mirrored to fit; other shapes are taken as drawn.
- STEP (turning contour and raw part, no CAD library): the faces are read, the axis is the one most round faces share, the user picks the front end.
- STEP outline: non-round faces count only where they stick out (a hex gives its across-corners size; flats, keyways, cross holes drop out). Face grooves and bores are exact.
- STEP: a turning contour takes the outside or one bore, a raw part the whole section (clamping plane kept at the same stick-out). Of separate solids only the longest; a closed cavity is left out; splines come in as short lines.
- A STEP or DXF import gets relations (horizontal, vertical, tangent, axis, origin), no dimensions.

## 6. Areas and checks
- Areas are exact chains of lines and arcs (`wop/core/geometry/region.py`): booleans and offsets without chords or a library.
- Planning rule (written as drawn): the geometry comes from the form values only. Roughing keeps the tool body off the part (at most 30 % of the allowance into it); a line is cut as far as the tool reaches and a note names what stays. Finishing follows the contour whatever the tool can reach. A block stops only when there is nothing to make. The checker reports every collision; a failing block is left out with its reason. `tests/test_as_drawn.py` lists every block that asks the tool body.
- The checker (`wop/core/verify.py`) follows every move. Findings: GOUGE, HOLDER_IN_MATERIAL, JAWS, CLAMP_PLANE, SPINDLE_OFF, RAPID_IN_MATERIAL.
- Touching is not collision: only overlap deeper than 0.005 mm.
- An arc of radius 20 mm or more is checked as chords (within 0.001 mm) and counts as one move.
- A tool that reaches below x = 0 is also checked mirrored; the 2D picture shows that material faint.

## 7. Turning planner (`wop/core/analytic/`)
- Used by the contour block, the simple turning block and facing outside in.
- Roughing: lines at the depth of cut between material and contour plus allowance; pockets at the plunge depth. The planning tool is the real tool with the back edge turned by the free angle. At a wall the tool rides up along the contact curves; under the lowest lines a pass along the contour takes what is left. A holder stops a line.
- A style only orders the lines (Standard, Pockets last).
- Rapids keep one clearance from the material; closer moves are at feed. The block ends at the safe point.
- The finishing pass follows the whole contour, with lead-in and lead-out under cutter compensation.
- One case only inside the planner (outside, lines along Z, cutting towards the chuck); every other case (far side, inside, left hand, across X) is a reflection into it and back (`wop/core/analytic/frame.py`).
- Slivers thinner than the boolean retry shift (0.0053 mm) are no material.
- Not done: transverse passes only open to the outside, one depth grid per contour, plunging into pockets, undercut cutting.

## 8. Blocks
- Feeds per revolution; every block sets spindle and coolant; some values follow the tool until typed.
- Defaults (GUESS): finishing allowance 0.5 x nose radius; facing overtravel 2 nose radii; finishing speed follows the roughing speed.
- Facing: flat face at a target Z (preference), outside in or centre out. Stock in front is the raw part's Front z.
- Turning, simple: outside or inside (boring), start chamfer or fillet, taper, along Z or across X; planned as a contour. Start Z is worked out, not typed.
- Turning along a contour: plunge feed and depth, back clearance, style, toolpath limits.
- Toolpath limits (Z+, Z-, X): the contour and the material are clipped for that block only; the part as drawn stays protected. No allowance stands on a Z- limit; the finishing pass stops where the nose reaches a Z limit; the stock in front of Z+ is not cut. Facing and simple turning have none (the user's decision).
- Finishing allowance X and Z (empty Z = X, both per side): the contour is pushed along the axis of the larger one, the planner offsets by the smaller. Grooving: X on the bottom, Z on the walls. Facing: Z only.
- Grooving: plunges (Standard, Layers), finishing, pecking, parting off. Each wall edge: none, chamfer 45 degrees or fillet, cut in one move with the wall; a large edge in passes. A part-off cuts its first full depth at the wall of the part; Edges before full depth also cuts that edge first.
- Drilling: on the axis to an absolute depth; peck modes, dwell.
- Threading: straight or tapered, outside or inside; designations typed or picked (metric, Tr, UNC, UNF, BSPT, NPT); fixed RPM.
- Thread depth: typed = as typed; empty = the full profile of the form, plus a correction for a partial-profile insert.
- Thread passes follow LinuxCNC's G76. G-code: the post's cycle where it can cut the thread, else pass by pass (G33), else left out; no thread at all without spindle-synchronised moves.
- Material beyond a thread crest is a warning; the flat of a trapezoid tool is not compared with the root.
- Thread values (GUESS): compound angle = flank half angle - 0.5; trapezoidal flank height 0.5 x pitch plus a clearance table; plain `M8` = coarse, `1/4` = UNC; the metric and Tr lists, thread forms, root radii and pipe thread data are not checked against the standards; no tolerance classes, no UNJ.
- Machine function: a fixed function or a custom one of the post.
- Custom path: one drawn path from the safe point; feed unless marked rapid; the part before the block is there as locked lines.
- Not done: back boring for grooving and threading (turning blocks do it).
- A block that separates the material: the held piece stays, the other is dropped and drawn dashed.

## 9. Plan, step-through, export, power
- After every change the program is planned and checked in the background; only changed blocks and those after them again.
- Export lists findings and left-out blocks; Export selected counts unticked blocks as done.
- Power is always an estimate: one sum per block, P = kc x A x vc / 60000 / 0.8 at the largest radius; the chip area by kind of block (GUESS).
- Machine checks: RPM, feed speed on X and Z, travel.

## 10. Pictures
- 2D: material, moves, findings, workholding, finished shape; a block that cut into the part shows it missing (pictures only, never the plan or the files).
- 3D: part revolved 270 degrees, OpenGL 2.1 / ES 2.0; without OpenGL the button is greyed.

## 11. Tools
- Types: turning (plain and ISO), boring bar (plain and ISO), grooving, threading, drill. A shape edited in the sketch editor becomes a free shape.
- The touch-off point is the corner of the box round the cutting edges, unless a point is named `tip`; tools are shown with it at the origin.
- What the nose radius cannot reach stays in the material after the block (`tests/data/projects/nose_rest_cleanup.wop.json`).
- Finishing path: the contour offset by the nose radius; with G41 / G42 the nominal contour.
- Toolboxes: named lists in the tool library; a project keeps copies. Changing the toolbox leaves a block without a tool when its tool is not there.
- LinuxCNC `tool.tbl`: read and written with a backup, refused while a program runs.
- ISO inserts and holders (ISO 1832, 5608, 6261): GUESS, to check against the standards: offset and straight shank f, l1 letters, head and neck, shank sizes, boring bar styles, edge angles. Not modelled: tolerance letter, flats on bars, cartridges, insert hand, round and parallelogram inserts.
- Standard tool values (GUESS, the turning tool follows the user's drawing): turning 96 degrees, nose 0.3, edge 20, width 20, length 100; boring bar edges 96 / 100, diameter 16, front width 19.5, nose 0.3, length 100, edge 25; grooving blade 3, reach 10, corner 0.2, front angle 90, holder 12 x 100; threading 60 degrees, radius 0.1, height 5, tip distance 6, width 12, length 100.

## 12. Workholding
- A chuck body and jaws, an anchor point on the part, grip outside or inside; checked as a ring round the axis.
- For the first release only the clamping plane (stick-out) is recommended. Turret and holders are not modelled: draw them into the tool.
- Placeholder shapes (GUESS): jaws two steps (radius 25 / 15, shoulder 12), chuck radius 20 to 100 and depth 70, three jaws of 60 degrees.

## 13. Machine, materials, settings
- Machine: limits, axis speeds, extents, power, capabilities, post, tool change position; one file each; import from a LinuxCNC ini.
- The list entry of the same name wins over the copy in the project.
- Libraries (materials, workholding, tools) are files; the built-in "Example" is forked on the first change.
- Settings in `user_data` next to the program if it exists, else `%APPDATA%\WOP`. Preferences apply after a restart.
- Window unit mm or inch, independent of the G-code unit. Messages are converted by pattern, so they must not hold a range or an ISO size in mm.
- Stays metric (the user's decision): ISO tool sizes, Preferences, taper per 100 mm, the operations list, the post editor, DXF import units, pictures.

## 14. Window
- Left: Setup, the block cards, the contours. Right: the form of what is chosen. Forms come from the dataclasses.
- Smallest window 1024 x 768. Errors go to `wop.log`, crashes to `crash.log`.

## 15. Posts
- The core gives neutral operations; a post never changes the program. A post is a `*.post.ini` text file written by one engine; a missing section comes from the generic post.
- Remedies at export: fixed RPM for CSS, no coolant, arcs as lines, radius values, a function left out. A block with an open issue is left out and the output marked incomplete.
- Inch G-code: the engine converts per token; variables of custom functions are not converted.
- Tool change move: a plain rapid, or G53 with a machine position, or the post's `[change_position]`.
- Spindle ramp (off in shipped posts): speed steps down before a stop; the post refuses when it cannot know the speed.
- Only the LinuxCNC post is shipped; reference posts in `examples/posts`. No golden files, nothing marked verified: the user checks.
- LinuxCNC post, the only one run on a lathe (Schaublin 125 CNC): spindle codes always in full; G76 I, J, K as diameters in G7; a rapid back to the start Z after G76; drilling as G81 / G82 / G83 / G73.
- Generic and Fanuc-style posts are written from memory (GUESS).
- Next posts, in order: Siemens, Mazak, Okuma, Heidenhain, Mach3/4, Centroid, Haas. A neutral operation must work in every post or have a remedy.

## 16. Files
- Project: versioned JSON; save-load-save gives the same bytes.
- `examples` ships in the Windows zip; written by `tools/make_*.py`, except those saved from the window.
- Windows release: a zip (`tools/build_exe.py`), no installer, not signed; `opengl32sw.dll` stays in for old PCs.
- Linux: `tools/install_linux_compiled.sh`; without the compiled core a small PC freezes while planning. Only Debian 13 tested.
- No freeze watchdog: its dump crashed the program on a slow computer.
- GitHub: private history stays on Gitea; one public commit per release with tag, zip and SHA-256.

## 17. Integration
- None in the first release; a small bridge to LinuxCNC later. All logic stays in core.
- The lathe PC: LinuxCNC 2.9.8, Debian 13, X11; its `tool.tbl` has extra words that are kept; its ini and table are fixtures in `tests/data/`. Never start `linuxcnc` from a script.
