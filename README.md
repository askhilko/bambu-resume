# Bambu Resume

**Resume an interrupted Bambu Lab A1 mini print on the existing part.** An experimental Codex skill and offline Python tool for layer inspection, relative-Z recovery drafts and deposition-path comparison. [Инструкция на русском](README.ru.md)

| Before · part still attached | After restart · visible seam |
|:---:|:---:|
| ![Interrupted PETG print with supports on the plate](docs/side.jpg) | ![New layers above the horizontal restart seam](docs/resumed.jpg) |

**One observed restart.** The operator reported about eight new layers at the first check. The photo shows further deposition above a visible join. Completion and joint strength are unverified. The first restart used a manually prepared file. This repo reconstructs the workflow from that case.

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

The operator chose a partial layer restart after the support interface. A separate, reviewed single-material tail supplied the remaining paths. Its first layer maps to original layer 549. The previous nominal height was 114.556 mm and the next was 114.638 mm. The photograph shows why a grid surface alone cannot prove which paths were finished.

![Top view showing four supports and grid infill](docs/top.jpg)

The new draft and the file used on the printer matched on **166,998 deposition moves across 439 layers**. Both finish deposition at 175.872 mm. The draft parks at 177.872 mm, the field file at 178 mm. Travel, speed and parking can differ even with the same deposition digest.

![Static comparison of the prepared tail and the new relative-Z draft](docs/verified.png)

## Scope and limits

- Inspection reads plain-text Bambu Studio layer markers and reports nominal Z, line numbers and selected commands. It cannot infer the interrupted instruction.
- Drafting requires an already reviewed single-PETG tail for an A1 mini with a 0.4 mm nozzle. It does **not** automatically turn a multi-material slice into that tail. Unknown motion, tool changes or conflicting modes stop conversion.
- Read [the input contract and assumptions](skills/bambu-resume/references/workflow.md). Fixed clearance moves, a known physical reference, valid XY registration and priming all need independent review. An axis flag cannot verify contact. **Do not home on an occupied plate.**
- The tool writes review text only. It never connects to the printer, changes heaters, uploads or starts jobs. A matching path digest cannot certify safe motion.

The original experiment used [Layer Rescue](https://github.com/EmirhanSyl/layer-rescue) during preparation. This repository contains an independent, narrower offline implementation. No model files, printer credentials or ready-to-print jobs are included. Unofficial project, independent of Bambu Lab.
