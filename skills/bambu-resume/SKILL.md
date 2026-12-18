---
name: bambu-resume
description: Inspect interrupted Bambu Studio G-code, identify uncertain layer boundaries, and prepare offline relative-Z recovery drafts for a Bambu Lab A1 mini with single PETG. Use for failed 3D prints still attached to the build plate, layer restarts, and checking recovery paths. Also handles Russian requests to resume printing (продолжить печать с нужного слоя).
---

# Bambu Resume

Answer in the user's language. Work offline. Treat the printer, network, camera, and heater controls as separate tasks. This skill never operates a printer.

## Establish evidence

1. Preserve the job and plate. Ask about pause versus cancellation, power cycles, homing, movement, adhesion, support damage and what last printed. Check available context first. Do not instruct the user to cancel, home on the part, override a warning or move into contact to satisfy a prerequisite.
2. Keep the original unchanged. Prefer its exact plain-text G-code. Record its SHA-256. A reslice needs separate comparison of orientation, scale, plate position, support placement, filament, layer heights and paths across the seam. If the file is corrupt, stop conversion.
3. Run `python scripts/resume.py "file.gcode" --layer N` from the skill folder. N is one-based within the input. Add `--report inspection.html` for a local visual report. Compare neighboring layers. Use Z_HEIGHT values including adaptive layers. A display counter can advance before deposition. Report tool-change and timelapse events as hypotheses.
4. State the assumed last complete layer, first remaining path, base height, next Z and difference. Explain overlap or gap risks. Never infer a precise stop from percent, temperature, a photo of infill or a zero line counter. An axis flag cannot locate a physical surface.

## Interpret a reported Home and manual Z adjustment

In the [A1 mini case (English / русский)](references/workflow.md#observed-example), Home touched the part and lifted. Several subsequent Z-down presses brought the tip back to light contact with the top layer. The recovery file referenced that final contact. Distinguish it from the post-Home position and from the nominal slicer height. Describe this as a past observation. Never infer a press count, repeat the sequence as a calibration recipe or assume infill is rigid.

## Prepare and check

Read [references/workflow.md](references/workflow.md) before drafting or interpreting a partial layer. Require a reviewed single-material tail, explicit base, known XY registration, trustworthy surface reference, intact supports, verified clearance and a primed nozzle. If information is missing, inspect only and name the uncertainty. For a simulation, explicitly label the assumptions and keep the result offline.

Use the bundled converter only within its documented profile. Do not automatically delete material changes, invent missing data, skip a warning, assert physical alignment for the user or lower limits to make a conversion pass. Keep the draft suffix. If the converter rejects input, report the reason and the relevant line.

Compare the path digest, layer count, first and last Z, XY approach, lift, temperature, retraction, clearance and end sequence. State what the check does not cover. Do not publish private files or credentials. Distinguish a visually confirmed restart from completion of the full print.
