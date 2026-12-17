#!/usr/bin/env python3
"""Uebersetzt texte/quelle.json ({sprache: [englische Texte]}) nach texte/<sprache>.json. Nutzt Regeln und KI-Zugang aus sprachen.py."""
import json, os
from concurrent.futures import ThreadPoolExecutor
import sprachen as S
P = os.path.join(S.B, "texte")
S.HINT.update({"Robots": "menu item: robot profiles", "Yes, in demonstrations": "answer to: does the robot walk?", "Walks": "table label: can the robot walk", "Rules": "category: laws and regulation", "Availability": "table label: where it can be bought", "Illustration": "image label: symbolic picture, not the real robot",
               "At a glance": "heading above a fact table", "Robot dogs": "category: four-legged robots", "Data": "table label: where personal data is stored", "Last updated": "followed by a date", "Source": "label before a link to the source", "Tell us": "link to the contact page"})


def main():
    Q = json.load(open(os.path.join(P, "quelle.json"), encoding="utf-8"))
    for k, L in Q.items():
        f = os.path.join(P, k + ".json")
        W = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        for gr in (4000, 1500, 300):
            pak, a, n = [], [], 0
            for x in (x for x in L if x not in W):
                if a and (n + len(x) > gr or len(a) >= 40):
                    pak.append(a)
                    a, n = [], 0
                a.append(x)
                n += len(x)
            if a:
                pak.append(a)
            with ThreadPoolExecutor(4) as ex:
                for o in ex.map(lambda p: S.paket(k, p), pak):
                    for s, z in o.items():
                        if S.zahl(s) != S.zahl(z):
                            print(k, "Zahlen pruefen:", s[:90], "=>", z[:90])
                        W[s] = z
        json.dump(W, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(k, len(W), "fehlt", sum(x not in W for x in L))


main()
