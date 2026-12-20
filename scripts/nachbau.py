"""Letzter Schritt nach jedem Bau: Schriftzug und Startknopf im Kopf, geordneter Abspann und anonymer Zaehler auf allen Seiten. Kann beliebig oft laufen."""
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


KCSS = ('<style id="ko">header .logo small,header.kopf a small{display:block;font:500 13px/1.3 Inter,sans-serif;color:#fff!important}header .logo img.fl,header.kopf img.fl{display:inline-block;width:24px;height:16px;border-radius:3px;margin-left:8px;vertical-align:2px}'
        'header.top .logo{display:block!important;line-height:1.05!important;padding:5px 0}header.kopf{display:flex;align-items:center;gap:12px;justify-content:flex-start!important}header.kopf>a:first-child{line-height:1.05;margin-right:auto}'
        'header a.hm .hw{color:inherit!important}header a.hm{display:inline-flex!important;align-items:center;gap:7px;flex:none;min-height:44px!important;padding:0 15px;border-radius:22px;background:#fff;color:#1148d6!important;font:700 15px Inter,sans-serif!important;text-decoration:none}header a.hm svg{width:18px;height:18px;flex:none}header a.hm:hover{background:#dfe9ff}'
        'header.top:has(.menu) a.hm{margin-left:auto}header a.hm~.spr{margin-left:10px!important}.brk{display:none}@media(max-width:760px){header a.hm:has(~.spr) .hw,header.kopf:has(select) .hw{display:none}header.top .brk{display:block;flex:0 0 100%;height:0;margin-top:-6px}header a.hm{padding:0 12px}}@media(max-width:420px){header .logo small,header.kopf a small{font-size:12px}}</style>')
HAUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/></svg>'
STARTW = {"de": "Start", "en": "Home", "da": "Forside", "it": "Home", "no": "Hjem", "nb": "Hjem", "sv": "Hem", "fr": "Accueil", "es": "Inicio"}


def kopf(s, f, sp):
    """Unterseiten: unter der Adresse steht dieselbe Zeile wie auf der Hauptseite, daneben ein Knopf zurueck zum Start."""
    rel = os.path.relpath(f, B).split(os.sep)
    wurzel = rel[0] if len(rel) > 1 and len(rel[0]) == 2 else ""
    start = os.path.join(B, wurzel, "index.html")
    h = re.search(r"<header.*?</header>", s, re.S)
    if not h or os.path.abspath(f) == os.path.abspath(start) or rel[-1] == "zahlen.html":
        return s
    haupt = re.search(r'<a class="logo".*?</a>', open(start, encoding="utf-8").read(), re.S)[0]
    zeile = re.search(r"<small>.*?</small>", haupt, re.S)[0]
    fl = re.search(r'<img class="fl" src="([^"]*)"', haupt)
    hoch = "../" * (len(rel) - 1 - bool(wurzel)) or "./"
    k = h[0]
    k = re.sub(r'<a class="hm".*?</a>(<i class="brk"></i>)?', "", k, flags=re.S)
    m = re.search(r'<a (class="logo" )?href="[^"]*">.*?</a>', k, re.S)
    innen = re.sub(r"<small>.*?</small>|<img[^>]*>", "", m[0][:-4], flags=re.S)
    if fl:
        innen += f'<img class="fl" src="{fl[1] if hoch == "./" or fl[1].startswith("/") else hoch + fl[1]}" alt="">'
    menue = 'class="menu"' in k
    knopf = f'<a class="hm" href="{hoch}" aria-label="{STARTW.get(sp, "Home")}">{HAUS}<span class="hw">{STARTW.get(sp, "Home")}</span></a>' + ("" if menue or "<nav" not in k else '<i class="brk"></i>')
    k = k.replace(m[0], innen + zeile + "</a>" + knopf, 1)
    k = re.sub(r'(<div class="menu"[^>]*>)<a href="[^"]*#[^"]*">' + STARTW.get(sp, "Home") + "</a>", r"\1", k)
    return s.replace(h[0], k, 1)


FORSCH = {"de": "Forschung", "en": "Research", "da": "Forskning", "it": "Ricerca", "no": "Forskning", "nb": "Forskning", "sv": "Forskning", "fr": "Recherche", "es": "Investigación"}


def forschung(s, f, sp):
    """Kartenebene Forschung: Skript einbinden und Farbe ergaenzen, wenn forschung.js daneben liegt."""
    if '<script src="daten.js"></script>' not in s or not os.path.exists(os.path.join(os.path.dirname(f), "forschung.js")):
        return s
    if '<script src="forschung.js">' not in s:
        s = s.replace('<script src="daten.js"></script>', '<script src="daten.js"></script><script src="forschung.js"></script>', 1)
    w = FORSCH.get(sp, "Research")
    return re.sub(r"const FARB=\{(.*?)\}", lambda m: m[0] if w in m[1] else "const FARB={" + m[1] + ',"' + w + '":\'#d63384\'}', s, count=1)

ANIM = ('<style id="an">@media (prefers-reduced-motion:no-preference){'
  '[data-an] .an-lage{opacity:0;transform:translateY(10px)}[data-an].an-an .an-lage{animation:anL .9s ease forwards;animation-delay:calc(.3s + var(--i)*380ms)}'
  '[data-an] .an-bar{transform:scaleX(0);transform-origin:left}[data-an].an-an .an-bar{transition:transform 3.2s cubic-bezier(.25,.6,.3,1);transition-delay:calc(.4s + var(--i)*900ms);transform:scaleX(1)}'
  '[data-an] .an-zelle{opacity:0;transform:scale(.6)}[data-an].an-an .an-zelle{animation:anZ .8s ease forwards;animation-delay:calc(.4s + var(--i)*200ms)}'
  '[data-an] .an-linie{stroke-dasharray:1;stroke-dashoffset:1}[data-an].an-an .an-linie{transition:stroke-dashoffset 7s ease-in-out;transition-delay:calc(.5s + var(--i)*2.5s);stroke-dashoffset:0}'
  '.an-puls{animation:anPu 3s ease-in-out infinite}.an-puls2{animation:anBl 2.4s steps(2) infinite}'
  '.an-fluss i,.an-hoch i{animation-duration:3.2s;animation-timing-function:linear;animation-iteration-count:infinite;animation-delay:calc(var(--i)*-1.07s)}'
  '.an-fluss.hin i{animation-name:anR}.an-fluss.zur i{animation-name:anLi}.an-hoch i{animation-name:anH}'
  '@keyframes anL{to{opacity:1;transform:none}}@keyframes anZ{to{opacity:1;transform:none}}'
  '@keyframes anR{from{left:0;opacity:0}15%{opacity:1}85%{opacity:1}to{left:38px;opacity:0}}@keyframes anLi{from{left:38px;opacity:0}15%{opacity:1}85%{opacity:1}to{left:0;opacity:0}}'
  '@keyframes anH{from{bottom:0;opacity:0}15%{opacity:1}85%{opacity:1}to{bottom:150px;opacity:0}}'
  '@keyframes anPu{0%,100%{box-shadow:0 0 0 0 rgba(31,94,255,.45)}50%{box-shadow:0 0 0 9px rgba(31,94,255,0)}}@keyframes anBl{50%{opacity:.35}}}'
  '.an-fluss{position:relative;width:44px;height:10px}.an-hoch{position:relative;width:10px;height:170px}.an-fluss i,.an-hoch i{position:absolute;width:7px;height:7px;border-radius:50%;background:var(--acc)}.an-fluss i{top:1px;left:18px}.an-hoch i{left:1px;bottom:80px}'
  '</style><script>addEventListener("DOMContentLoaded",function(){var f=document.querySelectorAll("[data-an]");if(!("IntersectionObserver"in window)){f.forEach(function(e){e.classList.add("an-an")});return}'
  'var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting&&e.intersectionRatio>=.5){e.target.classList.add("an-an")}else if(e.intersectionRatio==0){e.target.classList.remove("an-an")}})},{threshold:[0,.5]});f.forEach(function(e){o.observe(e)})})</script>')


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
        s = kopf(s, f, k[1] if k else "en")
        s = forschung(s, f, k[1] if k else "en")
        s = re.sub(r'<style id="(?:fu|ko|an)">.*?</style>(<script>addEventListener\("DOMContentLoaded",function\(\)\{var f=document.querySelectorAll\("\[data-an\]"\).*?</script>)?', "", s, flags=re.S).replace('<script defer src="/zaehler.js"></script>', "")
        z = (ANIM if "data-an" in s else "") + (KCSS if 'class="hm"' in s else "") + (CSS if "<footer" in s else "") + ("" if os.path.basename(f) == "zahlen.html" else '<script defer src="/zaehler.js"></script>')
        s = s.replace("</head>", z + "</head>", 1)
        if s != a:
            open(f, "w", encoding="utf-8").write(s)
            n += 1
    print("nachbau:", n, "Seiten")


if __name__ == "__main__":
    main()
