"""Self-contained, read-only HTML output. No network resources."""

from html import escape


def render(report):
    rows = report["events_line_command_count"]
    v = report.get("verified")
    title = "Deposition paths match" if v else "Layer inspection"
    summary = (
        f"{v['layers']} layers / {v['depositions']:,} deposition moves compared"
        if v
        else f"File layer {report['layer']} of {report['total']} / {report['depositions']:,} deposition moves"
    )
    cards = [
        ("Layer Z", f"{report['z']:.3f} mm"),
        ("First extrusion line", str(report.get("first_deposition_line", "—"))),
        ("Commands flagged", str(len(rows))),
    ]
    if v:
        cards[1:] = [
            ("Last deposition", f"{v['last_deposition_z']:.3f} mm"),
            ("Parking Z", f"{v['final_position_z']:.3f} mm"),
        ]
    tiles = "".join(
        f"<div>{label}<strong>{value}</strong></div>" for label, value in cards
    )
    if v:
        details = (
            "<h2>Path fingerprint · SHA-256</h2><code>" + v["path_digest"] + "</code>"
        )
    else:
        items = "".join(
            f"<tr><td>{line}</td><td>{escape(cmd)}</td><td>{n}</td></tr>"
            for line, cmd, n in rows
        )
        details = (
            (
                "<table><tr><th>Line</th><th>Command</th><th>Prior deposition moves</th></tr>"
                + items
                + "</table>"
            )
            if items
            else "<p>No tracked events in this layer.</p>"
        )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bambu Resume · {title}</title><style>
*{{box-sizing:border-box}}body{{background:#10232d;color:#eef6fa;margin:0;
font:18px/1.45 'Segoe UI',sans-serif}}main{{max-width:1080px;padding:36px 5%;margin:auto}}
header{{display:flex;justify-content:space-between;font:bold 15px monospace;color:#69dfc8;
letter-spacing:1.6px}}h1{{font-size:38px;line-height:1.1;margin:32px 0 8px}}
section{{display:flex;gap:12px;flex-wrap:wrap;margin:28px 0}}
div{{background:#1b3744;padding:18px 22px;flex:1;min-width:190px;border-radius:10px;
font-size:16px;color:#c4d6e0}}strong{{display:block;font: bold 26px/1.6 Consolas,monospace;color:#fff}}
h2,th{{font-size:16px;color:#94c5d5}}code{{overflow-wrap:anywhere;color:#69dfc8}}
table{{width:100%;text-align:left;border-collapse:collapse;font:17px Consolas,monospace}}
td,th{{padding:8px 10px;border-bottom:1px solid #335361}}td:nth-child(2){{color:#69dfc8}}
footer{{border-left:3px solid #ffbd76;padding-left:14px;color:#ffdaab;margin-top:30px;font-size:16px}}
</style><main><header><span>BAMBU RESUME</span><span>OFFLINE / REVIEW</span></header>
<h1>{title}</h1>{summary}<section>{tiles}</section>{details}
<footer>Static analysis only. Verify physical alignment, clearance and firmware behavior separately.</footer>
</main></html>"""
