"""Données agrégées des trois séries et calculs de l'effectif global.

Toutes les valeurs proviennent des trois thèses sources :
  A = El Harich (Marrakech, 2017, 12 cas)
  B = Lafdil (Oujda, 2021, 5 cas)
  C = Khayef Allah (Oujda, 2022, 6 cas)
None = variable non renseignée dans la série.
"""
import json, os

SERIES = {
    "A": dict(n=12, nom="Série A – Marrakech", source="El Harich, 2017",
              centre="Service d’orthopédie-traumatologie pédiatrique, CHU Mohammed VI, Marrakech",
              periode="Mai 2009 – décembre 2015",
              critere="Enclouage télescopique ou embrochage simple",
              recul="48 mois (embrochage) ; 54 mois (enclouage)",
              age_chir=5 + 1 / 12),
    "B": dict(n=5, nom="Série B – Oujda (1)", source="Lafdil, 2021",
              centre="Service de chirurgie pédiatrique traumato-orthopédie, CHU Mohammed VI, Oujda",
              periode="Février 2018 – décembre 2020",
              critere="Enclouage télescopique ou embrochage coulissant",
              recul="Moyen de 14 mois (12 à 16 selon la technique)",
              age_chir=8 + 9 / 12),
    "C": dict(n=6, nom="Série C – Oujda (2)", source="Khayef Allah, 2022",
              centre="Service de traumato-orthopédie pédiatrique, CHU Mohammed VI, Oujda",
              periode="Mars 2016 – décembre 2021",
              critere="Enclouage télescopique",
              recul="Non précisé",
              age_chir=9 + 7 / 12),
}
KEYS = ["A", "B", "C"]

# Effectifs par série (A, B, C)
V = {
    "garcons": (2, 5, 6),
    "atcd_familiaux": (3, 2, 3),
    "consanguinite": (None, None, 1),
    "revel_fractures": (8, 5, 6),
    "revel_deformations": (3, 0, 0),
    "revel_boiterie": (1, 0, 0),
    "fx_femur": (12, 5, 6),
    "fx_tibia": (9, 3, 4),
    "fx_avant_bras": (2, 1, 3),
    "fx_humerus": (3, 1, 1),
    "fx_cotes": (0, 0, 1),
    "fx_femur_tibia": (6, 3, 4),
    "deformations": (12, 4, 5),
    "petite_taille": (8, 2, None),
    "hyperlaxite": (12, 1, 3),
    "sclerotiques": (8, 2, 5),
    "di": (3, 2, 5),
    "surdite": (0, None, 0),
    "sillence_I": (6, 2, 2),
    "sillence_III": (2, 2, 3),
    "sillence_IV": (4, 1, 1),
    "rx_fractures": (12, 5, 6),
    "rx_deformations": (12, 4, 5),
    "rx_osteopenie": (10, 5, 4),
    "rx_bandes": (3, 1, 3),
    "rx_popcorn": (0, 1, None),
    "bp_traites": (5, 1, 3),
    "bp_fx_avant": (28, 4, 36),
    "bp_fx_apres": (6, 1, 7),
    "encl": (11, 3, 5),
    "embr_seul": (1, 2, 1),
    "cx_fracture": (3, 0, 1),
    "cx_migration": (4, 0, 1),
    "cx_infection": (1, 0, 1),
    "cx_reintervention": (3, 0, 1),
    "evo_autonome": (7, 3, 1),
    "evo_aide": (3, 1, 4),
    "evo_non": (2, 1, 1),
}
# Nombre moyen de fractures par patient (moyennes publiées)
FX_MOY = (7.0, 7.2, 11.0)

# Données de la série C par patient
CAS_C = [
    ("Y.A., garçon, 9 ans, Berkane", "1 mois (4 membres)", "Pas de cas similaire ; fausse couche",
     "Sclérotiques bleues, DI, hyperlaxité, déformation de la main droite", "17 cures",
     "Embrochage fémur et tibia droits à 4 ans ; fracture sur broche puis enclouage télescopique du fémur droit (2021), infection sur matériel drainée",
     "Marche avec aide"),
    ("H.R., garçon, 7 ans, Nador", "6 mois (côtes, 4 membres)", "Pas de cas similaire ; fausse couche",
     "Sclérotiques bleues, DI, hyperlaxité, déformation du tibia droit", "2 cures",
     "Embrochage des 2 tibias (Métaizeau n° 25) puis enclouage télescopique des 2 fémurs (2019)",
     "Marche avec aide"),
    ("B.A., garçon, 12 ans, Oujda", "6 mois (2 fémurs)", "Père et 2 sœurs atteints ; fausse couche",
     "Sclérotiques bleues, hyperlaxité, déformation du fémur droit ; vitamine D 17,5 ng/mL",
     "2 cures", "Embrochage du fémur gauche (n° 30, 2018) puis enclouage télescopique des 2 fémurs (2019)",
     "Autonome"),
    ("M.M., garçon, 15 ans, Oujda", "9 mois (2 fémurs)", "Pas de cas similaire",
     "Sclérotiques bleues, pas d’hyperlaxité ; PAL 270 UI/L", "Aucun",
     "Embrochages répétés des fémurs (2015, 2017, 2018 n° 35, 2019 n° 40)", "Autonome"),
    ("B.N., garçon, 13 ans, Aïoun", "1 mois (2 membres inférieurs)", "Décès d’une sœur à J7",
     "Sclérotiques bleutées, DI, déformations, scoliose, os wormiens", "Aucun",
     "Embrochage des 2 fémurs (2017) et des 2 tibias (n° 25, 2019) puis enclouage télescopique des 2 fémurs",
     "Marche avec aide"),
    ("J.B., garçon, 11 ans, Tandrara", "4 ans (4 membres)",
     "2 frères atteints ; consanguinité 2e degré ; cécité congénitale chez 2 frères",
     "Sclérotiques bleutées blanchies avec l’âge, DI, déformation des MI, cécité bilatérale", "Aucun",
     "Embrochage des 2 tibias (2 fois) et du fémur droit (2018) ; 2021 : enclouage du fémur droit, embrochage des tibias, recoupe et retrait de 2 cm du clou",
     "Marche avec aide"),
]


def charger_surcharge(chemin):
    """Permet de remplacer les valeurs par un fichier JSON (mêmes clés que V)."""
    if chemin and os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            d = json.load(f)
        for k, v in d.get("V", {}).items():
            V[k] = tuple(v)


def n_total(cle=None):
    """Effectif des séries qui renseignent la variable."""
    if cle is None:
        return sum(s["n"] for s in SERIES.values())
    return sum(SERIES[k]["n"] for k, v in zip(KEYS, V[cle]) if v is not None)


def total(cle):
    return sum(v for v in V[cle] if v is not None)


def pct(valeur, base):
    return 100.0 * valeur / base if base else 0.0


def fmt_pct(x, d=1):
    return f"{x:.{d}f}".replace(".", ",") + " %"


def frac(cle):
    """'15/23 (65,2 %)' sur l'effectif où la variable est renseignée."""
    t, b = total(cle), n_total(cle)
    return f"{t}/{b} ({fmt_pct(pct(t, b))})"


def stats_globales():
    """Dictionnaire de toutes les valeurs calculées, utilisé par les gabarits (« {{CLE}} »)."""
    N = n_total()
    d = {"N": N, "N_A": SERIES["A"]["n"], "N_B": SERIES["B"]["n"], "N_C": SERIES["C"]["n"]}
    for c in V:
        d["T_" + c] = total(c)
        d["P_" + c] = fmt_pct(pct(total(c), n_total(c)))
        d["F_" + c] = frac(c)
    d["FILLES"] = N - total("garcons")
    d["P_FILLES"] = fmt_pct(pct(N - total("garcons"), N))
    d["AGE_CHIR"] = sum(SERIES[k]["n"] * SERIES[k]["age_chir"] for k in KEYS) / N
    a = d["AGE_CHIR"]
    d["AGE_CHIR_TXT"] = f"{int(a)} ans {round((a - int(a)) * 12)} mois"
    d["FX_MOY"] = sum(SERIES[k]["n"] * m for k, m in zip(KEYS, FX_MOY)) / N
    d["FX_MOY_TXT"] = f"{d['FX_MOY']:.1f}".replace(".", ",")
    avant, apres = total("bp_fx_avant"), total("bp_fx_apres")
    d["BP_AVANT"], d["BP_APRES"] = avant, apres
    d["BP_REDUC"] = fmt_pct(100 * (avant - apres) / avant, 0)
    nb = total("encl")
    for c in ("cx_fracture", "cx_migration", "cx_infection", "cx_reintervention"):
        d["P_" + c] = fmt_pct(pct(total(c), nb))
    d["N_ENCL"] = nb
    d["P_encl"] = fmt_pct(pct(nb, N))
    return d
