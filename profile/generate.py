#!/usr/bin/env python3
"""Generate animated SVG profile cards (light+dark) for Hisham Ramadan.
Own implementation: rounded-square motif, CSS keyframes only, self-contained SVGs."""
import os, random
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.join(ROOT, "cards")
os.makedirs(CARDS, exist_ok=True)
random.seed(42)

THEMES = {
    "dark":  dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3",
                  muted="#8b949e", accent="#2dd4bf", accent2="#f5c518", sq="#21262d"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328",
                  muted="#59636e", accent="#0f766e", accent2="#b45309", sq="#eaeef2"),
}
FONT = "ui-monospace,Menlo,Consolas,monospace"

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

def shell(w, h, t, body, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<style>
text{{font-family:{FONT};white-space:pre}}
@keyframes pop{{0%{{opacity:0;transform:scale(.2)}}60%{{opacity:1;transform:scale(1.15)}}100%{{opacity:1;transform:scale(1)}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}
.sq{{transform-origin:center;transform-box:fill-box;animation:pop .5s both}}
.fd{{animation:fade 1s both}}
.rs{{animation:rise .7s both}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
{extra_css}
</style>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="{t['border']}"/>
{body}
</svg>'''

def deco_squares(t, x0, y0, cols, rows, cell=16, gap=5):
    out = []
    for r in range(rows):
        for c in range(cols):
            d = (r * cols + c) * 0.03
            fill = t["accent"] if random.random() < 0.22 else (t["accent2"] if random.random() < 0.08 else t["sq"])
            out.append(f'<rect class="sq" style="animation-delay:{d:.2f}s" x="{x0+c*(cell+gap)}" y="{y0+r*(cell+gap)}" width="{cell}" height="{cell}" rx="4" fill="{fill}"/>')
    return "".join(out)

def portrait_grid(t, x0, y0, cols=34, rows=34, cell=9, gap=2):
    img = Image.open(os.path.join(ROOT, "assets", "photo.jpg")).convert("L").resize((cols, rows))
    px = img.load(); out = []
    for r in range(rows):
        for c in range(cols):
            v = px[c, r] / 255.0
            if v < 0.12: continue
            fill = t["accent"] if v > 0.62 else (t["accent2"] if v > 0.42 else t["muted"])
            op = 0.35 + 0.65 * v
            d = c * 0.02 + r * 0.008
            out.append(f'<rect class="sq" style="animation-delay:{d:.2f}s" x="{x0+c*(cell+gap)}" y="{y0+r*(cell+gap)}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}" opacity="{op:.2f}"/>')
    return "".join(out)

def header(t):
    body = portrait_grid(t, 48, 26)
    body += f'''
<text class="rs" x="470" y="118" font-size="56" font-weight="bold" fill="{t['text']}">HISHAM RAMADAN</text>
<text class="rs" style="animation-delay:.25s" x="472" y="168" font-size="25" fill="{t['accent']}">I put every name in its true place.</text>
<text class="fd" style="animation-delay:.6s" x="472" y="222" font-size="20" fill="{t['muted']}">Digital content &amp; marketing since 2007</text>
<text class="fd" style="animation-delay:.8s" x="472" y="254" font-size="20" fill="{t['muted']}">Executive Director of Marketing &amp; Media — Technovation</text>
<text class="fd" style="animation-delay:1s" x="472" y="286" font-size="20" fill="{t['muted']}">Digital Content Manager — Dr. Mohamed El-Guindy</text>
<text class="fd" style="animation-delay:1.1s" x="472" y="318" font-size="20" fill="{t['muted']}">Al-Qahira wal Nas TV — 3.8M followers page</text>
<text class="fd" style="animation-delay:1.2s" x="472" y="368" font-size="19" fill="{t['accent2']}">19+ years · 5,000+ campaigns · 11 free books</text>'''
    return shell(1280, 420, t, body)

def about(t):
    rows = [
        ("2026", "Executive Director of Marketing & Media at Technovation"),
        ("2007", "Digital Content Manager for Dr. Mohamed El-Guindy — Code Breaker"),
        ("TV", "Al-Qahira wal Nas (القاهرة والناس) — 3.8M followers page"),
        ("TV", "Gernas TV (قناة قرناس) — manager: site, ads, content"),
        ("2013", "Egypt Ministry of Youth & Sports — head of follow-up dept"),
        ("2010", "Web developer at Infomedia (2010-2020)"),
        ("19+ yrs", "Advertising, content analysis & strategy — 5,000+ campaigns"),
        ("author", "11 free books (CC BY 4.0) — depth first, evergreen"),
        ("code", "Professional in ALL web programming languages"),
        ("teams", "Complete Egyptian & Arab teams — highest results, fairest cost"),
    ]
    body = f'<text x="48" y="58" font-size="24" fill="{t["accent"]}">$ git log --oneline hisham-ramadan</text>'
    for i, (k, v) in enumerate(rows):
        y = 108 + i * 38
        body += f'<circle class="sq" style="animation-delay:{i*0.15:.2f}s" cx="62" cy="{y-7}" r="7" fill="{t["accent2"]}"/>'
        body += f'<text class="rs" style="animation-delay:{i*0.15:.2f}s" x="92" y="{y}" font-size="21" fill="{t["accent"]}">{esc(k)}</text>'
        body += f'<text class="rs" style="animation-delay:{i*0.15+0.1:.2f}s" x="250" y="{y}" font-size="21" fill="{t["text"]}">{esc(v)}</text>'
    return shell(1280, 512, t, body)

def stack(t):
    items = ["HTML5", "CSS3", "JavaScript", "TypeScript", "PHP", "Python",
             "MySQL", "Node.js", "React", "Vue.js", "Laravel", "WordPress",
             "WooCommerce", "Shopify", "Salla", "SEO / Ads"]
    body = f'<text x="48" y="58" font-size="26" font-weight="bold" fill="{t["text"]}">Stack &amp; craft</text>'
    for i, name in enumerate(items):
        c, r = i % 4, i // 4
        x, y = 48 + c * 302, 88 + r * 76
        body += f'<g class="rs" style="animation-delay:{i*0.08:.2f}s"><rect x="{x}" y="{y}" width="282" height="58" rx="12" fill="{t["panel"]}" stroke="{t["border"]}"/>'
        body += f'<rect x="{x+18}" y="{y+19}" width="20" height="20" rx="5" fill="{t["accent"]}"/>'
        body += f'<text x="{x+54}" y="{y+37}" font-size="21" fill="{t["text"]}">{esc(name)}</text></g>'
    return shell(1280, 416, t, body)

def stats(t):
    data = [("19+", "years"), ("5,000+", "campaigns"), ("11", "free books"), ("3.8M", "TV page followers")]
    body = f'<text x="48" y="58" font-size="26" font-weight="bold" fill="{t["text"]}">Numbers that took decades</text>'
    for i, (n, label) in enumerate(data):
        x = 48 + i * 302
        body += f'<g class="rs" style="animation-delay:{i*0.15:.2f}s"><rect x="{x}" y="92" width="282" height="150" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>'
        body += f'<text x="{x+28}" y="168" font-size="52" font-weight="bold" fill="{t["accent"]}">{n}</text>'
        body += f'<text x="{x+28}" y="210" font-size="21" fill="{t["muted"]}">{label}</text></g>'
    body += deco_squares(t, 48, 272, 58, 2)
    return shell(1280, 330, t, body)

def project(t, title, desc, lang):
    body = f'''
<rect x="24" y="24" width="20" height="20" rx="5" fill="{t['accent2']}"/>
<text class="rs" x="60" y="58" font-size="27" font-weight="bold" fill="{t['text']}">{esc(title)}</text>
<text class="fd" style="animation-delay:.3s" x="60" y="104" font-size="19" fill="{t['muted']}">{esc(desc)}</text>
<text class="fd" style="animation-delay:.5s" x="60" y="152" font-size="18" fill="{t['accent']}">{esc(lang)}</text>'''
    return shell(630, 190, t, body)

def link(t, label):
    body = f'''
<rect class="sq" x="26" y="42" width="22" height="22" rx="6" fill="{t['accent']}"/>
<text class="rs" x="64" y="66" font-size="23" font-weight="bold" fill="{t['text']}">{esc(label)}</text>'''
    return shell(300, 110, t, body)

def footer(t):
    body = deco_squares(t, 48, 30, 58, 2)
    body += f'<text class="fd" style="animation-delay:.8s" x="48" y="122" font-size="22" fill="{t["muted"]}">$ git push origin main — everything up-to-date. Work that lasts.</text>'
    return shell(1280, 150, t, body)

PROJECTS = [
    ("how-to", "Everyday guides, Arabic + English, deep not thin", "HTML · 219 guides and growing"),
    ("misho-mart-pro", "Free Arabic WooCommerce theme, RTL first", "PHP · WordPress"),
    ("arabic-viral-script-skill", "Agent skill for Arabic viral short scripts", "Skill · MIT"),
    ("free-arabic-website-templates", "10 free RTL website templates", "HTML · CSS · JS"),
]
LINKS = [("brand", "Brand site"), ("books", "Free books"), ("wordpress", "WordPress"), ("elguindy", "Dr. El-Guindy")]

def picture(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="profile/cards/{name}-light.svg">'
            f'<img alt="{alt}" src="profile/cards/{name}-dark.svg" width="{width}"></picture>')

def main():
    for theme, t in THEMES.items():
        cards = {"header": header(t), "about": about(t), "stack": stack(t),
                 "stats": stats(t), "footer": footer(t)}
        for i, (title, desc, lang) in enumerate(PROJECTS, 1):
            cards[f"project-{i}"] = project(t, title, desc, lang)
        for key, label in LINKS:
            cards[f"link-{key}"] = link(t, label)
        for name, svg in cards.items():
            with open(os.path.join(CARDS, f"{name}-{theme}.svg"), "w") as f:
                f.write(svg)
    readme = f'''{picture("header", "Hisham Ramadan — I put every name in its true place")}

{picture("about", "Career log since 2007")}

{picture("stack", "Stack and craft")}

{picture("stats", "19+ years, 5,000+ campaigns, 11 free books")}

## Selected work

<a href="https://github.com/hishamrmadaneg/how-to">{picture("project-1", "how-to", "49%")}</a>
<a href="https://github.com/hishamrmadaneg/misho-mart-pro">{picture("project-2", "misho-mart-pro", "49%")}</a>
<a href="https://github.com/hishamrmadaneg/arabic-viral-script-skill">{picture("project-3", "arabic-viral-script-skill", "49%")}</a>
<a href="https://github.com/hishamrmadaneg/free-arabic-website-templates">{picture("project-4", "free-arabic-website-templates", "49%")}</a>

<a href="https://hisham-6wn.pages.dev">{picture("link-brand", "Brand site", "23%")}</a>
<a href="https://books-31i.pages.dev">{picture("link-books", "Free books library", "23%")}</a>
<a href="https://hisham.heshamrabea.com">{picture("link-wordpress", "WordPress site", "23%")}</a>
<a href="https://drelguindy.com">{picture("link-elguindy", "Dr. Mohamed El-Guindy", "23%")}</a>

**Hisham Ramadan — هشام رمضان.** Digital content, marketing and web development since 2007 — 19+ years of depth-first, evergreen work. I put every name in its true place.

- **Technovation** — Marketing Manager & Executive Director of Marketing & Media (since Dec 2026).
- **Dr. Mohamed El-Guindy (Code Breaker)** — Digital Content Manager since 2007; built and run [drelguindy.com](https://drelguindy.com).
- **Al-Qahira wal Nas TV (القاهرة والناس)** — advertiser & social media manager; verified and grew its Facebook page to **3.8 million** followers.
- **Gernas TV (قناة قرناس)** — channel manager: website design, advertising and content management.
- **Egypt Ministry of Youth & Sports** — since 2013, head of the follow-up department since 2020.
- **Infomedia** — web developer 2010-2020.
- **5,000+ advertising campaigns** across Meta and Google; content analysis, content creation and planning.
- **Professional in all web programming languages** — HTML, CSS, JavaScript, TypeScript, PHP, Python, MySQL, Node.js, React, Vue, Laravel, and every CMS: WordPress, WooCommerce, Shopify, Salla. Websites, e-commerce stores, themes and platforms built end to end.
- **Author of 11 free books** (CC BY 4.0) in the [free library](https://books-31i.pages.dev).
- Builds complete specialized work teams of Egyptians and Arabs — the highest results at the fairest cost.

Contact: hisham0rmadan@gmail.com · Handle everywhere: **hishamrmadan**

{picture("footer", "Work that lasts")}
'''
    with open(os.path.join(ROOT, "..", "README.md"), "w") as f:
        f.write(readme)
    print("cards:", len(os.listdir(CARDS)))

if __name__ == "__main__":
    main()
