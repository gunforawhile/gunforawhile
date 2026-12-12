"""Draws the animated profile cards. Run by .github/workflows/arcade.yml."""
import base64, json, math, os, re, urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "gunforawhile")
TAGLINE = "Final-year CS student, interested in Software Engineering."
W = 840
# Box colours: change these three to recolour every box
BLUE_GLOW, PURPLE_GLOW, GREEN_GLOW = "#4f8cff", "#a371f7", "#7ee787"
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
GREEN = ["#1b2030", "#0e4429", "#006d32", "#26a641", "#39d353"]
BLUE = ["#1b2030", "#1d3557", "#2b5b8a", "#3f83c4", "#67b0ff"]
QUERY = """query($u:String!){user(login:$u){name bio avatarUrl(size:160)
 repositories(first:50,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
  nodes{name description stargazerCount pushedAt languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionLevel}}}}}}"""

# Edit these lists to change the Technical Stack box: (name, image link)
STACK = [
    ('Programming Languages',
     [('Python', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/python/python-original.svg'), ('Java', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/java/java-original.svg'), ('C++', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/cplusplus/cplusplus-original.svg'), ('JavaScript', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/javascript/javascript-original.svg'), ('Bash', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/bash/bash-original.svg')],
     [('SQL', 'https://img.shields.io/badge/SQL-336791?style=for-the-badge')]),
    ('Frontend',
     [('Next.js', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/nextjs/nextjs-original.svg'), ('HTML5', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/html5/html5-original.svg'), ('CSS3', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/css3/css3-original.svg')],
     []),
    ('Backend',
     [('FastAPI', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/fastapi/fastapi-original.svg'), ('Swagger UI', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/swagger/swagger-original.svg'), ('Nginx', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/nginx/nginx-original.svg')],
     [('REST API', 'https://img.shields.io/badge/REST_API-005571?style=for-the-badge'), ('OpenAPI', 'https://img.shields.io/badge/OpenAPI-6BA539?style=for-the-badge&logo=openapiinitiative&logoColor=white'), ('Server-Sent Events', 'https://img.shields.io/badge/Server--Sent_Events-555555?style=for-the-badge'), ('JSP', 'https://img.shields.io/badge/JSP-E76F00?style=for-the-badge')]),
    ('Database',
     [('MySQL', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/mysql/mysql-original.svg'), ('PostgreSQL', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/postgresql/postgresql-original.svg'), ('MariaDB', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/mariadb/mariadb-original.svg'), ('MongoDB', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/mongodb/mongodb-original.svg')],
     [('Galera Cluster', 'https://img.shields.io/badge/Galera_Cluster-003545?style=for-the-badge'), ('Multi-Master Replication', 'https://img.shields.io/badge/Multi--Master_Replication-4479A1?style=for-the-badge'), ('JDBC', 'https://img.shields.io/badge/JDBC-5382A1?style=for-the-badge')]),
    ('DevOps & Cloud',
     [('Google Cloud', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/googlecloud/googlecloud-original.svg'), ('Linux', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/linux/linux-original.svg'), ('Ubuntu', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/ubuntu/ubuntu-original.svg'), ('Debian', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/debian/debian-original.svg'), ('AlmaLinux', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/almalinux/almalinux-original.svg')],
     [('Proxmox VE', 'https://img.shields.io/badge/Proxmox_VE-E57000?style=for-the-badge&logo=proxmox&logoColor=white'), ('Oracle VirtualBox', 'https://img.shields.io/badge/VirtualBox-183A61?style=for-the-badge&logo=virtualbox&logoColor=white'), ('Virtual Machines', 'https://img.shields.io/badge/Virtual_Machines-555555?style=for-the-badge'), ('SSL/TLS Configuration', 'https://img.shields.io/badge/SSL%2FTLS_Configuration-3C873A?style=for-the-badge')]),
    ('Tools',
     [('Git', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/git/git-original.svg'), ('VS Code', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/vscode/vscode-original.svg'), ('Jupyter Notebook', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/jupyter/jupyter-original.svg'), ('npm', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/npm/npm-original-wordmark.svg'), ('Apache Maven', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/maven/maven-original.svg'), ('Apache Tomcat', 'https://raw.githubusercontent.com/devicons/devicon/master/icons/tomcat/tomcat-original.svg')],
     [('GitHub', 'https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white'), ('Google Colab', 'https://img.shields.io/badge/Google_Colab-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white'), ('Alembic', 'https://img.shields.io/badge/Alembic-6BA81E?style=for-the-badge')]),
]
CONNECT = [
    ('LinkedIn', 'https://raw.githubusercontent.com/gauravghongde/social-icons/9d939e1c5b7ea4a24ac39c3e4631970c0aa1b920/SVG/Color/LinkedIN.svg'),
    ('Gmail', 'https://raw.githubusercontent.com/gauravghongde/social-icons/9d939e1c5b7ea4a24ac39c3e4631970c0aa1b920/SVG/Color/Gmail.svg'),
]


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    reply = json.load(urllib.request.urlopen(req))
    if reply.get("errors"):
        raise SystemExit(reply["errors"])
    user = reply["data"]["user"]
    with urllib.request.urlopen(user["avatarUrl"]) as r:
        kind = r.headers.get_content_type()
        user["avatar"] = f"data:{kind};base64," + base64.b64encode(r.read()).decode()
    return user


def short(s, n):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def text(x, y, s, size=13, fill="#8b95a9", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def card(h, body):
    glows = "".join(
        f'<radialGradient id="g{i}"><stop offset="0" stop-color="{c}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, c in enumerate((BLUE_GLOW, PURPLE_GLOW, GREEN_GLOW)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
            'font-family="Segoe UI,Helvetica,Arial,sans-serif">'
            f'<defs>{glows}<linearGradient id="edge" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">'
            f'<stop offset="0" stop-color="{BLUE_GLOW}"/><stop offset=".5" stop-color="{PURPLE_GLOW}"/>'
            f'<stop offset="1" stop-color="{GREEN_GLOW}"/></linearGradient>'
            f'<clipPath id="c"><rect width="{W}" height="{h}" rx="18"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="#0d1117"/>'
            f'<ellipse cx="130" cy="0" rx="300" ry="150" fill="url(#g0)"/>'
            f'<ellipse cx="470" cy="{h}" rx="320" ry="150" fill="url(#g1)"/>'
            f'<ellipse cx="{W-60}" cy="20" rx="260" ry="150" fill="url(#g2)"/>{body}</g>'
            f'<rect x="1" y="1" width="{W-2}" height="{h-2}" rx="18" fill="none" stroke="url(#edge)" stroke-width="1.5"/></svg>')


def languages(repos):
    total = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            total[e["node"]["name"]] = total.get(e["node"]["name"], 0) + e["size"]
    return sorted(total, key=total.get, reverse=True)[:4]


def header(u, repos):
    b = ('<clipPath id="a"><circle cx="90" cy="95" r="48"/></clipPath>'
         f'<image href="{u["avatar"]}" x="42" y="47" width="96" height="96" clip-path="url(#a)"/>'
         '<circle cx="90" cy="95" r="49" fill="none" stroke="#58a6ff" stroke-width="2">'
         '<animate attributeName="stroke-opacity" values="1;.3;1" dur="3s" repeatCount="indefinite"/></circle>')
    b += text(164, 66, "@" + USER, 13, "#8b95a9", 'font-weight="700"')
    b += text(164, 104, u["name"] or "Ainaa", 32, "#e6edf3", 'font-weight="800"')
    b += text(164, 130, short(u["bio"] or TAGLINE, 70), 14)
    x, colour = 44, 0
    for name in ["Python", "Java", "SQL", "HTML", "TypeScript"]:
        width = len(name) * 8 + 36
        b += f'<rect x="{x}" y="162" width="{width}" height="28" rx="14" fill="#111a2b" stroke="{(BLUE_GLOW, PURPLE_GLOW, GREEN_GLOW)[colour % 3]}"/>'
        b += text(x + width / 2, 181, name, 13, "#e6edf3", 'text-anchor="middle" font-weight="600"')
        x, colour = x + width + 12, colour + 1
    b += text(750, 100, str(sum(r["stargazerCount"] for r in repos)), 30, "#58a6ff", 'text-anchor="middle" font-weight="800"')
    b += text(750, 122, "TOTAL STARS", 11, "#8b95a9", 'text-anchor="middle" letter-spacing="2"')
    return card(216, b)


def grid(weeks, top, colours):
    left = (W - len(weeks) * 14) / 2
    cells = []
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            cells.append((left + i * 14, top + d["weekday"] * 14, LEVEL[d["contributionLevel"]]))
    return cells, "".join(
        f'<rect x="{x}" y="{y}" width="11" height="11" rx="2.5" fill="{colours[l]}"/>' for x, y, l in cells)


def jet(weeks):
    cells, b = grid(weeks, 24, GREEN)
    period, lo, hi, jy = 12.0, 70, W - 70, 196
    # one shot every half second, aimed at the lowest active day above the jet
    for n in range(24):
        t = n * 0.5 + 0.1
        x = lo + (hi - lo) * (1 - abs(2 * t / period - 1))
        near = [c for c in cells if c[2] and abs(c[0] + 5.5 - x) <= 9]
        hit = max(near, key=lambda c: c[1]) if near else None
        end = hit[1] + 5.5 if hit else 6
        a, z = t / period, min((t + 0.4) / period, 0.999)
        times = f'keyTimes="0;{a:.4f};{z:.4f};1" dur="{period}s" repeatCount="indefinite"'
        b += (f'<circle cx="{x:.1f}" cy="{jy-20}" r="3" fill="#9dffb0" opacity="0">'
              f'<animate attributeName="cy" values="{jy-20};{jy-20};{end};{end}" {times}/>'
              f'<animate attributeName="opacity" values="0;1;0;0" calcMode="discrete" {times}/></circle>')
        if hit:
            b += (f'<circle cx="{hit[0]+5.5}" cy="{hit[1]+5.5}" r="4" fill="none" stroke="#9dffb0" stroke-width="2" opacity="0">'
                  f'<animate attributeName="r" values="4;4;13;13" keyTimes="0;{z:.4f};{min(z+.04,1):.4f};1" dur="{period}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="0;1;0;0" calcMode="discrete" keyTimes="0;{z:.4f};{min(z+.04,1):.4f};1" dur="{period}s" repeatCount="indefinite"/></circle>')
    b += (f'<g><animateTransform attributeName="transform" type="translate" values="{lo} {jy};{hi} {jy};{lo} {jy}" dur="{period}s" repeatCount="indefinite"/>'
          '<path d="M-5 14 L0 30 L5 14Z" fill="#ff9d45"><animate attributeName="opacity" values="1;.3;1" dur=".25s" repeatCount="indefinite"/></path>'
          '<path d="M0 -20 L7 -2 L22 12 L22 17 L6 12 L5 16 L-5 16 L-6 12 L-22 17 L-22 12 L-7 -2Z" fill="#58a6ff"/>'
          '<circle cy="-3" r="3.5" fill="#e6f3ff"/></g>')
    # no box here; empty days are see-through so it suits light and dark themes
    b = b.replace(f'fill="{GREEN[0]}"', 'fill="#8b95a9" fill-opacity=".18"')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="240" viewBox="0 0 {W} 240">{b}</svg>'


def projects(repos):
    shown = [r for r in repos if r["name"].lower() != USER.lower()][:4]
    h = 76 + 150 * max(1, math.ceil(len(shown) / 2))
    b = text(28, 36, "PROJECTS.LIST", 13, "#58a6ff", 'letter-spacing="2" font-weight="700"')
    b += text(W - 28, 36, f"{len(shown)} projects", 12, "#8b95a9", 'text-anchor="end"')
    b += f'<rect x="28" y="50" width="{W-56}" height="1" fill="url(#edge)"/>'
    for i, r in enumerate(shown):
        x, y = 28 + (i % 2) * 398, 66 + (i // 2) * 150
        edges = r["languages"]["edges"]
        total = sum(e["size"] for e in edges)
        b += f'<rect x="{x}" y="{y}" width="386" height="136" rx="12" fill="#111826" fill-opacity=".75" stroke="url(#edge)"/>'
        b += text(x + 18, y + 32, short(r["name"], 26), 16, "#e6edf3", 'font-weight="700"')
        words, lines = (r["description"] or "No description yet").split(), [""]
        for w in words:
            if lines[-1] and len(lines[-1] + w) > 36:
                lines.append("")
            lines[-1] += w + " "
        if len(lines) > 2:
            lines = [lines[0], lines[1].strip() + "…"]
        for k, line in enumerate(lines):
            b += text(x + 18, y + 56 + k * 18, short(line.strip(), 40), 12)
        pushed = datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00"))
        b += text(x + 18, y + 116, f'★ {r["stargazerCount"]}   updated {pushed:%d %b %Y}', 12)
        cx, cy, done = x + 330, y + 68, 0
        b += f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="#1b2030" stroke-width="7"/>'
        for e in edges:
            part = e["size"] / total * 100
            b += (f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="{e["node"]["color"] or "#888"}" stroke-width="7" pathLength="100" '
                  f'stroke-dasharray="{part:.2f} {100-part:.2f}" stroke-dashoffset="{-done:.2f}" transform="rotate(-90 {cx} {cy})"/>')
            done += part
        if edges:
            b += text(cx, cy + 4, f'{edges[0]["size"]/total:.0%}', 12, "#e6edf3", 'text-anchor="middle" font-weight="700"')
    return card(h, b)


def snake(weeks, total):
    _, cells = grid(weeks, 90, BLUE)
    b = text(48, 42, "CONTRIBUTION TRAIL", 12, "#58a6ff", 'letter-spacing="3" font-weight="700"')
    b += text(48, 68, f"{total:,} contributions in the last year", 20, "#e6edf3", 'font-weight="800"') + cells
    # the snake goes down one column, up the next, and so on through every column
    left = (W - len(weeks) * 14) / 2 + 5.5
    top, bottom = 95.5, 95.5 + 6 * 14
    path = f"M{left:.1f} 84"
    for i in range(len(weeks)):
        x = left + i * 14
        path += f" L{x:.1f} {bottom if i % 2 == 0 else top}"
        if i < len(weeks) - 1:  # a half circle round the end of each column
            path += f" A7 7 0 0 {0 if i % 2 == 0 else 1} {x + 14:.1f} {bottom if i % 2 == 0 else top}"
    # then back along the bottom edge to the start
    last = left + (len(weeks) - 1) * 14
    path += f" L{last:.1f} 198 L{left - 18:.1f} 198 L{left - 18:.1f} 84 Z"
    length = len(weeks) * 84 + (len(weeks) - 1) * 22 + (last - left) + 120
    speed = 300  # pixels per second: raise it for a faster snake
    period, parts = length / speed, 40
    gap = 6 / speed  # the body circles sit 6 pixels apart
    for i in range(parts - 1, -1, -1):
        move = f'<animateMotion path="{path}" dur="{period:.1f}s" begin="{-period + i * gap:.3f}s" repeatCount="indefinite" rotate="auto"/>'
        if i:
            b += f'<circle r="{6.5 - 3.5 * i / parts:.2f}" fill="{"#8fd0ff" if i % 6 < 3 else "#58a6ff"}" opacity="{1 - .45 * i / parts:.2f}">{move}</circle>'
        else:
            b += f'<g>{move}<circle r="8" fill="#e6f3ff"/><circle cx="3" cy="-3" r="1.6" fill="#0d1117"/><circle cx="3" cy="3" r="1.6" fill="#0d1117"/></g>'
    return card(210, b)


def embed(url):
    """Pictures must be stored inside the SVG, or GitHub will not show them."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    except OSError as error:
        print("Could not load", url, error)
        return None
    width = re.search(rb'<svg[^>]*?\swidth="([\d.]+)"', raw)
    return "data:image/svg+xml;base64," + base64.b64encode(raw).decode(), float(width.group(1)) if width else 0


def pill(x, y, width, name):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="28" rx="5" fill="#1d2a44" stroke="#35588f"/>'
            + text(x + width / 2, y + 19, name, 12, "#e6edf3", 'text-anchor="middle" font-weight="700"'))


def rows(items, y, height, gap=10, limit=748):
    """Centres (width, draw) items, wrapping onto new lines when needed."""
    lines = [[]]
    for item in items:
        if lines[-1] and sum(w + gap for w, _ in lines[-1]) + item[0] > limit:
            lines.append([])
        lines[-1].append(item)
    out = ""
    for line in lines:
        x = (W - sum(w for w, _ in line) - gap * (len(line) - 1)) / 2
        for width, draw in line:
            out += draw(round(x, 1), y)
            x += width + gap
        y += height + gap
    return out, y


def icon(name, url):
    found = embed(url)
    if not found:
        width = len(name) * 8 + 28
        return width, lambda x, y: pill(x, y + 10, width, name)

    def draw(x, y):
        dark = name in ("Next.js", "Bash", "MySQL", "MariaDB")  # light disc so dark logos show
        back = f'<circle cx="{x+24}" cy="{y+24}" r="26" fill="#e6edf3"/>' if dark else ""
        size = 38 if dark and name != "Next.js" else 48
        edge = (48 - size) / 2
        return back + f'<image href="{found[0]}" x="{x+edge}" y="{y+edge}" width="{size}" height="{size}"><title>{escape(name)}</title></image>'
    return 48, draw


def badge(name, url):
    found = embed(url)
    if not found or not found[1]:
        width = len(name) * 8 + 28
        return width, lambda x, y: pill(x, y, width, name)
    return found[1], lambda x, y: f'<image href="{found[0]}" x="{x}" y="{y}" width="{found[1]}" height="28"/>'


def title(label, note):
    return (text(28, 36, label, 13, "#58a6ff", 'letter-spacing="2" font-weight="700"')
            + text(W - 28, 36, note, 12, "#8b95a9", 'text-anchor="end"')
            + f'<rect x="28" y="50" width="{W-56}" height="1" fill="url(#edge)"/>')


def technical():
    b, top = title("TECHNICAL.STACK", f"{len(STACK)} sections"), 66
    for name, icons, badges in STACK:
        inner, y = "", top + 48
        if icons:
            part, y = rows([icon(*i) for i in icons], y, 48)
            inner += part
        if badges:
            part, y = rows([badge(*i) for i in badges], y, 28)
            inner += part
        h = y - top + 8
        b += f'<rect x="28" y="{top}" width="{W-56}" height="{h}" rx="12" fill="#111826" fill-opacity=".75" stroke="url(#edge)"/>'
        b += text(46, top + 30, name, 16, "#e6edf3", 'font-weight="700"') + inner
        top += h + 12
    return card(top + 16, b)


def connect():
    """Two halves of one box, so that each logo can have its own link."""
    whole = title("CONNECT.WITH.ME", "say hello")
    whole += '<rect x="28" y="66" width="784" height="96" rx="12" fill="#111826" fill-opacity=".75" stroke="url(#edge)"/>'
    for (name, url), cx in zip(CONNECT, (370, 470)):
        found = embed(url)
        whole += (f'<image href="{found[0]}" x="{cx-22}" y="84" width="44" height="44"/>' if found else "")
        whole += text(cx, 148, name, 12, "#8b95a9", 'text-anchor="middle"')
    svg = card(184, whole)
    full = f'width="{W}" height="184" viewBox="0 0 {W} 184"'
    return [svg.replace(full, f'width="{W//2}" height="184" viewBox="{x} 0 {W//2} 184"', 1) for x in (0, W // 2)]


def build(user, folder="dist"):
    repos = user["repositories"]["nodes"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    os.makedirs(folder, exist_ok=True)
    for name, svg in {"profile": header(user, repos), "jet": jet(cal["weeks"]), "projects": projects(repos),
                      "stack": technical(), **dict(zip(("connect-left", "connect-right"), connect())),
                      "snake": snake(cal["weeks"], cal["totalContributions"])}.items():
        with open(f"{folder}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(svg)


if __name__ == "__main__":
    build(fetch())
