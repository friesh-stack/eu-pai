#!/usr/bin/env python3
"""Sammelt taeglich Ueberschrift, Quelle, Datum und Link je Thema (Google News RSS) und schreibt news*.json. Nur Standardbibliothek."""
import json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOERSE = re.compile(r"\b(aktie[n]?|aktien\w+|kursziel|börse|stocks?|shares?|price target|bourse|borsa|bolsa|azioni|acciones|aktier?|aksjer?|børsen|börsen|investors?|etf|nasdaq)\b", re.I)

def parse(xml, thema, grenze):
    out = []
    for e in ET.fromstring(xml).iter("item"):
        t, l, q, d = ((e.findtext(k) or "").strip() for k in ("title", "link", "source", "pubDate"))
        if q and t.endswith(" - " + q):
            t = t[:-len(q) - 3]
        try:
            d = parsedate_to_datetime(d)
        except (TypeError, ValueError):
            continue
        if t and l.startswith("http") and d >= grenze and not BOERSE.search(t + " " + q):
            out.append({"titel": re.sub(r"\s+", " ", t)[:220], "quelle": q[:80], "link": l, "datum": d.isoformat(), "thema": thema})
    return sorted(out, key=lambda m: m["datum"], reverse=True)

def main():
    c = json.load(open(os.path.join(B, "quellen.json"), encoding="utf-8"))
    jetzt = datetime.now(timezone.utc); grenze = jetzt - timedelta(days=c["max_alter_tage"])
    for a in c["ausgaben"]:
        alle, gesehen = [], set()
        for t in a["themen"]:
            q = urllib.parse.quote(f'{t["suche"]} when:{c["max_alter_tage"]}d')
            u = f"https://news.google.com/rss/search?q={q}&hl={a['hl']}&gl={a['gl']}&ceid={a['ceid']}"
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "pai-news/1.0"}), timeout=25) as r:
                    funde = parse(r.read(), t["thema"], grenze)
            except Exception as ex:
                print("!", t["thema"], ex, file=sys.stderr); continue
            n = 0; je_tag = {}
            for m in funde:
                k = re.sub(r"\W+", "", m["titel"].lower())[:80]
                tag = m["datum"][:10]
                if k in gesehen or je_tag.get(tag, 0) >= c["max_pro_tag"]:
                    continue
                gesehen.add(k); alle.append(m); n += 1; je_tag[tag] = je_tag.get(tag, 0) + 1
            print(a["datei"], t["thema"], n)
        if not alle:
            print(a["datei"], "nichts gefunden, bleibt unveraendert"); continue
        alle.sort(key=lambda m: m["datum"], reverse=True)
        json.dump({"aktualisiert": jetzt.isoformat(), "meldungen": alle}, open(os.path.join(B, a["datei"]), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
