#!/usr/bin/env python3
"""Baut die Sprachfassungen der Seite aus der englischen Vorlage.
  python scripts/sprachen.py uebersetzen   fehlende Texte ueber den KI-Proxy uebersetzen -> i18n/<sprache>.json
  python scripts/sprachen.py bauen         fr/ it/ es/ da/ sv/ no/ erzeugen
Schon uebersetzte Texte bleiben, Korrekturen von Hand in i18n/*.json also auch. Braucht node zum Lesen von daten.js."""
import html, json, os, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROXY = "https://blue-lagune-proxy.friesh.workers.dev"
MODELLE = ["claude-sonnet-5-5", "claude-sonnet-4-6"]
SPR = {"fr": ("French", "fr-FR", "fr", "Français"), "it": ("Italian", "it-IT", "it", "Italiano"), "es": ("Spanish (Spain)", "es-ES", "es", "Español"),
       "da": ("Danish", "da-DK", "da", "Dansk"), "sv": ("Swedish", "sv-SE", "sv", "Svenska"), "no": ("Norwegian Bokmål", "nb-NO", "nb", "Norsk")}
WAHL = [("", "English"), ("de/", "Deutsch")] + [(k + "/", v[3]) for k, v in SPR.items()]
MON = {"fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.", "it": "gen feb mar apr mag giu lug ago set ott nov dic", "es": "ene feb mar abr may jun jul ago sept oct nov dic",
       "da": "jan. feb. mar. apr. maj jun. jul. aug. sep. okt. nov. dec.", "sv": "jan. feb. mars apr. maj juni juli aug. sep. okt. nov. dec.", "no": "jan. feb. mars apr. mai juni juli aug. sep. okt. nov. des."}
EM = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
INL = {"a", "b", "i", "em", "strong", "small", "br", "span", "u", "sup"}
VOID = {"br", "img", "input", "meta", "link", "hr", "source"}
HINT = {"All": "filter button: show everything", "Works": "heading above a list of things that work well with a device", "Does not work": "heading above a list of weaknesses of a device",
        "Home": "menu item: start page", "Makers": "map category: robot manufacturers", "Deployments": "map category and menu item: places where robots are already in use", "Driving": "category: self-driving vehicles",
        "Shops": "map category: stores", "Ad": "small label: advertisement", "Insights": "menu item: opinions, research, people, videos", "Trade": "news topic: trade policy, export, tariffs", "Devices": "menu item: robots you can buy",
        "Confident": "heading: optimistic opinions", "World": "map region", "Gulf": "map region: Gulf states", "planned": "status of a project (neutral form)", "driverless": "status: vehicle runs without any driver",
        "place": "noun: location on the map", "places": "noun plural: locations on the map", "story": "noun: news item", "stories": "noun plural: news items", "Tariffs": "menu item: customs duties",
        "Read the news": "button that jumps to the news section", "Garden": "product category: robots for the garden, such as lawn mowers", "Robot mower": "robotic lawn mower", "Companions": "category: robot pets and social robots", "Two-armed": "category: robots with two arms on wheels", "Companies": "menu item: list of companies", "Future": "menu item"}
BUCH = re.compile(r"[^\W\d_]{2}")
DOM = re.compile(r"[\w.-]+\.(?:eu|de|at|com|io|net|org|ai)(?:/\S*)?")


def egal(x):
    return not BUCH.search(x) or bool(DOM.fullmatch(x)) or x.startswith("http") or "@" in x and " " not in x or "Dünenwald" in x or x in ("eu-", "pai", ".eu")


# ---------- HTML ----------
def baum(h):
    wurzel = ["", "", [], ""]
    st = [wurzel]
    for t in re.findall(r"<!--.*?-->|<!DOCTYPE[^>]*>|<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<[^>]+>|[^<]+", h, re.S):
        if t[0] != "<" or t.startswith(("<!", "<script", "<style", "<svg")):
            st[-1][2].append(t)
        elif t.startswith("</"):
            n = t[2:-1].strip()
            while len(st) > 1:
                k = st.pop()
                if k[1] == n:
                    k[3] = t
                    break
        else:
            n = re.match(r"<([\w-]+)", t)[1]
            k = [t, n, [], ""]
            st[-1][2].append(k)
            if n not in VOID:
                st.append(k)
    return wurzel


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tag(t, T):
    def f(m):
        x = html.unescape(m[2])
        return m[0] if egal(x) else m[1] + esc(T(x)).replace('"', "&quot;") + '"'
    if t.startswith("<meta"):
        return re.sub(r'(content=")([^"]*)"', f, t) if re.search(r'"(description|og:title|og:description)"', t) else t
    return re.sub(r'((?:alt|placeholder|aria-label|data-l)=")([^"]+)"', f, t)


def nur_inline(k):
    return all(isinstance(c, str) or (c[1] in INL and nur_inline(c)) for c in k[2])


def txt(c):
    return isinstance(c, str) and not c.startswith("<")


def bau(k, T):
    auf = tag(k[0], T) if k[0] else ""
    if 'class="logo"' not in k[0] and any(txt(c) and BUCH.search(html.unescape(c)) for c in k[2]) and nur_inline(k) and any(not isinstance(c, str) for c in k[2]):
        tags = []

        def flach(q):
            o = ""
            for c in q[2]:
                if isinstance(c, str):
                    o += html.unescape(c)
                    continue
                n = len(tags)
                tags.append((tag(c[0], T), c[3]))
                o += f"<{n}/>" if c[1] in VOID else f"<{n}>{flach(c)}</{n}>"
            return o
        s = flach(k)
        r = s.strip()
        if not egal(r):
            inner = ""
            for p in re.split(r"(</?\d+/?>)", T(r)):
                m = re.fullmatch(r"<(/?)(\d+)/?>", p)
                inner += tags[int(m[2])][1 if m[1] else 0] if m else esc(p)
            return auf + s[:len(s) - len(s.lstrip())] + inner + s[len(s.rstrip()):] + k[3]
    o = auf
    for c in k[2]:
        if not isinstance(c, str):
            o += bau(c, T)
        elif c.startswith("<") or egal(html.unescape(c).strip()):
            o += c
        else:
            u = html.unescape(c)
            o += u[:len(u) - len(u.lstrip())] + esc(T(u.strip())) + u[len(u.rstrip()):]
    return o + k[3]


# ---------- Skript in index.html ----------
Q = ["All", "All countries", "Data centres", "Deployments", "Shops", "Driving", "World", "Today", "This week", "driverless", "planned", "in operation", "Computer-generated", "Go to maker", "More on Wikipedia", "Read the paper",
     "No entry here yet.", "The map could not be loaded. The list below still works.", "No story matches. Change the filter or clear the search.", "Robot vacuum", "Robot mower", "Robotaxi", "Copied", "Please select it by hand",
     " place", " places", " story", " stories", "Read the original at ", "Read in brief", "Photos at the maker", "Written with the help of AI from the linked source.", "Summary written by AI from the linked article, not checked by us.", "Europe", "Germany", "Austria", "Denmark", "Italy", "Norway", "United Kingdom", "Sweden"]
STAND = "Collected fresh every morning, last on ${X}. Headlines are unchecked, links lead to the original."
AUTO = "Collected automatically from news media, unchecked. Last update: ${X}."
V = [(">Works<", "Works"), (">Does not work<", "Does not work"), ("Sources: ${", "Sources:"), ("Source: ${ext", "Source:"), (">Read the report<", "Read the report"), (">Read more<", "Read more"), ("<p>No device matches this selection.</p>", "No device matches this selection."),
     ("including ${eur(z)} duty and ${eur(s)} import VAT (${m}%)",) * 2, ("<small>Ad</small>", "Ad"), ("<p>No company found.</p>", "No company found."), (">All countries<", "All countries"),
     ("\\nIn use: ${", "In use:"), ("· buy again: ${", "buy again:"), ("\\n\\nWorks: ${", "Works:"), ("\\n\\nDoes not work: ${", "Does not work:"), ("Purchase not verified", "Purchase not verified"),
     (">Send again<", "Send again"), (">Copy text<", "Copy text"), (">Delete<", "Delete")]


def js(x):
    return x.replace("\\", "\\\\").replace("`", "\\`")


def skript(s, T, loc, kurz):
    for alt_, text, zeit in (
        ("'Collected fresh every morning, last on '+%s+'. Headlines are unchecked, links lead to the original.'", STAND, "b.toLocaleString('en-GB',{dateStyle:'long',timeStyle:'short'})"),
        ("'Collected automatically from English-language media, unchecked. Last update: '+%s+'.'", AUTO, "new Date(j.aktualisiert).toLocaleString('en-GB',{dateStyle:'long',timeStyle:'short'})")):
        assert alt_ % zeit in s, text
        a, z = T(text).split("${X}")
        s = s.replace(alt_ % zeit, "`" + js(a) + "${" + zeit + "}" + js(z) + "`")
    for roh, t in V:
        assert roh in s, roh
        s = s.replace(roh, roh.replace(t, js(T(t)), 1))
    for x in Q + re.findall(r"'(Now tap send[^']+|Report [^' ]+: )'", s):
        assert f"'{x}'" in s, x
        s = s.replace(f"'{x}'", json.dumps(x[:len(x) - len(x.lstrip())] + T(x.strip()) + x[len(x.rstrip()):], ensure_ascii=False))
    for x in ("Makers", "Deployments", "Shops", "Driving"):
        s = re.sub(r"([{,])" + x + ":'#", lambda m: m[1] + json.dumps(T(x), ensure_ascii=False) + ":'#", s)
    s = re.sub(r"([{,])([A-Z]\w+):\[\[", lambda m: m[1] + json.dumps(T(m[2]), ensure_ascii=False) + ":[[", s)
    s = s.replace("REG.World", "REG[" + json.dumps(T("World"), ensure_ascii=False) + "]")
    s = s.replace("(?:[A-Za-zäöüß)]{3,}|\\d{4})[.](?= |$)/", "(?:[\\p{L})]{3,}|\\d{4})[.](?= |$)/u")
    return s.replace("'en-GB'", f"'{loc}'").replace("'en-IE'", f"'{loc}'").replace("toLocaleString('en')", f"toLocaleString('{loc}')").replace("fetch('news.json')", f"fetch('../news-{kurz}.json')")


# ---------- Daten ----------
def daten():
    c = "const v=require('vm'),f=require('fs'),c={};v.createContext(c);v.runInContext(f.readFileSync(process.argv[1],'utf8')+';D0={KARTE,GERAETE,NEWS,LAENDER,FIRMEN,MEINUNG,KOEPFE,FORSCHUNG,VIDEOS}',c);console.log(JSON.stringify(c.D0))"
    return json.loads(subprocess.run(["node", "-e", c, os.path.join(B, "daten.js")], capture_output=True, text=True, check=True).stdout)


def dat(D, T, kurz):
    def t(x):
        return x if not isinstance(x, str) or egal(x) else T(x)

    def tg(x):
        m = re.fullmatch(r"(\d+) (\w{3})", x)
        return x if not m or not kurz else f"{m[1]}{'.' if kurz in ('da', 'no') else ''} {MON[kurz].split()[EM.index(m[2])]}"
    return dict(
        KARTE=[{k: t(v) if k in ("e", "r", "n", "o", "t", "st", "l") else v for k, v in x.items()} for x in D["KARTE"]],
        GERAETE=[{k: ([t(y) for y in v] if k in "pm" else t(v)) if k in ("a", "r", "t", "pr", "p", "m", "v", "bl") else v for k, v in x.items()} for x in D["GERAETE"]],
        NEWS=[[tg(n[0]), t(n[1]), t(n[2]), t(n[3]), n[4], n[5], n[6] if len(n) > 6 else "", t(n[7]) if len(n) > 7 else ""] for n in D["NEWS"]],
        LAENDER=[[t(l[0]), t(l[1]), [t(p) for p in l[2]], l[3]] + l[4:] for l in D["LAENDER"]],
        FIRMEN=[[f[0], t(f[1]), t(f[2])] + f[3:] for f in D["FIRMEN"]],
        MEINUNG={t(k): [[t(o[0]), t(o[1])] + o[2:] for o in v] for k, v in D["MEINUNG"].items()},
        KOEPFE=[[k[0], t(k[1]), t(k[2])] + k[3:] for k in D["KOEPFE"]],
        FORSCHUNG=[[t(r[0]), t(r[1]), t(r[2])] + r[3:] for r in D["FORSCHUNG"]],
        VIDEOS=[[t(v[0]), t(v[1])] + v[2:] for v in D["VIDEOS"]])


# ---------- Seiten ----------
def lies(f):
    return open(os.path.join(B, f), encoding="utf-8").read()


def seite(f, T, kurz="en", loc="en-GB"):
    h = re.sub(r"<!--wahl-->.*?<!--/wahl-->", "", lies(f), flags=re.S)
    teile = re.split(r"(<script>.*?</script>)", h, flags=re.S)
    skr = [skript(x, T, loc, kurz) if "KARTE" in x else x for x in teile if x.startswith("<script>")]
    h = bau(baum("".join("<script>@@</script>" if x.startswith("<script>") else x for x in teile)), T)
    for x in skr:
        h = h.replace("<script>@@</script>", x, 1)
    return h


def texte():
    L = {}

    def T(x):
        L[x] = 1
        return x
    for f in ("index.html", "legal.html", "future.html"):
        seite(f, T)
    dat(daten(), T, "")
    return list(L)


def wahl(kurz, f):
    de = {"index.html": "", "legal.html": "rechtliches.html", "future.html": "zukunft.html"}[f]
    en = "" if f == "index.html" else f
    hier = {"en": "", "de": "de/"}.get(kurz, kurz + "/")
    hoch = "../" if hier else "./"
    o = "".join(f'<option value="{hoch}{p}{de if p == "de/" else en}"{" selected" if p == hier else ""}>{n}</option>' for p, n in WAHL)
    anker = "" if kurz == "de" else "+(/\\bde\\//.test(this.value)?'':location.hash)"
    return f'<!--wahl--><select class="spr" aria-label="Language" onchange="location.href=this.value{anker}">{o}</select><!--/wahl-->'


CSS = "<!--wahlcss--><style>.spr{width:auto;min-height:44px;padding:4px 10px;background:#fff;color:#111827;border:0;font-size:15px;font-weight:600}.top .spr{margin-left:auto}.top nav{flex-wrap:wrap;gap:0;padding-top:8px}.top .menu{margin:0 -11px;flex:1 1 100%}.kopf{display:flex;justify-content:space-between;align-items:center}</style><!--/wahlcss-->"


def kopf(h, kurz, f):
    h = re.sub(r"<!--wahl-->.*?<!--/wahl-->|<!--wahlcss-->.*?<!--/wahlcss-->", "", h, flags=re.S)
    h = re.sub(r'<a href="[^"]*" hreflang="\w+" lang="\w+">[^<]*</a>(?=</div></nav>)', "", h)
    if f == "legal.html":
        return h.replace("</a></header>", "</a>" + wahl(kurz, f) + "</header>", 1).replace("</head>", CSS + "</head>", 1)
    assert '<div class="menu"' in h
    return h.replace('<div class="menu"', wahl(kurz, f) + '<div class="menu"', 1).replace('<header class="top">', CSS + '<header class="top">', 1)


def alt(h, f):
    if f == "legal.html":
        return h
    en, de = ("", "") if f == "index.html" else (f, "zukunft.html")
    a = [("en", en), ("de", "de/" + de)] + [(v[2], k + "/" + en) for k, v in SPR.items()] + [("x-default", en)]
    h = re.sub(r'<link rel="alternate"[^>]*>', "", h)
    return re.sub(r'<link rel="canonical"[^>]*>', lambda m: m[0] + "".join(f'<link rel="alternate" hreflang="{l}" href="https://eu-pai.eu/{p}">' for l, p in a), h, count=1)


def schreib(f, s):
    p = os.path.join(B, f)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def woerter(kurz):
    p = os.path.join(B, "i18n", kurz + ".json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def bauen():
    fertig, L = [], texte()
    for kurz, (_, loc, la, _n) in SPR.items():
        W = woerter(kurz)
        fehlt = [x for x in L if x not in W]
        if len(fehlt) > 12:
            print(kurz, "unvollstaendig, fehlt:", len(fehlt))
            continue

        def T(x):
            return W.get(x, x)
        for f in ("index.html", "legal.html", "future.html"):
            h = kopf(seite(f, T, kurz, loc), kurz, f).replace('<html lang="en">', f'<html lang="{la}">', 1)
            h = re.sub(r'((?:src|href|poster)=")(bilder/|fonts/|lib/|flags/|welt\.js|finder\.js|partner\.js)', r"\1../\2", h)
            h = re.sub(r'(srcset=")([^"]*)', lambda m: m[1] + m[2].replace("bilder/", "../bilder/"), h)
            h = re.sub(r'(rel="canonical" href="https://eu-pai\.eu/|og:url" content="https://eu-pai\.eu/)', lambda m: m[1] + kurz + "/", h)
            schreib(f"{kurz}/{f}", alt(h, f))
        D = dat(daten(), T, kurz)
        schreib(f"{kurz}/daten.js", "// erzeugt von scripts/sprachen.py, nicht von Hand aendern\n" + "".join(f"const {k}={json.dumps(v, ensure_ascii=False)};\n" for k, v in D.items()))
        fertig.append(kurz)
        print(kurz, "gebaut, unuebersetzt:", fehlt)
    for f, d, l in (("index.html", "index.html", "en"), ("legal.html", "legal.html", "en"), ("future.html", "future.html", "en"),
                    ("index.html", "de/index.html", "de"), ("legal.html", "de/rechtliches.html", "de"), ("future.html", "de/zukunft.html", "de")):
        schreib(d, alt(kopf(lies(d), l, f), f))
    us = ["", "future.html", "de/", "de/zukunft.html"] + [k + "/" + x for k in fertig for x in ("", "future.html")]
    schreib("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>https://eu-pai.eu/{u}</loc></url>" for u in us) + "</urlset>\n")


# ---------- KI ----------
def ki(prompt):
    for modell in MODELLE:
        req = urllib.request.Request(PROXY, data=json.dumps({"model": modell, "max_tokens": 8000, "messages": [{"role": "user", "content": prompt}]}).encode(),
                                     headers={"Content-Type": "application/json", "Origin": "https://eu-b2r.com", "User-Agent": "pai-bot/1.0"})
        for _ in (0, 1):
            try:
                with urllib.request.urlopen(req, timeout=240) as r:
                    j = json.load(r)
                t = "".join(c.get("text", "") for c in j.get("content", []) if c.get("type") == "text")
                if t:
                    return t
                print("leer", modell, str(j)[:200])
            except Exception as ex:
                print("KI-Fehler", modell, ex)
                time.sleep(8)
    return ""


def marken(s):
    return sorted(re.findall(r"</?\d+/?>|\$\{[^}]*\}", s))


def zahl(s):
    return sorted(re.findall(r"\d+", re.sub(r"</?\d+/?>", "", s)))


def paket(kurz, P):
    ein = [{"i": i, "text": x, **({"hint": HINT[x]} if x in HINT else {})} for i, x in enumerate(P)]
    t = ki(f"Translate the English texts of a news and information website about robots and physical AI into {SPR[kurz][0]}. Readers are adults without technical training.\n"
           "Rules: write natural, idiomatic, plain sentences as a native journalist would, not word by word. Keep the meaning exact, add nothing, drop nothing, keep every number and every caveat. "
           "Use the local formats for decimals, thousands, percent, currency and dates. Keep names of companies, products, people, streets and publications; use the usual local names of cities and countries. "
           "Tags such as <0>…</0> or <1/> and placeholders such as ${X} must all stay, around the matching words. Short items are interface labels: keep them short, start with a capital letter only if the source does. "
           "Texts that are only proper names stay unchanged. Address readers as usual for news sites in that language (French: vous). Do not use dashes as a stylistic device.\n"
           'Answer ONLY with a JSON array [{"i":0,"t":"…"}, …] with every item.\n\n' + json.dumps(ein, ensure_ascii=False))
    out = {}
    try:
        for x in json.loads(re.search(r"\[.*\]", t, re.S)[0]):
            s, z = P[x["i"]], x["t"].strip()
            if z and marken(z) == marken(s):
                out[s] = z
            else:
                print(kurz, "Marken:", s[:70], "=>", z[:70])
    except Exception as ex:
        print(kurz, "Antwort unlesbar", ex, t[:80])
    return out


def uebersetzen():
    L = texte()
    print("Texte", len(L), "Zeichen", sum(map(len, L)))
    W = {k: woerter(k) for k in SPR}
    for runde, gr in enumerate((3200, 1200, 300)):
        job = []
        for k in SPR:
            a, n = [], 0
            for x in L:
                if x in W[k]:
                    continue
                if a and (n + len(x) > gr or len(a) >= 45):
                    job.append((k, a))
                    a, n = [], 0
                a.append(x)
                n += len(x)
            if a:
                job.append((k, a))
        print("Runde", runde, "Pakete", len(job), flush=True)
        if not job:
            break
        with ThreadPoolExecutor(6) as ex:
            erg = list(ex.map(lambda j: (j[0], paket(*j)), job))
        for k, o in erg:
            W[k].update(o)
        if not any(o for _, o in erg):
            print("KI antwortet nicht, Abbruch")
            break
    for k, d in W.items():
        d = {x: d[x] for x in L if x in d}
        if d:
            schreib(f"i18n/{k}.json", json.dumps(d, ensure_ascii=False, indent=0))
        print(k, len(d), "von", len(L), "| Zahlen abweichend:", sum(zahl(a) != zahl(b) for a, b in d.items()))


if __name__ == "__main__":
    uebersetzen() if sys.argv[1] == "uebersetzen" else bauen()
