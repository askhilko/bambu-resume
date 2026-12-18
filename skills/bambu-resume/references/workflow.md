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

### English · A1 mini, layer 549 of 987

After cancelling the job, I left the part on the plate and pressed **Home**. The nozzle touched the top layer and lifted slightly on its own. In the **XYZ** menu, I then pressed **Z ↓** several times until the clean, cold nozzle just touched a thin strand of grid infill near the center of the part. There was no visible gap.

The file used that final contact position as the reference for relative Z moves. I took the nominal surface height of 114.556 mm from the slice. The nozzle first lifted 5 mm for travel. The first resumed line was set 0.082 mm above the contact point, corresponding to Z 114.638 mm in the original model.

> This describes one restart. Homing over a part can cause a collision, and thin infill can flex. Contact alone cannot establish the absolute height above the bed.

### Русский · A1 mini, слой 549 из 987

После отмены задания я оставил деталь на пластине и нажал **Home**. Сопло коснулось верхнего слоя и само немного приподнялось. Затем в меню **XYZ** я несколько раз нажал **Z ↓**, пока чистое холодное сопло слегка коснулось тонкой перемычки сетки в центре детали. В точке касания видимого зазора не осталось.

Именно от этого положения файл отсчитывал перемещения по Z. За высоту верхнего слоя я принял 114,556 мм по нарезке. Сначала сопло поднялось на 5 мм для переезда. Первую линию продолжения файл задал на 0,082 мм выше точки касания, что соответствует Z114,638 мм в исходной модели.

> Это описание одного случая. Home над деталью может привести к столкновению, а тонкая перемычка может прогнуться. По касанию нельзя определить абсолютную высоту над столом.

### Evidence / Что проверено

The restart assumed the support interface was complete. The reviewed tail began after the material change and contained 439 layers and 166,998 deposition moves. About eight new layers were visible at the first check. The exact interruption point and joint strength remain unknown.

При восстановлении исходили из того, что контактная площадка уже напечатана. Файл начинался после блока смены материала и содержал 439 слоёв и 166 998 движений с подачей. При первой проверке было видно около восьми новых слоёв. Точная точка остановки и прочность стыка неизвестны.
