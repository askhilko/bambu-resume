"""Offline A1 mini recovery. Standard library only, Python 3.10+."""

import argparse
import hashlib
import json
import math
import re
from pathlib import Path


def require(ok, why):
    if not ok:
        raise ValueError(why)


def words(line):
    return line.partition(";")[0].split()


def parse(line):
    op, *args = words(line)
    d = {}
    for arg in args:
        require(
            re.fullmatch(r"[A-Z]-?(?:\d+(?:\.\d*)?|\.\d+)", arg) and arg[0] not in d,
            "invalid or duplicate parameter",
        )
        d[arg[0]] = float(arg[1:])
        require(math.isfinite(d[arg[0]]), "nonfinite parameter")
    return op, d


def read(path):
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8-sig")
    require("\0" not in text, "expected plain UTF-8 G-code")
    return text.splitlines(), hashlib.sha256(raw).hexdigest()


def index(lines):
    marks = [i for i, s in enumerate(lines) if s.strip() == "; CHANGE_LAYER"]
    require(marks, "no Bambu Studio layer markers")
    require(
        lines.count("; MACHINE_END_GCODE_START") == 1, "missing or repeated end block"
    )
    end = lines.index("; MACHINE_END_GCODE_START")
    require(end > marks[-1], "truncated body")
    layers = []
    for start, stop in zip(marks, marks[1:] + [end]):
        zs = [
            float(s.split(":")[1])
            for s in lines[start:stop]
            if s.startswith("; Z_HEIGHT:")
        ]
        require(
            len(zs) == 1 and 0 < zs[0] < 180 and (not layers or zs[0] > layers[-1][2]),
            f"check layer at line {start + 1}",
        )
        layers.append((start, stop, zs[0]))
    return layers


def deposit(op, d):
    return op in ("G1", "G2", "G3") and "X" in d and "Y" in d and d.get("E", 0) > 0


def inspect(lines, layers, layer):
    start, stop, z = layers[layer - 1]
    result = {
        "layer": layer,
        "total": len(layers),
        "z": z,
        "previous_z": layers[layer - 2][2] if layer > 1 else None,
    }
    events = []
    count = 0
    for i in range(start, stop):
        row = words(lines[i])
        if not row:
            continue
        if row[0] in ("G1", "G2", "G3") and deposit(*parse(lines[i])):
            if not count:
                result["first_deposition_line"] = i + 1
            count += 1
        if row[0].startswith(("T", "M620", "M621", "M971", "M600", "G28", "G29")):
            events.append([i + 1, row[0], count])
    result.update(depositions=count, events_line_command_count=events)
    return result


def mm(x):
    return f"{x:.6f}".rstrip("0").rstrip(".") or "0"


# Only normalized tails with absolute XY, millimetres and relative E.
# Closed vocabulary prevents unreviewed macros from entering a draft.
def motion(op, d):
    keys = set(d) - {"F"}
    if "F" in d:
        require(0 < d["F"] <= 30000, "feed out of range")
    if op == "G1":
        require(
            keys in ({"X", "Y"}, {"X", "Y", "E"}, {"X", "Y", "Z"}, {"Z"}, {"E"})
            or (not keys and "F" in d),
            "unsupported linear move",
        )
    else:
        require(
            op in ("G2", "G3")
            and (
                keys == {"X", "Y", "I", "J", "E"}
                or (keys == {"Z", "I", "J", "P"} and d["P"] == 1)
            ),
            "unsupported arc",
        )
    if "X" in d:
        require(all(0 <= d[k] <= 180 for k in "XY"), "XY endpoint outside plate")
    if "E" in d:
        require(abs(d["E"]) <= 5, "large extrusion or purge")


def draft(lines, layers, layer, base, first, bed, nozzle):
    declared = [s for s in lines if s.startswith("; total layer number:")]
    require(
        declared == [f"; total layer number: {len(layers)}"], "layer count mismatch"
    )
    require(lines[-1].strip() == "; EXECUTABLE_BLOCK_END", "missing file terminator")
    require("; printer_model = Bambu Lab A1 mini" in lines, "expected A1 mini profile")
    require("; use_relative_e_distances = 1" in lines, "relative E required")
    require("; nozzle_diameter = 0.4" in lines, "expected 0.4 mm nozzle")
    require(
        "; filament_type = PETG" in lines and 60 <= bed <= 80 and 230 <= nozzle <= 260,
        "only normalized single PETG profile supported",
    )
    mode = None
    for row in lines[: layers[layer - 1][0]]:
        t = words(row)
        if t and t[0] in ("G90", "G91", "M82", "M83", "G20", "G21"):
            if t[0] == "G20":
                raise ValueError("inch mode")
            if t[0] in ("G90", "G91"):
                mode = t[0]
                extr = False
            elif t[0] in ("M82", "M83"):
                extr = t[0] == "M83"
    require(mode == "G90" and extr, "expected explicit G90 then M83")
    start, stop, top = layers[layer - 1]
    require(start < first - 1 < stop, "first deposition line is outside selected layer")
    require(
        0 < base < top
        and 0.04 <= round(top - base, 6) <= 0.32
        and (layer == 1 or base == layers[layer - 2][2]),
        "check reference height",
    )
    require(base + 5 < 180 and layers[-1][2] <= 177, "insufficient Z clearance")
    # The operator supplies a reviewed start line. Require explicit XY and Z before it.
    xy = z = feed = fan = None
    for i in range(start, first):
        row = words(lines[i])
        if not row:
            continue
        require(
            row[0] in ("G1", "G2", "G3", "M400", "M106", "M73", "M204", "G17"),
            f"unsupported entry command at line {i + 1}",
        )
        op, d = parse(lines[i])
        if i == first - 1:
            require(
                deposit(op, d) and xy and z == top and feed and fan is not None,
                "need explicit entry XY, Z, fan, feed and first deposition",
            )
            break
        if op == "M106":
            require(set(d) == {"S"} and 0 <= d["S"] <= 255, "unsupported fan")
            fan = d["S"]
        if op.startswith("G") and op != "G17":
            require(
                op == "G1" and "E" not in d, "prepare a clean entry before conversion"
            )
            motion(op, d)
            if "X" in d:
                xy = d["X"], d["Y"]
            z = d.get("Z", z)
            feed = d.get("F", feed)
    else:
        raise ValueError("first line must be deposition")
    x, y = xy
    out = f"""; REVIEW ONLY. A1 mini 0.4 PETG. Manual contact, valid XY, primed nozzle.
; NO automatic start, homing, calibration, tool selection or purge.
; Reference Z {mm(base)}. Source layer {layer}.
G21
G90
G17
M83
M211 X1 Y1 Z1
M220 S100
M221 S100
M204 S500
G91
G1 Z5 F240
M400
G90
M83
G1 X5 Y90 F1500
M400
M190 S{bed}
M109 S{nozzle}
G92 E0
M204 S1000
; CHANGE_LAYER
; Z_HEIGHT: {mm(top)}
M73 L1
M106 S{mm(fan)}
G1 X{mm(x)} Y{mm(y)} F1500
M400
G91
G1 Z-3.556 F240
G1 Z{mm(top - base - 1.444)} F60
M400
G90
M83
G1 F{mm(feed)}""".splitlines()
    z = top
    count = 1
    for i in range(first - 1, layers[-1][1]):
        line = lines[i]
        if line.strip() == "; CHANGE_LAYER":
            count += 1
            top = layers[layer + count - 2][2]
            out.extend(["; CHANGE_LAYER", "; Z_HEIGHT: " + mm(top), f"M73 L{count}"])
        if not words(line):
            continue
        try:
            op, d = parse(line)
            if op == "M73":
                continue
            if op in ("M106", "M204", "M1031"):
                require(
                    set(d) == {"S"}
                    and 0 <= d["S"] <= {"M106": 255, "M204": 20000, "M1031": 1}[op],
                    "unsupported control",
                )
            elif op in ("G17", "M400"):
                require(not d, "unexpected parameters")
            else:
                motion(op, d)
                if "Z" in d:
                    dz = round(d["Z"] - z, 6)
                    require(base < d["Z"] <= 178 and abs(dz) <= 5, "invalid Z change")
                    if "X" in d:
                        require(dz == 0, "simultaneous changing XY and Z")
                        out.append(
                            " ".join(t for t in words(line) if not t.startswith("Z"))
                        )
                        continue
                    if dz:
                        # Replace non-extruding spiral hops with vertical lifts.
                        out.extend(
                            [
                                "G91",
                                f"G1 Z{mm(dz)} F{mm(min(3600, d.get('F', feed)))}",
                                "G90",
                                "M83",
                            ]
                        )
                    if "F" in d:
                        feed = d["F"]
                    out.append("G1 F" + mm(feed))
                    z = d["Z"]
                    continue
                feed = d.get("F", feed)
                if deposit(op, d):
                    require(z == top, "extrusion outside layer Z")
            out.append(" ".join(words(line)))
        except ValueError as e:
            raise ValueError(f"line {i + 1} ({words(line)[0]}): {e}") from e
    require(z == top, "unexpected final height")
    out.extend(
        [
            "M400",
            "G1 E-0.4 F1800",
            "G91",
            "G1 Z2 F360",
            "G90",
            "M83",
            "M400",
            "M104 S0",
            "M140 S0",
            "M106 S0",
            "M204 S1000",
            "G1 X5 Y160 F3000",
            "M400",
            "M73 P100",
            "; EXECUTABLE_BLOCK_END",
        ]
    )
    return out


def trace(lines, base, relative):
    """Independently replay endpoints, extrusion and relative Z in millionths of a mm."""
    x = y = None
    z = round(base * 1e6)
    rel = extr = limits = False
    n = layer = 0
    digest = hashlib.sha256()
    previous = None
    low = high = z
    for i, line in enumerate(lines, 1):
        if line.strip() == "; CHANGE_LAYER":
            if layer:
                require(n > previous, f"empty layer before line {i}")
            previous = n
            layer += 1
        if not words(line):
            continue
        op, d = parse(line)
        if op in ("G90", "G91"):
            rel = extr = op == "G91"
        elif op == "M83":
            extr = True
        elif op == "M211":
            require(d == {"X": 1, "Y": 1, "Z": 1}, "limits disabled")
            limits = True
        elif op in ("G1", "G2", "G3"):
            if relative:
                motion(op, d)
                require(limits and ("Z" in d) == rel, f"mode or limits at {i}")
                require(
                    not rel or op == "G1" and set(d) <= {"Z", "F"},
                    "unexpected relative motion",
                )
            if "Z" in d:
                z = round(d["Z"] * 1e6) + (z if rel else 0)
                low, high = min(low, z), max(high, z)
                if relative:
                    require(round(base * 1e6) < z <= 179000000, f"height at {i}")
            if "E" in d:
                require(extr, f"absolute E at {i}")
            if "X" in d:
                require(not rel and "Y" in d, "invalid XY")
                if deposit(op, d):
                    require(x is not None and layer, "missing start point")
                    digest.update(
                        repr((layer, x, y, z, op, sorted(d.items()))).encode("ascii")
                    )
                    n += 1
                    last_deposition_z = z
                x, y = d["X"], d["Y"]
        elif op == "G92":
            require(d == {"E": 0}, "axis reset")
        else:
            require(
                op
                in (
                    "G21",
                    "G17",
                    "M73",
                    "M106",
                    "M204",
                    "M400",
                    "M1031",
                    "M190",
                    "M109",
                    "M104",
                    "M140",
                    "M220",
                    "M221",
                    "M17",
                ),
                f"unexpected {op}",
            )
    require(n and layer and n > previous, "empty final layer")
    return {
        "layers": layer,
        "depositions": n,
        "path_digest": digest.hexdigest(),
        "peak_z": high / 1e6,
        "last_deposition_z": last_deposition_z / 1e6,
        "final_position_z": z / 1e6,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument(
        "--layer", type=int, required=True, help="one-based position in this file"
    )
    parser.add_argument("--first-line", type=int, help="first deposition, one-based")
    parser.add_argument("--base", type=float)
    parser.add_argument("--bed", type=int)
    parser.add_argument("--nozzle", type=int)
    parser.add_argument("--draft")
    parser.add_argument(
        "--report", help="write a local HTML summary, without source paths"
    )
    a = parser.parse_args()
    try:
        lines, sha = read(a.source)
        layers = index(lines)
        require(1 <= a.layer <= len(layers), "layer outside file")
        report = inspect(lines, layers, a.layer)
        report["input_sha256"] = sha
        if a.draft:
            require(a.draft.endswith(".review.txt"), "output must end in .review.txt")
            require(
                None not in (a.base, a.first_line, a.bed, a.nozzle),
                "missing draft parameters",
            )
            out = draft(lines, layers, a.layer, a.base, a.first_line, a.bed, a.nozzle)
            src = ["G90", "M83"] + lines[layers[a.layer - 1][0] : layers[-1][1]]
            before = trace(src, a.base, False)
            after = trace(out, a.base, True)
            require(
                before["path_digest"] == after["path_digest"]
                and after["layers"] == len(layers) - a.layer + 1,
                "deposition mismatch",
            )
            raw = ("\n".join(out) + "\n").encode("ascii")
            with open(a.draft, "xb") as f:
                f.write(raw)
            report.update(verified=after, draft_sha256=hashlib.sha256(raw).hexdigest())
        if a.report:
            require(a.report.endswith(".html"), "report must end in .html")
            from summary import render

            with open(a.report, "x", encoding="utf-8") as f:
                f.write(render(report))
        print(json.dumps(report, indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
