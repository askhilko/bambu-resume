# Bambu Resume

**Resume an interrupted Bambu Lab A1 mini print on the existing part.** An experimental Codex skill and offline Python tool for layer inspection, relative-Z recovery drafts and deposition-path comparison. [Инструкция на русском](README.ru.md)

| Before · part still attached | After restart · visible seam |
|:---:|:---:|
| ![Interrupted PETG print with supports on the plate](docs/side.jpg) | ![New layers above the horizontal restart seam](docs/resumed.jpg) |

**One observed restart.** At the first check, about eight new layers were visible. The photo shows further deposition above a visible join. Completion and joint strength are unverified. The first restart used a manually prepared file. This repo reconstructs the workflow from that case.

## Try it locally

Python 3.10+ and the standard library are enough. From the repository root, try the synthetic two-layer example. It is for testing only.

```sh
python skills/bambu-resume/scripts/resume.py tests/sample.txt --layer 1 --report layer.html
python skills/bambu-resume/scripts/resume.py tests/sample.txt --layer 1 --first-line 16 --base 10 --bed 70 --nozzle 245 --draft demo.review.txt --report draft.html
python -m unittest discover -s tests
```

Open the HTML files locally. Choose fresh output names on repeat runs. Existing files are never overwritten.

## Use with Codex

Copy [skills/bambu-resume](skills/bambu-resume) into `~/.codex/skills/` or your project's `.agents/skills/`. Start a new session and try:

> $bambu-resume Inspect my Bambu Studio file around layer 549. Compare adjacent heights and flag tool changes. Keep the printer idle.

## What happened at layer 549?

A percentage and a layer number leave several plausible stop points. This screenshot is from a **desktop reslice**. It locates T1 and the timelapse block. Command counts can differ from the original phone job. The stop at the tool change remains a hypothesis.

![Layer 549 inspection with the T1 and M971 events](docs/inspect.png)

I assumed the support interface was complete and resumed partway through layer 549, after the material-change block. A separate, reviewed single-material tail supplied the remaining paths. Its first layer maps to original layer 549. The photograph shows why a grid surface alone cannot prove which paths were finished.

![Top view showing four supports and grid infill](docs/top.jpg)

### How I set the Z reference on the A1 mini

After cancelling the job, I left the part on the plate and pressed **Home**. The nozzle touched the top layer and lifted slightly on its own. In the **XYZ** menu, I then pressed **Z ↓** several times until the clean, cold nozzle just touched a thin strand of grid infill near the center of the part. There was no visible gap.

The file used that final contact position as the reference for relative Z moves. I took the nominal surface height of 114.556 mm from the slice. The nozzle first lifted 5 mm for travel. The first resumed line was set 0.082 mm above the contact point, corresponding to Z 114.638 mm in the original model.

> This describes one restart. Homing over a part can cause a collision, and thin infill can flex. Contact alone cannot establish the absolute height above the bed.

### Path comparison

The new draft and the file used on the printer matched on **166,998 deposition moves across 439 layers**. Both finish deposition at 175.872 mm. The draft parks at 177.872 mm, the field file at 178 mm. Travel, speed and parking can differ even with the same deposition digest.

![Static comparison of the prepared tail and the new relative-Z draft](docs/verified.png)

## Scope and limits

- Inspection reads plain-text Bambu Studio layer markers and reports nominal Z, line numbers and selected commands. It cannot infer the interrupted instruction.
- Drafting requires an already reviewed single-PETG tail for an A1 mini with a 0.4 mm nozzle. It does **not** automatically turn a multi-material slice into that tail. Unknown motion, tool changes or conflicting modes stop conversion.
- Read [the input contract and assumptions](skills/bambu-resume/references/workflow.md). Fixed clearance moves, a known physical reference, valid XY registration and priming all need independent review. An axis flag cannot verify contact. **Do not home on an occupied plate.**
- The tool writes review text only. It never connects to the printer, changes heaters, uploads or starts jobs. A matching path digest cannot certify safe motion.

The original experiment used [Layer Rescue](https://github.com/EmirhanSyl/layer-rescue) during preparation. This repository contains an independent, narrower offline implementation. No model files, printer credentials or ready-to-print jobs are included. Unofficial project, independent of Bambu Lab.
