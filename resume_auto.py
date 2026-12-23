"""Résumé extractif simple (sans modèle) : sélectionne les phrases les plus représentatives d'un texte."""
import re
from collections import Counter

STOP = set("""le la les un une des de du d l et ou en au aux à a ont est sont été être avait avaient dans par pour sur sous avec sans ce cet cette ces se sa son ses
leur leurs qui que quoi dont où ne pas plus moins très aussi comme mais donc or ni car il elle ils elles on nous vous je tu y lui eux the of and to in for with is are was were by on as at from that this which fig figure tableau page professeur professeurs docteur université faculté thèse mémoire doyen service médecine pharmacie chef année années cas patient patients""".split())


def phrases(texte):
    texte = re.sub(r"\s+", " ", texte)
    brut = re.split(r"(?<=[\.\!\?])\s+(?=[A-ZÉÈÀÂÎÔÛ0-9«\"])", texte)
    return [p.strip() for p in brut if 40 <= len(p.strip()) <= 450 and not re.search(r"\.{4,}|\d{3,}\s+\d{3,}", p)]


def resumer(texte, n=4, max_car=1200):
    ph = phrases(texte)
    if not ph:
        return ""
    if len(ph) <= n:
        sel = ph
    else:
        mots = [w for w in re.findall(r"[a-zàâçéèêëîïôûùüÿœ]{3,}", texte.lower()) if w not in STOP]
        freq = Counter(mots)
        scores = []
        for i, p in enumerate(ph):
            ws = [w for w in re.findall(r"[a-zàâçéèêëîïôûùüÿœ]{3,}", p.lower()) if w not in STOP]
            sc = sum(freq[w] for w in ws) / (len(ws) ** 0.6 + 1)
            if re.search(r"\d", p):
                sc *= 1.15
            scores.append((sc, i))
        retenus = sorted(i for _, i in sorted(scores, reverse=True)[:n])
        sel = [ph[i] for i in retenus]
    out = " ".join(sel)
    return out[:max_car].rsplit(" ", 1)[0] + ("…" if len(out) > max_car else "")


def mots_cles(textes, n=6):
    mots = []
    for t in textes:
        mots += [w for w in re.findall(r"[a-zàâçéèêëîïôûùüÿœ]{5,}", t.lower()) if w not in STOP]
    return [w for w, _ in Counter(mots).most_common(n)]
