# Offline workflow

Run from the skill folder with Python 3.10 or later. No third-party modules are required.

## Reading a layer

```sh
python scripts/resume.py source.gcode --layer 549 --report inspection.html
```

The parser counts Bambu Studio `; CHANGE_LAYER` markers, expects increasing `; Z_HEIGHT:` values and a machine end marker. Line numbers start at 1. Events list the line, command and number of preceding XY moves with positive E in that layer. They include conditional blocks even when firmware would skip them. Both XY coordinates must appear. These counts do not model execution.

When part of a layer is complete, locate the exact remaining path using the original job, its preview and independent evidence. A prepared tail may start within the original layer and renumber it as 1. The converter cannot infer or cut that seam. Never use a complete 549th layer as a silent substitute for the remainder. If T0/T1, AMS blocks, purge, conditional macros, extra materials or ambiguous retractions remain, resolve them in a separate expert review. A file with one external spool can still contain tool changes.

## Narrow conversion profile

The offline converter expects a complete, already reviewed plain UTF-8 tail. It replaces the existing preamble and footer. It supports the A1 mini, 0.4 mm nozzle, a single PETG profile, millimetres, absolute XY/Z, relative E, explicit start XY, feed, fan and layer Z. Inspect the header and the entire discarded preamble for machine state that matters. Check actual filament requirements, input integrity, extrusion state and the expected count independently. The bundled fixture demonstrates the syntax only.

Supply the **first remaining layer in that file**, the **first deposition line in it**, and the physical height of the last completed layer explicitly. Example with synthetic data from the repository root:

```sh
python skills/bambu-resume/scripts/resume.py tests/sample.txt --layer 1 --first-line 16 --base 10 --bed 70 --nozzle 245 --draft demo.review.txt --report demo.html
```

The draft assumes the tip is already at a known clean surface reference and XY coordinates remain valid. Contact with a flexible bridge or raised seam, a changed nozzle, a shifted plate, an unknown gap, or an intervening automatic move can invalidate that assumption. It does not measure contact. Do not probe a part with Home. Firmware startup behavior and initial soft-limit coordinates must be independently understood.

Review the fixed 5 mm lift, move to X5 Y90, heating, approach and staged descent. The converter uses relative Z, restores absolute XY and relative E, enables XYZ software limits, and performs no selection, purge, homing or mesh probing. Non-extruding single-turn spiral lifts become vertical moves. The final routine retracts 0.4 mm, lifts 2 mm, switches off heating and fan and parks at X5 Y160. These defaults are specific to this profile. Verify clearance for the whole toolhead, moving plate, supports and beam.

The digest compares ordered layer indices, XY start and end, deposition Z, command and explicitly supplied parameters on positive XY extrusion moves. It excludes other travels, inherited feed rates, firmware macros and physical registration. Endpoints are not a swept-volume check. The tool cannot prove adhesion, actual temperature, priming, axis position, arc clearance, absence of firmware startup actions or successful printing. A matching digest is a static result only.

## Observed example

One A1 mini operator reported about eight visually aligned new layers after a restart. Layer 549 of 987 was displayed. The selected hypothesis resumed after a support interface and a material-change block. The manual reference was assumed at 114.556 mm. The first deposition was at 114.638 mm. The reviewed tail contained 439 layers and 166,998 deposition moves. These numbers must never become defaults for another model. The exact stop and the finished part's strength were not verified.
