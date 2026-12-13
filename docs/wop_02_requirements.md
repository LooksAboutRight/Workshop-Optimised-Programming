# WOP for LinuxCNC Lathe: Requirements

What the program does, how it is tested and how far it is. Design and guesses: `wop_01_design_notes.md`.

- One row, one concept, in a few words. Detail belongs in the design notes or the test.
- IDs are stable: never renumber or reuse one; rows are grouped by topic; a new row takes the next free number of its letter.
- Test: the name of a test module in `tests`, or one short testable line.
- Status: Done, Partly, Open, Future. "not tried" = by the user; "not on machine" = the G-code has not run on the lathe.
- Retired IDs (dropped or removed): A3, A4, B8, B14, B17, B23, B24, C11, C12, C15, M11, N7, O5, O8, O9, O10, O11, T3, T9, T11.

## Architecture

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| A1 | The core is pure Python | `core/` imports without PySide6, GTK, LinuxCNC | Done |
| A2 | The app runs without LinuxCNC | Windows PC: raw part to G-code | Done |
| A5 | Coding rules | The convention check is clean | Done |
| A6 | A small bridge to LinuxCNC | - | Future |
| A7 | Extra axes later (C, live tooling) | Such a machine loads and saves without loss | Partly: no test with a project |
| C3 | Open-source libraries where one fits | Licences in `THIRD_PARTY_NOTICES.md` | Done |

## Program and blocks

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| B1 | An ordered list of blocks | Window, file and G-code keep the order | Done |
| B2 | Facing, turning, threading blocks | Each generates and reloads equal | Done |
| B3 | Boring, grooving, drilling blocks | Each example generates and passes the reach check | Done |
| B4 | A program is saved as blocks | Save, load, save: same bytes | Done |
| B9 | A single block can be run | Its moves equal those in the full program | Done |
| B10 | A block type is one registered unit | A dummy type added by one file | Done |
| B12 | Custom path block | `test_custom_path`, `test_sketch_path` | Done, not tried |
| B13 | Machine function block | A function the post lacks is not offered, or left out with the reason | Done |
| B15 | Export selected | Only the ticked block's moves; header names it | Done |
| B16 | Styles for grooving and turning contour | Both groove styles remove the same material | Done |
| B18 | Inside turning across X on a solid bar feeds down | `test_inside_across_x` | Done |
| B19 | The way back along Z keeps off the wall skin | `test_inside_review` | Done |
| B20 | A wall drawn beyond the stock is cut to the stock | `test_inside_review` | Done |
| B21 | Roughing keeps off the part; finishing follows the contour | `test_roughing_keeps_off_the_part` | Done |
| B22 | Outside turning with a left-hand tool | `test_left_hand_turning` | Done |
| B25 | Only changed blocks are planned again | `test_block_cache` | Done |
| B26 | The finishing pass is never shortened | `test_finishing_pass` | Done |
| B27 | A note names the nose radius that would follow | `test_finishing_pass` | Done |
| B28 | Work on the far side of the axis | `test_far_side` | Done, not on machine |
| B29 | Spindle direction per block | `test_spindle_direction` | Done, not on machine |
| B33 | Chamfer or fillet on a groove edge, also on a cut-off | `test_groove_edges` | Done, not on machine |
| B30 | Chamfer in a groove as wide as the blade | `test_groove_edges` | Done, not on machine |
| B31 | A groove into a bore that frees the part is a part-off | `test_groove_edges` | Done, not on machine |
| B32 | A groove edge lies on the surface at its own wall | `test_groove_edges` | Done, not on machine |
| B34 | Toolpath limits Z+, Z-, X on a contour block | `test_toolpath_limits` | Done, not tried |
| B35 | The limits of the chosen block are drawn | `test_toolpath_limits` | Done, not tried |
| B36 | Finishing allowance in X and in Z | `test_allowance_xz` | Done, not tried |
| N12 | Copy of a block or contour | The copy plans only the rest; Undo removes it | Done |

### Settings of every block

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| B5 | Coolant per block | The matching codes are written | Done |
| B6 | CSS or RPM per block, with limit | G96 with limit, then G97 | Done |
| B7 | X as radius or diameter | Same geometry in both | Done |
| B11 | One mode, G7 or G8, per program | A mixed program is written in one | Done |
| U6 | Untouched fields are dimmed | Reset dims a field again | Done |
| N2 | Finishing allowance follows the nose radius | 0.5 x radius (guessed); a typed value stays | Done |

## Raw part, setup, residual material

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| R1 | Raw part: material, outer and inner diameter | Inner not below outer is refused | Done |
| R2 | Stick-out and whole length | Stick-out required; no length = bar | Done |
| R7 | Stock runs through or ends inside the jaws | Values reload | Done |
| R8 | Notes for long stick-out and thick bar | Both give a note | Done |
| R9 | Raw part drawn in the sketch editor | `test_raw_outline`, `test_setup_form` | Done |
| R10 | Work offset of the project | The header has the code | Done, not on machine |
| R3 | Residual after each block | It never grows | Done |
| R4 | Residuals follow reorder and edits | As a program built in that order | Done |
| R5 | The residual drives rest machining and checks | Finishing cuts only the rest | Done |
| U3 | Setup first in the flow list | First, no checkbox | Done |
| U7 | Settings and machine in Setup | A typed tool change position wins | Done |
| M5 | Editable material table | An edit survives a restart | Done |

## Workholding

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| R6 | Chuck and jaws for collision | Touching a jaw step is reported | Partly: components, sets, inside clamping open |
| N10 | Inside grip check | A note names how far the jaws reach into the wall | Done, not tried |

## Contours and import

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| C1 | Contour of lines and arcs | Reloads unchanged | Done |
| C5 | One contour for several blocks | An edit changes both; a used one stays | Done |
| C9 | Contours in the flow list | `test_contour_selection`, `test_qt_real` | Done |
| C14 | Deleting a used contour: three choices | Abort, with blocks, keep blocks | Done |
| C16 | A contour typed as points | `test_points_profile` | Done, not tried |
| C17 | That sketch is fully defined | `test_points_profile` | Done, not tried |
| C10 | A block without a valid contour is left out | Export says DO NOT RUN | Done |
| C8 | Crossings are checked | `test_sketch_modes` | Done |
| C2 | Corner radius by coordinates or intersection | Both give the same contour | Done |
| C13 | Arcs from any valid inputs | To be defined | Future |
| C4 | Ellipses and B-splines as polylines | Within tolerance | Open: ignored in DXF |
| C6 | DXF import | Lines and arcs import; the rest is listed | Done: one real drawing |
| C19 | STEP import for a turning contour | `test_step_import` | Done |
| C18 | Imports get relations | `test_auto_relations` | Done, not tried |
| C20 | STEP import into a drawn raw part | `test_step_raw_part` | Done, not tried |
| C21 | STEP keeps face grooves and recesses | `test_step_grooves` | Done, not tried |
| C7 | One editor for contour, tool, workholding | `test_sketch_targets` | Done |

## Sketch editor

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| N20 | Lines, arcs, circles, snap, drag, Undo | Opens from every Sketch editor button | Done |
| N21 | Relations and dimensions with a solver | A conflict is refused | Done |
| N22 | One Dimension tool | `test_sketch_dimension_tool` | Done |
| N27 | Movable CAD-style dimensions | `test_sketch_dimension_move`, `test_sketch_text_place` | Done |
| N23 | Diameter across a centre line | `test_sketch_centre_line` | Done |
| N42 | Radius or diameter to a centre line | `test_sketch_radius_dimension` | Done |
| N45 | Angle to the spindle axis | `test_sketch_angle_to_axis` | Done |
| N24 | Trim, mirror, fillet, chamfer, construction | `test_sketch_edit`, `test_sketch_swipe_trim`, `test_sketch_modify_session` | Done |
| N43 | A fillet or chamfer is one unit | `test_sketch_corner_link` | Done |
| N44 | Fillet and chamfer with arcs | `test_sketch_corner_arcs` | Done |
| N25 | Modes: part, tool, workholding | `test_sketch_modes`, `test_sketch_targets`, `test_sketch_real_data` | Done |
| N28 | DXF import and diameter display | `test_sketch_modes` | Done |
| N47 | Locked points and lines | `test_sketch_locked` | Done |
| N48 | Dimensions to a changed part are dropped | `test_sketch_locked`, `test_custom_path` | Done, not tried |
| N49 | Stepping through a path | `test_sketch_stepping` | Done, not tried |
| N46 | Drag of a loose point | `test_sketch_free_drag` | Done |
| N26 | Pictogram buttons in sections | `test_sketch_buttons`, `test_sketch_session` | Done |
| N33 | Relation: select first or button first | `test_sketch_action_tool` | Done |
| N41 | H / V with one point waits for a second | Nothing changes before it | Done |
| N40 | Ctrl+click selects several | Click again takes one out | Done |
| N34 | Selection in its own colour | Looked at | Done |
| N37 | New mode and Esc drop the selection | `test_sketch_action_tool` | Done |
| N36 | A button per kind of named point | `test_point_kinds` | Done |
| N35 | Hide relations and dimensions | `test_sketch_buttons` | Done |
| N38 | "," or "." as decimal point | `test_decimal_comma` | Done |
| N57 | Pan without a middle button | `test_zoom_pan_keys` | Done, not tried |
| N58 | Box that adds to the selection | `test_zoom_pan_keys` | Done, not tried |

## Tools

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| T1 | A tool has cutter and holder pieces | Only holder contact is a collision | Done |
| T8 | Tool types with own forms | A new type is one file | Done |
| N29 | Order of types in the Add menu | `TOOL_TYPE_ORDER` | Done |
| N13 | Standard turning tool | Every combination builds | Done |
| N15 | Standard boring bar | Every combination builds | Done |
| T16 | Hand of the boring bar | `test_far_side` | Done |
| N16 | Standard grooving tool | Left hand gives the same groove | Done |
| N30 | Its touch-off corner | Same area for either | Done |
| N17 | Standard threading tool | The example has no findings | Done |
| T2 | Presets for inserts and drills | A drill gives the expected shape | Done |
| T12 | Tools from ISO codes | `PCLNR 2525 M12` + `CNMG 120408` closes | Done: partly guessed |
| N14 | DXF import of a tool | `test_sketch_targets` | Done |
| T10 | Tool material | Saves and reloads | Done |
| T13 | Touch-off point | A named point wins | Done |
| T20 | Shown at the touch-off point | `test_touch_off_shown` | Done, not tried |
| T14 | Finishing path offset by the nose radius | Nothing uncut on the test shapes | Partly: grooving corner open |
| T15 | Tool offset number | `G43 H5` after `T2 M6` | Done, not on machine |
| T17 | Named toolboxes | Duplicate numbers refused | Done |
| T18 | New project: no tools or default toolbox | A block without tool is reported | Done |
| T19 | Changing the toolbox | `test_toolbox_project`, `test_toolboxes_window` | Done |

### Threading

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| N11 | A designation fills the values | Matches the tables | Done |
| N61 | Menu of standard threads | `test_thread_menu` | Done, not tried |
| N64 | ISO 261 sizes in the menu (guessed) | `test_thread_menu` | Done, not tried |
| N60 | BSPT and NPT (guessed table) | `test_pipe_threads` | Done, not on machine |
| N59 | Tapered threads | `test_pipe_threads` | Done, not on machine |
| N63 | X2, crest at the end Z | `test_thread_x2` | Done, not tried |
| N65 | Depth for a partial-profile insert | `test_thread_tip` | Done, not tried |
| N9 | Run-out from the flank angle | Standard tool: 30 degrees | Done |
| N62 | Material beyond the crest warns | `test_blocks_threading` | Done, not tried |
| N66 | Cycle where possible, else passes | `test_pipe_threads` | Done, not on machine |
| N67 | No thread without spindle sync | `test_pipe_threads` | Done, not tried |

### Tool table

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| T4 | Read and write the LinuxCNC table | A sample `tool.tbl` round-trips | Partly: no UI |
| T5 | A program keeps its tools | Opens with another table | Done |
| T6 | Backup before applying | Restore is byte for byte | Partly: no UI |
| T7 | No applying while a program runs | Refused | Partly: no UI |

## Machine and units

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| M1 | Machine definition | A missing value is reported | Done |
| M2 | Values from the LinuxCNC ini | A sample ini fills them | Done |
| M8 | One file per machine importer | A dummy importer by one file | Done |
| M9 | List of machines with a default | Default loads after restart | Done |
| M12 | The project keeps a machine copy | Used when the list lacks it | Done |
| M7 | Capabilities can be off | No CSS: no warning for it | Partly: inputs not hidden |
| M10 | Spindle sync capability | Off: threading reported | Done |
| M6 | Metric or imperial machine | The ini decides | Done |
| M13 | G-code in the machine's unit | `test_post_inch` | Done, not on machine |
| M14 | Window unit independent of it | `test_display_units` | Partly: some parts stay metric; not tried |
| M15 | Type a length with its unit | 1" stores 25.4 mm | Future |

## Checks and toolpaths

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| X2 | Reach check | A groove too narrow is reported | Done |
| X3 | Collision of tool and holder | Reported with block and place | Done |
| X21 | Quick check of large arcs | `test_check_flat_arcs` | Done, not tried |
| M3 | Beyond the machine is flagged | Extent and RPM | Done |
| M4 | Spindle power estimate | Heavy flagged, light not | Done: sum not tried |
| X8 | Written as drawn | An unreachable undercut is reported | Done |
| X4 | Explicit moves, thread and drill as operations | A post without cycles maps them | Done |
| X1 | Automatic roughing | Leaves the allowance | Done |
| X7 | Contour turning block | Residual = part plus allowance | Done |
| X10 | No cut deeper than the depth of cut | Bump and pocket project | Done |
| X11 | Back of the tool keeps its free angle | No move closer | Partly: old planner enters along the wall |
| X12 | Rapids keep the clearance | `test_analytic_replay` | Partly: old planner not checked |
| X19 | Nose leftover stays as material | `test_nose_leftover` | Done, not tried |
| X18 | Finishing past a low wall ends clear | `test_turning_edge_only` | Done, not tried |
| X5 | Facing block | Flat face at Z | Done |
| X9 | Facing overtravel | Preset follows the tool | Done |
| X20 | Facing target Z preference | `test_facing_target` | Done, not tried |
| X6 | Simple turning | Residual as expected | Done |
| X15 | It starts where its material begins | `test_turning_start_z` | Done, not tried |
| X17 | A start corner on a full bar | `test_turning_edge_only` | Done, not tried |
| X13 | Taper | 10 degrees at 30 mm checks | Done |
| X14 | Taper as angle or per 100 mm | Same taper both ways | Done |

## Preview

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| V1 | 2D picture | Raw part, finished shape, paths | Done |
| V2 | Step through moves | Back and forth same picture | Done, not tried |
| V7 | Stepping stays responsive | `test_stepper` | Done |
| V8 | Background planning | `test_background_analysis` | Done |
| V9 | A saved project shows its part at once | `test_saved_part` | Done |
| V3 | Legend overlay, findings as crosses | The drawing does not move | Done |
| V4 | Follows the OS theme | Light and dark readable | Done |
| N8 | Zoom and pan | Double click shows all | Done |
| V10 | Opens on the part | `test_overlay_home` | Done, not tried |
| N50 | Rapids do not set the fit | No rapid-only point in it | Done |
| N51 | Line widths hold when zoomed | `test_qt_real` | Done |
| N56 | Zoom without a wheel | `test_zoom_pan_keys` | Done, not tried |
| V5 | 2D / 3D toggle | The window does not move | Done |
| Z1 | 3D built block by block | `test_view3d` | Done |
| Z2 | OpenGL 2 with fallback | `test_gl_view` | Done on Windows; Pi, Linux not tried |
| V6 | Colour presets | To be defined | Future |

## Postprocessors

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| O1 | Neutral operation list | No G-code text in core tests | Done |
| O12 | A post is a text file, one engine | `tests/data/posts/fake_*.post.ini` | Partly |
| O4 | A new controller is one file | A dummy post added | Done |
| O7 | Post chosen in the machine | Output changes, program not | Done |
| O13 | A post says what it supports | Checks use it | Done |
| O2 | Missing feature: message and remedy | CSS to fixed RPM, in the header | Done |
| N18 | Code table with fixed names | Same G-code as before | Done |
| N19 | Custom functions with typed variables | Bar feeder post; limits checked | Done |
| O14 | Post editor | `test_post_editor` | Done |
| O3 | LinuxCNC post tested on a machine | The reference program runs | Done: one lathe |
| O16 | Safe tool change, modal output | `test_linuxcnc_post` | Done, not on machine |
| O31 | Tool change position by `G53` | `test_machine_tool_change` | Done |
| N55 | Own code for the tool change move | `test_post_change_position` | Done, not on machine |
| N54 | Spindle ramp before a stop | `test_spindle_ramp` | Done, not on machine |
| O15 | Cutter compensation | `test_compensated_finish`, `test_post_compensation` | Partly: turning only |
| O32 | Drilling cycles | `test_drill_cycles` | Partly: not tried in material |
| O35 | Back to start Z after G76 | `test_blocks_threading` | Done, not on machine |
| O36 | Threads as G33 passes | `test_thread_passes` | Done, not on machine |
| O34 | Line numbers | `test_app_model` | Done, not tried |
| O33 | Only LinuxCNC is shipped | `test_shipped_posts` | Done |
| N3 | Plain G-code post | Writes every example | Done |
| N4 | Fanuc-style reference post | Writes every example | Done: not on a controller |
| N5 | Every post tested on all examples | `test_shipped_posts` | Done, not tried |
| N31 | No coolant capability in the machine | Not in the Machines dialog | Done |
| O6 | Posts: Siemens, Mazak, Okuma, Heidenhain, Mach | Writes every example | Open |

## Window, settings, libraries

| ID | Requirement | Test | Status |
|----|-------------|------|--------|
| U1 | Flow left, forms right | All parameters reachable | Done |
| U2 | Lines from blocks to contours | A line per block | Open: nice to have |
| U5 | Settings file for the user | Deleting it gives defaults | Done |
| N6 | Window layout and folders remembered | `test_qt_real` | Done: export folder not tried |
| N52 | Dialog size and place remembered | `test_app_settings` | Done |
| N53 | Name and version in the title | `test_version` | Done, not tried |
| N39 | Suggested export file name | `test_qt_real` | Done |
| N32 | Changed library files are read again | Taken over with a message | Done |
| U8 | Libraries for materials, workholding, tools | New, Save as, Import | Done |
| U9 | Fits 1024 x 768 | `test_small_screen` | Partly: no real screen or 125 % |
| N1 | Preferences | A wrong entry is reported | Done, not tried |
