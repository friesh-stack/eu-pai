"""Letzter Schritt nach jedem Bau: geordneter Abspann und anonymer Zaehler auf allen Seiten. Kann beliebig oft laufen."""
import glob, os, re
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Laenderseiten, Mehr von uns, Rechtliches
T = {"de": ("Länderseiten", "Mehr von uns", "Rechtliches"), "en": ("Country sites", "More from us", "Legal"), "da": ("Landesider", "Mere fra os", "Juridisk"), "it": ("Siti per paese", "Altro da noi", "Note legali"),
     "no": ("Landsider", "Mer fra oss", "Juridisk"), "nb": ("Landsider", "Mer fra oss", "Juridisk"), "sv": ("Landssidor", "Mer från oss", "Juridiskt"), "fr": ("Sites par pays", "Nos autres sites", "Mentions légales"), "es": ("Sitios por país", "Más de nosotros", "Aviso legal")}
CSS = '<style id="fu">footer.fu{display:block;background:#0b1220;color:#f2f6fb;font-size:16px;line-height:1.5}.fu .fo{margin-bottom:26px}.fu .fo p{margin:4px 0 0;color:#c3cddb}.fu .fg{display:grid;gap:28px 48px;grid-template-columns:minmax(0,2.2fr) minmax(0,1.2fr) minmax(0,.9fr)}.fu b.ft{display:block;font:700 17px Inter,sans-serif;color:#fff;padding-bottom:7px;margin-bottom:4px;border-bottom:1px solid #33405a}.fu .fg nav{display:grid;gap:0 24px;align-content:start;flex-wrap:nowrap}.fu .fl{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}.fu .fl .ft{grid-column:1/-1}.fu .fg nav a{display:block;padding:8px 0;min-height:44px;color:#fff;text-decoration:none;font-weight:600}.fu .fg nav a small{display:block;font-size:14px;font-weight:400;color:#8dbaff}.fu .fg nav a:hover,.fu .fg nav a:focus-visible{text-decoration:underline}@media(max-width:820px){.fu .fg{grid-template-columns:1fr 1fr}.fu .fl{grid-column:1/-1}}@media(max-width:480px){.fu .fl{grid-template-columns:1fr 1fr}}</style>'
LAND = ("d-pai.de", "at-pai.at", "eu-pai.eu", "uk-pai.com", "dk-pai.dk", "it-pai.com", "no-pai.com", "se-pai.com", "usa-pai.com")


def fuss(m, t):
    f = m[0]
    if 'class="end dark sm fu"' in f:
        return f
    logo = re.search(r'<span class="logo">.*?</span>', f, re.S)[0]
    satz = re.search(r"<p>.*?</p>", f, re.S)[0]
    links = re.findall(r'<a href="([^"]*)"[^>]*>(.*?)</a>', f, re.S)
    recht = "".join(f'<a href="{u}">{x}</a>' for u, x in links if "#" in u)
    land, mehr = "", ""
    for u, x in links:
        if "#" in u:
            continue
        d = re.sub(r"^https://|/.*$", "", u)
        n = x.split(", ", 1)[1] if ", " in x else x
        n = n[0].upper() + n[1:]
        e = f'<a href="{u}">{n}' + (f"<small>{d}</small>" if "github" not in d else "") + "</a>"
        if d in LAND:
            land += e
        else:
            mehr += e
    return (f'<footer class="end dark sm fu"><div class="fo">{logo}{satz}</div><div class="fg"><nav class="fl"><b class="ft">{t[0]}</b>{land}</nav>'
            f'<nav><b class="ft">{t[1]}</b>{mehr}</nav><nav><b class="ft">{t[2]}</b>{recht}</nav></div></footer>')


def main():
    n = 0
    for f in glob.glob(os.path.join(B, "**", "*.html"), recursive=True):
        if os.path.basename(f).startswith("google"):
            continue
        s = a = open(f, encoding="utf-8").read()
        if "</head>" not in s:
            continue
        k = re.search(r'<html[^>]*lang="(\w\w)', s)
        s = re.sub(r"<footer.*?</footer>", lambda m: fuss(m, T.get(k and k[1], T["en"])), s, flags=re.S)
        s = re.sub(r'<style id="fu">.*?</style>', "", s, flags=re.S).replace('<script defer src="/zaehler.js"></script>', "")
        z = (CSS if "<footer" in s else "") + ("" if os.path.basename(f) == "zahlen.html" else '<script defer src="/zaehler.js"></script>')
        s = s.replace("</head>", z + "</head>", 1)
        if s != a:
            open(f, "w", encoding="utf-8").write(s)
            n += 1
    print("nachbau:", n, "Seiten")


if __name__ == "__main__":
    main()
