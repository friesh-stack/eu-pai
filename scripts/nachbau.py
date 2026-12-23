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


HT={'de':('Bericht','Neu','Bild anhalten','Bild weiterlaufen lassen','Bild',{'rz.jpg':'Rechenzentren für KI','fabrik.jpg':'Humanoide in der Fabrik','pflege.jpg':'Roboter in der Pflege','hotel.jpg':'Roboter im Hotel','medizin.jpg':'Fertigung für die Medizin','robotaxi.jpg':'Robotaxis'}),
'en':('Report','New','Pause pictures','Play pictures','Picture',{'rz.jpg':'Data centers for AI','fabrik.jpg':'Humanoids in the factory','pflege.jpg':'Robots in care','hotel.jpg':'Robots in hotels','medizin.jpg':'Manufacturing for medicine','robotaxi.jpg':'Robotaxis'}),
'da':('Artikel','Nyt','Stop billeder','Afspil billeder','Billede',{'rz.jpg':'Datacentre til AI','fabrik.jpg':'Humanoider på fabrikken','pflege.jpg':'Robotter i plejen','hotel.jpg':'Robotter på hotellet','medizin.jpg':'Produktion til medicin','robotaxi.jpg':'Robottaxier'}),
'it':('Articolo','Novità','Ferma le immagini','Riprendi le immagini','Immagine',{'rz.jpg':'Data center per l’IA','fabrik.jpg':'Umanoidi in fabbrica','pflege.jpg':'Robot nell’assistenza','hotel.jpg':'Robot in hotel','medizin.jpg':'Produzione per la medicina','robotaxi.jpg':'Robotaxi'}),
'no':('Artikkel','Nytt','Stopp bilder','Spill av bilder','Bilde',{'rz.jpg':'Datasentre for KI','fabrik.jpg':'Humanoider i fabrikken','pflege.jpg':'Roboter i omsorgen','hotel.jpg':'Roboter på hotellet','medizin.jpg':'Produksjon for medisin','robotaxi.jpg':'Robottaxier'}),
'sv':('Artikel','Nytt','Pausa bilder','Spela bilder','Bild',{'rz.jpg':'Datacenter för AI','fabrik.jpg':'Humanoider i fabriken','pflege.jpg':'Robotar i vården','hotel.jpg':'Robotar på hotellet','medizin.jpg':'Tillverkning för medicin','robotaxi.jpg':'Robottaxi'}),
'fr':('Article','Nouveau','Arrêter les images','Relancer les images','Image',{'rz.jpg':'Centres de données pour l’IA','fabrik.jpg':'Humanoïdes à l’usine','pflege.jpg':'Robots dans les soins','hotel.jpg':'Robots à l’hôtel','medizin.jpg':'Fabrication pour la médecine','robotaxi.jpg':'Robotaxis'}),
'es':('Artículo','Nuevo','Pausar imágenes','Reanudar imágenes','Imagen',{'rz.jpg':'Centros de datos para IA','fabrik.jpg':'Humanoides en la fábrica','pflege.jpg':'Robots en los cuidados','hotel.jpg':'Robots en el hotel','medizin.jpg':'Fabricación para la medicina','robotaxi.jpg':'Robotaxis'})}
HCSS='<style>.hero{position:relative}.hs{position:absolute;left:0;top:0;width:100%;overflow:hidden;pointer-events:none}.hs figure{position:absolute;inset:0;margin:0;opacity:0;transition:opacity 1.8s ease}.hs figure.an{opacity:1}.hs img{width:100%;height:100%;object-fit:cover;display:block}.hs figure.an img{animation:hz 9s ease-out forwards}@keyframes hz{from{transform:scale(1)}to{transform:scale(1.07)}}.hs .hk{position:absolute;left:0;right:0;bottom:0;padding:44px max(16px,calc(50vw - 620px)) 16px;background:linear-gradient(transparent,rgba(0,0,0,.62));color:#fff;font-weight:600;font-size:16px;text-decoration:none;pointer-events:auto;text-shadow:0 1px 3px #000}.hs .hk b{display:inline-block;background:var(--acc,#1d4ed8);padding:2px 8px;border-radius:6px;margin-right:8px;font-size:13px;text-shadow:none}.hs a.hk:hover span{text-decoration:underline}@media (max-width:700px){.hs .hk{padding-bottom:48px;font-size:15px}}.hd{position:absolute;right:max(12px,calc(50vw - 620px));bottom:12px;display:flex;gap:2px;pointer-events:auto;z-index:2}.hd button{width:28px;height:28px;border:0;background:none;padding:0;cursor:pointer;display:grid;place-items:center;color:#fff}.hd button i{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 0 3px #000}.hd button[aria-current=true] i{background:#fff;transform:scale(1.3)}.hd .hp{font-size:14px;text-shadow:0 0 3px #000}@media (prefers-reduced-motion:reduce){.hs figure{transition:none}.hs figure.an img{animation:none}}</style>'
HJS='<script>(function(){var h=document.querySelector(".hero"),w=h&&h.querySelector(".hs");if(!w)return;var b=h.querySelector(".hero>img"),f=w.querySelectorAll("figure"),d=w.querySelectorAll(".hd [data-i]"),p=w.querySelector(".hp"),n=f.length,i=0,t,lauf=!matchMedia("(prefers-reduced-motion:reduce)").matches;function hh(){w.style.height=b.offsetHeight+"px"}hh();addEventListener("resize",hh);b.addEventListener("load",hh);function zeig(k){f[i].classList.remove("an");d[i].setAttribute("aria-current","false");i=(k+n)%n;f[i].classList.add("an");d[i].setAttribute("aria-current","true");var g=f[i].querySelector("img[data-src]");if(g){g.src=g.dataset.src;g.removeAttribute("data-src")}var m=f[(i+1)%n].querySelector("img[data-src]");if(m){m.src=m.dataset.src;m.removeAttribute("data-src")}}function los(){clearInterval(t);if(lauf)t=setInterval(function(){zeig(i+1)},7000)}d.forEach(function(x){x.onclick=function(){zeig(+x.dataset.i);los()}});p.onclick=function(){lauf=!lauf;p.textContent=lauf?"❚❚":"▶";p.setAttribute("aria-label",lauf?p.dataset.a:p.dataset.b);los()};f[0].style.transition="none";zeig(Math.floor(Math.random()*n));setTimeout(function(){f.forEach(function(x){x.style.transition=""})},50);if(!lauf){p.textContent="▶";p.setAttribute("aria-label",p.dataset.b)}los()})()</script>'
def held(s, f, sp):
    s = re.sub(r"<!--hs-->.*?<!--/hs-->", "", s, flags=re.S)
    m = re.search(r'<div class="hero"><img src="([^"]*?)bilder/([^"]+)"[^>]*>', s)
    if not m:
        return s
    pre, erst = m[1], m[2]
    L = HT.get(sp, HT["en"])
    ordner = os.path.dirname(f)
    da = lambda b: os.path.exists(os.path.normpath(os.path.join(ordner, pre + "bilder/" + b)))
    sl, ges = [], {erst}
    for h, b, t in re.findall(r'<a data-feld="[^"]*" href="([^"]+)"><img src="[^"]*bilder/([^"]+)"[^>]*><div><h3>(.*?)</h3>', s):
        if b in ges or b.startswith(("p_", "real_", "igus")) or not da(b):
            continue
        ges.add(b); sl.append((b, h, t))
        if len(sl) == 4:
            break
    for b, t in L[5].items():
        if b not in ges and da(b) and len(sl) < 8:
            ges.add(b); sl.append((b, "", t))
    if not sl:
        return s
    fig = '<figure class="an"></figure>'
    for b, h, t in sl:
        k = f'<a class="hk" href="{h}"><b>{L[1] if len(sl)>0 and (b,h,t) in sl[:2] else L[0]}</b><span>{t}</span></a>' if h else f'<span class="hk"><span>{t}</span></span>'
        fig += f'<figure aria-hidden="true"><img data-src="{pre}bilder/{b}" alt="">{k}</figure>'
    dots = "".join(f'<button type="button" data-i="{j}" aria-label="{L[4]} {j+1}" aria-current="{str(j==0).lower()}"><i></i></button>' for j in range(len(sl) + 1))
    blk = f'<!--hs--><div class="hs">{fig}<div class="hd">{dots}<button type="button" class="hp" data-a="{L[2]}" data-b="{L[3]}" aria-label="{L[2]}">❚❚</button></div></div>{HCSS}{HJS}<!--/hs-->'
    return s[: m.end()] + blk + s[m.end():]



def suche():
    """Symbol, strukturierte Daten und hreflang für Google und KI-Suchen (scripts/suche.py)"""
    from suche import ergaenzen
    dom = open(os.path.join(B, "CNAME")).read().strip()
    G = [("de", "d-pai.de"), ("de-AT", "at-pai.at"), ("en-US", "usa-pai.com"), ("en-GB", "uk-pai.com"), ("da", "dk-pai.dk"), ("it", "it-pai.com"), ("nb", "no-pai.com"), ("sv", "se-pai.com"), ("en", "eu-pai.eu"), ("x-default", "eu-pai.eu")]
    ergaenzen(B, dom, dom, thema="Python, AI and robotics" if dom == "us-pyai.com" else "Physical AI, robotics", geschwister={"": [(a, f"https://{b}/") for a, b in G]} if dom in dict((b, a) for a, b in G) else None)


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
        s = held(s, f, k[1] if k else "en")
        s = re.sub(r'<style id="(?:fu|ko|an)">.*?</style>(<script>addEventListener\("DOMContentLoaded",function\(\)\{var f=document.querySelectorAll\("\[data-an\]"\).*?</script>)?', "", s, flags=re.S).replace('<script defer src="/zaehler.js"></script>', "")
        z = (ANIM if "data-an" in s else "") + (KCSS if 'class="hm"' in s else "") + (CSS if "<footer" in s else "") + ("" if os.path.basename(f) == "zahlen.html" else '<script defer src="/zaehler.js"></script>')
        s = s.replace("</head>", z + "</head>", 1)
        if s != a:
            open(f, "w", encoding="utf-8").write(s)
            n += 1
    print("nachbau:", n, "Seiten")
    suche()


if __name__ == "__main__":
    main()
