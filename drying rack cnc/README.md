# Door drying rack

A knock-down rack that holds 10 cabinet doors while the finish dries. Two comb-shaped side panels are joined by 3 stretchers with wedged through-tenons, so it comes apart without tools.

Each side panel is 23.5" deep x 44.9" tall, with 4.5" between door levels. The doors rest on small peaks so they barely touch the rack.

![Parts on all three sheets](door_rack_preview.png)

## Files

| File | What it is |
|---|---|
| `door_rack.py` | Python script that builds the DXFs and the preview |
| `door_rack_sheet1.dxf` | Side panel, 2 short stretchers, 2 wedges |
| `door_rack_sheet2.dxf` | Side panel, 1 short stretcher, 6 wedges |
| `door_rack_sheet3.dxf` | Optional wider version: 3 long stretchers, 6 wedges |
| `door_rack_preview.png` | Picture of all three sheets |
| `Profile 1.gcode` | Cuts sheet 1 |
| `profile2.gcode` | Cuts sheet 2 |
| `Profile 3.gcode` | Cuts sheet 3 **twice** on one sheet: 6 long stretchers, 12 wedges |

## What to cut

One rack needs 2 side panels, 3 stretchers and 6 wedges.

- **Narrow rack, 12" between the panels:** sheets 1 and 2. You get 2 spare wedges.
- **Wide rack, about 31.5" between the panels:** sheets 1 and 2 for the panels, plus sheet 3 for the long stretchers.

## Rebuild the DXFs for your plywood

The joints only fit the thickness they were made for. These files are for plywood measuring **0.77"**.

1. Install Python 3, then the libraries:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   pip install ezdxf shapely matplotlib
   ```

2. Measure your plywood with calipers. Open `door_rack.py` and change `T` near the top:

   ```python
   T = 0.77    # MEASURED plywood thickness
   ```

3. Run it from this folder:

   ```
   python door_rack.py
   ```

This **overwrites** the three DXFs and the preview in the folder you run it from. It stops with an error if parts don't fit the sheet or sit too close together.

**The script does not make G-code.** After changing any setting, make new toolpaths from the new DXFs. The `.gcode` files here only match the 0.77" version.

### Other settings

All in inches, at the top of the script.

| Setting | Now | What it changes |
|---|---|---|
| `CLR` | 0.02 | Joint clearance (bigger = looser) |
| `TOOL_R` | 0.125 | Bit radius, for the corner reliefs |
| `LEVELS` | 10 | Number of doors |
| `PITCH` | 4.5 | Space between door levels |
| `ARM` | 20.0 | Arm length |
| `INNER` | 12.0 | Space between panels, short stretchers |
| `LONG_LEN` | 36.0 | Overall length of the long stretchers |

## Cutting

- **Sheets:** 48" x 30"
- **Bit:** 1/4" end mill
- **DXF layers:** cut `CUT_INSIDE` inside the line and `CUT_OUTSIDE` outside it. `SHEET` is only a reference outline.
- **G-code:** in mm, 18,000 RPM, 1143 mm/min feed, 635 mm/min plunge, 3 passes to 19.56 mm, with tabs. Z0 is the top of the plywood.

These three G-code files have been run to completion on my machine. Check them on yours before cutting.
