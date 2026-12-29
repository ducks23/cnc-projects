# CNC projects

Shop projects cut on a hobby CNC router: DXF drawings, Vectric files and G-code (grblHAL / gSender).

## Read this before cutting

**Check every file on your own machine first.** The G-code uses my feeds, speeds, depths and zero position, and yours may differ. Preview it in your sender, check clamps and clearances, and do an air cut. Use at your own risk.

## 0.77" plywood set: `shop-dxfs-0.770-ply`

| Folder | Project |
|---|---|
| `clamp-brackets` | Wall brackets for Bessey and pipe clamps |
| `drill-cabinet` | Drill, charger and battery wall cabinet |
| `nail-gun-box` | Box for 4 nail guns that bolts to the side of the drill cabinet |

Each folder has the DXFs, a picture of the finished project, and a `gcode` folder with toolpaths and a `toolpath-preview.png`.

- **The G-code in this set has been checked in simulation only.** It had not been test cut when this was written.
- **Material:** plywood measuring 0.770" (19.56 mm), on 48" x 30" sheets. Backs are 1/4" ply. The slots are sized for this thickness, so other plywood needs different files.
- **Bit:** 1/4" end mill
- **Zero:** Z0 is the top of the plywood. X0 Y0 is the front-left corner, with the 48" side along X.
- **Units:** DXFs are in inches, G-code is in mm.
- **Speeds:** 18,000 RPM, 1143 mm/min feed, 635 mm/min plunge
- **Clearance:** rapid moves are only 5 mm above the wood. Keep clamps within 1/2" of the sheet edges and out of the path.
- **Fit test:** cut the `FIT-TEST` file first, from the same sheet and with the same zero as its main file.
- **Drill cabinet:** the bit leaves a 1/8" radius in the inside back corner of the bottom dado on both sides. Chisel it square, or round over the matching corner of the bottom panel.

DXF layers: `CUT_OUTSIDE`, `CUT_INSIDE`, `POCKET_0.25_DEEP`. Don't cut `STOCK_NO_CUT` or `LABELS_NO_CUT`.

## Door drying rack: `drying rack cnc`

Knock-down rack for 10 cabinet doors. It includes the Python script that rebuilds the DXFs for your plywood thickness. See [its README](drying%20rack%20cnc/README.md).

## Everything else

`cabinet_helpers` and the G-code files in the main folder are from other jobs. Check the depth, bit and material in each file before using it.

## License

[MIT](LICENSE)
