"""Draws assets/activity.svg from the last 31 days of public contributions (no numbers shown)."""
import json, os, urllib.request, datetime

q = '{user(login:"mesferatus"){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                             {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
weeks = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
d = [x for w in weeks for x in w["contributionDays"]][-31:]
v = [x["contributionCount"] for x in d]

W, H, L, R, T, B = 1200, 360, 70, 30, 70, 60
mx, n = max(max(v), 1), len(v)
pts = [(L + i * (W - L - R) / (n - 1), H - B - (c / mx) * (H - T - B)) for i, c in enumerate(v)]
line = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
for a, b in zip(pts, pts[1:]):
    m = (a[0] + b[0]) / 2
    line += f" C{m:.1f},{a[1]:.1f} {m:.1f},{b[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
area = line + f" L{pts[-1][0]:.1f},{H-B} L{pts[0][0]:.1f},{H-B} Z"
grid = "".join(f'<line x1="{L}" x2="{W-R}" y1="{H-B-k*(H-T-B)/4:.0f}" y2="{H-B-k*(H-T-B)/4:.0f}" stroke="#2c1c47" stroke-dasharray="3 6"/>' for k in range(5))
lab = "".join(f'<text x="{pts[i][0]:.0f}" y="{H-B+28}" text-anchor="middle">{datetime.date.fromisoformat(d[i]["date"]).strftime("%d %b")}</text>' for i in range(0, n, 5))
dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4 if c else 2.5}" fill="{"#f4ecd8" if c else "#4a3275"}" class="p" style="animation-delay:{i*.05:.2f}s"/>' for i, ((x, y), c) in enumerate(zip(pts, v)))
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Ubuntu,sans-serif">
<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8e6cc4" stop-opacity=".55"/><stop offset="1" stop-color="#2c1c47" stop-opacity=".05"/></linearGradient>
<linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="#cdb4ff"/><stop offset="1" stop-color="#e2bd62"/></linearGradient></defs>
<style>text{{fill:#9d8bbd;font-size:13px}} .h{{fill:#cdb4ff;font-size:20px;font-weight:600}} .ln{{stroke-dasharray:4000;stroke-dashoffset:4000;animation:dr 2.4s ease forwards}} @keyframes dr{{to{{stroke-dashoffset:0}}}} .p{{opacity:0;animation:fi .5s ease forwards}} @keyframes fi{{to{{opacity:1}}}}</style>
<text x="600" y="38" text-anchor="middle" class="h">☾  the last 31 days  ☽</text>
{grid}{lab}<path d="{area}" fill="url(#a)"/><path d="{line}" fill="none" stroke="url(#l)" stroke-width="3" class="ln"/>{dots}</svg>'''
open("assets/activity.svg", "w", encoding="utf-8").write(svg)
