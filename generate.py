"""Generate a live OpenAlex metrics card (SVG) for the Indonesian Nursing Journal.

Run daily by GitHub Actions. Uses only the Python standard library.
Output: openalex-card.svg
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from xml.sax.saxutils import escape

SOURCE_ID = "S5407042063"
MAILTO = ""  # optional: journal email for the OpenAlex polite pool, e.g. "editor@example.org"
API = f"https://api.openalex.org/sources/{SOURCE_ID}" + (f"?mailto={MAILTO}" if MAILTO else "")
OUT = "openalex-card.svg"

W = 360
BLUE_DARK, BLUE_MID, BLUE = "#24357a", "#2b5876", "#3563e9"
TEXT, MUTED, LINE = "#1f2937", "#6b7280", "#f0f1f3"
FONT = "Helvetica, Arial, 'Segoe UI', sans-serif"


def fetch():
    req = urllib.request.Request(API, headers={"User-Agent": "INJ-metrics-card"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def fmt(n):
    return "–" if n is None else f"{n:,}"


def build_svg(d, now):
    s = d.get("summary_stats") or {}
    two_yr = s.get("2yr_mean_citedness")
    rows = [
        ("Articles indexed", fmt(d.get("works_count"))),
        ("Citations", fmt(d.get("cited_by_count"))),
        ("h-index", fmt(s.get("h_index"))),
        ("i10-index", fmt(s.get("i10_index"))),
        ("2-year mean citedness", "–" if two_yr is None else f"{two_yr:.2f}"),
    ]
    years = sorted(d.get("counts_by_year") or [], key=lambda y: y["year"])[-6:]

    p = []
    y = 0
    # header
    p.append(f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{BLUE_DARK}"/>'
             f'<stop offset="1" stop-color="{BLUE_MID}"/></linearGradient>'
             f'<clipPath id="c"><rect width="{W}" height="H_TOTAL" rx="12"/></clipPath></defs>')
    p.append('<g clip-path="url(#c)">')
    p.append('<rect width="100%" height="100%" fill="#ffffff"/>')
    p.append(f'<rect width="{W}" height="52" fill="url(#g)"/>')
    p.append(f'<text x="18" y="32" fill="#fff" font-size="13" font-weight="700" letter-spacing="2">OPENALEX METRICS</text>')
    p.append(f'<rect x="{W-62}" y="17" width="44" height="20" rx="10" fill="#ffffff" fill-opacity="0.2"/>')
    p.append(f'<text x="{W-40}" y="31" fill="#fff" font-size="11" font-weight="700" text-anchor="middle" letter-spacing="1">INJ</text>')
    y = 60

    # metric rows
    for i, (label, val) in enumerate(rows):
        cy = y + 22
        p.append(f'<text x="18" y="{cy}" fill="{TEXT}" font-size="14">{escape(label)}</text>')
        p.append(f'<text x="{W-18}" y="{cy}" fill="{BLUE}" font-size="15" font-weight="700" text-anchor="end">{escape(val)}</text>')
        if i < len(rows) - 1:
            p.append(f'<line x1="18" x2="{W-18}" y1="{y+34}" y2="{y+34}" stroke="{LINE}"/>')
        y += 34

    # citations per year bars
    y += 16
    p.append(f'<text x="18" y="{y}" fill="{MUTED}" font-size="12">Citations per year</text>')
    y += 10
    chart_h, top_pad = 70, 16
    if years:
        maxv = max([v["cited_by_count"] for v in years] + [1])
        gap = 8
        bw = (W - 36 - gap * (len(years) - 1)) / len(years)
        base = y + top_pad + chart_h
        for i, v in enumerate(years):
            x = 18 + i * (bw + gap)
            h = max(2, round(v["cited_by_count"] / maxv * chart_h))
            p.append(f'<rect x="{x:.1f}" y="{base-h}" width="{bw:.1f}" height="{h}" rx="3" fill="{BLUE}"/>')
            p.append(f'<text x="{x+bw/2:.1f}" y="{base-h-4}" fill="#374151" font-size="11" font-weight="700" text-anchor="middle">{v["cited_by_count"]}</text>')
            p.append(f'<text x="{x+bw/2:.1f}" y="{base+14}" fill="{MUTED}" font-size="10" text-anchor="middle">{v["year"]}</text>')
        y = base + 26
    else:
        y += 20

    # button
    p.append(f'<rect x="18" y="{y}" width="{W-36}" height="38" rx="8" fill="{BLUE}"/>')
    p.append(f'<text x="{W/2}" y="{y+24}" fill="#fff" font-size="14" font-weight="700" text-anchor="middle">View OpenAlex Profile</text>')
    y += 54

    # footer
    p.append(f'<rect x="0" y="{y}" width="{W}" height="30" fill="#f8fafc"/>')
    p.append(f'<text x="18" y="{y+19}" fill="#9ca3af" font-size="11">Source: OpenAlex</text>')
    p.append(f'<text x="{W-18}" y="{y+19}" fill="#9ca3af" font-size="11" text-anchor="end">Updated {now:%d %b %Y}</text>')
    y += 30
    p.append('</g>')
    p.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{y-1}" rx="12" fill="none" stroke="#e5e7eb"/>')

    body = "\n".join(p).replace("H_TOTAL", str(y))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}" '
            f'font-family="{FONT}" role="img" aria-label="OpenAlex metrics for Indonesian Nursing Journal">\n'
            f'<title>OpenAlex metrics – Indonesian Nursing Journal</title>\n{body}\n</svg>\n')


def main():
    if len(sys.argv) > 1:  # optional: local JSON file for testing
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = fetch()
    now = datetime.now(timezone(timedelta(hours=7)))  # Asia/Jakarta
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build_svg(data, now))
    print("Wrote", OUT)


if __name__ == "__main__":
    main()
