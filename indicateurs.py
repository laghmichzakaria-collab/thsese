"""Détection automatique d'indicateurs chiffrés dans le texte des sources (à vérifier par l'utilisateur)."""
import re

MOIS = r"(?:janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[ée]cembre)"
NOMBRE = r"(\d{1,3}(?:[ \u202f]\d{3})*|\d+)(?:[.,](\d+))?"


def _f(a, b=None):
    a = a.replace(" ", "").replace("\u202f", "")
    return float(a + ("." + b if b else ""))


def _ctx(texte, m, n=70):
    return re.sub(r"\s+", " ", texte[max(0, m.start() - n):m.end() + n]).strip()


def _page(src, pos_fn):
    return pos_fn


def detecter(src):
    """Retourne {nom: {valeur, unite, page, extrait}} pour les indicateurs trouvés."""
    res = {}
    pos = 0
    pages_pos = []
    for i, p in enumerate(src.pages, 1):
        pages_pos.append((pos, i)); pos += len(p) + 1
    texte = src.texte

    def page_de(offset):
        n = 1
        for d, i in pages_pos:
            if offset >= d:
                n = i
        return n

    def ajouter(nom, m, valeur, unite="", priorite=0):
        if nom not in res or priorite > res[nom].get("_p", -1):
            res[nom] = {"valeur": valeur, "unite": unite, "page": page_de(m.start()), "extrait": _ctx(texte, m), "_p": priorite}

    # nombre de cas
    for m in re.finditer(r"(?i)(?:à propos de|a propos de|[ée]tude (?:de|portant sur)|s[ée]rie de|portant sur|incluant|colligé[es]?)\s+(\d{1,4})\s*(?:cas|patients?|enfants?|malades?)", texte):
        ajouter("nb_cas", m, int(m.group(1)), "cas", 2)
    for m in re.finditer(r"(?i)\b(?:n|N)\s*=\s*(\d{1,4})\b", texte):
        ajouter("nb_cas", m, int(m.group(1)), "cas", 0)
    t = src.titre
    m = re.search(r"(?i)(\d{1,3})\s*cas", t)
    if m:
        res["nb_cas"] = {"valeur": int(m.group(1)), "unite": "cas", "page": 1, "extrait": t, "_p": 5}
    # âge moyen
    for m in re.finditer(r"(?i)[âa]ge moyen[^\d]{0,45}?" + NOMBRE + r"\s*(ans|mois|jours)(?:\s*(?:et\s*)?(\d{1,2})\s*mois)?", texte):
        v = _f(m.group(1), m.group(2)); u = m.group(3).lower()
        v_ans = v if u == "ans" else v / 12 if u == "mois" else v / 365
        if u == "ans" and m.group(4):
            v_ans += int(m.group(4)) / 12
        ajouter("age_moyen_ans", m, round(v_ans, 2), "ans", 1)
    # sexe
    for m in re.finditer(r"(?i)(\d{1,3})\s*(?:garçons|garcons|hommes|patients de sexe masculin|sexe masculin)", texte):
        ajouter("masculin", m, int(m.group(1)), "patients", 1)
    for m in re.finditer(r"(?i)(\d{1,3})\s*(?:filles|femmes|patientes|sexe f[ée]minin)", texte):
        ajouter("feminin", m, int(m.group(1)), "patientes", 1)
    for m in re.finditer(r"(?i)sex[- ]ratio[^\d]{0,25}" + NOMBRE, texte):
        ajouter("sex_ratio", m, _f(m.group(1), m.group(2)), "", 1)
    # recul
    for m in re.finditer(r"(?i)recul (?:moyen )?(?:de |était de |est de )?[^\d]{0,20}" + NOMBRE + r"\s*(mois|ans)", texte):
        v = _f(m.group(1), m.group(2)); u = m.group(3).lower()
        ajouter("recul_mois", m, round(v * 12 if u == "ans" else v, 1), "mois", 1)
    # période d'étude
    m = re.search(r"(?i)(?:de|entre|du)\s+(%s\s+\d{4})\s+(?:à|au|et)\s+(%s\s+\d{4})" % (MOIS, MOIS), texte)
    if m:
        ajouter("periode", m, f"{m.group(1)} – {m.group(2)}", "", 1)
    # taux d'antécédents familiaux, complications, etc. : pourcentages associés à un mot-clé
    for cle, mots in {"atcd_familiaux_pct": r"ant[ée]c[ée]dents? familiaux?", "complications_pct": r"complications?",
                      "infection_pct": r"infection", "autonomie_pct": r"autonom\w+"}.items():
        for m in re.finditer(r"(?i)(?:%s)[^\.\n]{0,70}?" % mots + NOMBRE + r"\s*%", texte):
            ajouter(cle, m, _f(m.group(1), m.group(2)), "%", 0)
    return {k: {kk: vv for kk, vv in v.items() if kk != "_p"} for k, v in res.items()}


def doublons(sources):
    """Indices des sources probablement redondantes (même nombre de cas et même période qu'une source précédente)."""
    vus, res = {}, {}
    for i, s in enumerate(sources):
        n = s.indicateurs.get("nb_cas", {}).get("valeur")
        per = re.sub(r"\s+", " ", str(s.indicateurs.get("periode", {}).get("valeur", "")).lower())
        if n and per:
            cle = (n, per)
            if cle in vus:
                res[i] = vus[cle]
            else:
                vus[cle] = i
    return res


def cumuler(sources):
    """Synthèse inter-sources : total des cas, moyenne pondérée de l'âge, total par sexe (doublons exclus)."""
    n_tot, age_num, age_den = 0, 0.0, 0
    masc = fem = 0
    dbl = doublons(sources)
    for i, s in enumerate(sources):
        if i in dbl:
            continue
        ind = s.indicateurs
        n = ind.get("nb_cas", {}).get("valeur")
        if n:
            n_tot += n
            if "age_moyen_ans" in ind:
                age_num += n * ind["age_moyen_ans"]["valeur"]; age_den += n
        masc += ind.get("masculin", {}).get("valeur", 0)
        fem += ind.get("feminin", {}).get("valeur", 0)
    return {"doublons": dbl, "nb_cas_total": n_tot, "age_moyen_pondere": round(age_num / age_den, 2) if age_den else None,
            "masculin": masc, "feminin": fem}
