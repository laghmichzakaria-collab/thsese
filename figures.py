"""Génération des planches d'images et des graphiques (matplotlib / Pillow)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
from . import donnees as D

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
C1, C2, C3, C4 = "#2E6F95", "#E07A5F", "#81B29A", "#F2CC8F"
S3 = ["Série A\n(Marrakech, n=12)", "Série B\n(Oujda, n=5)", "Série C\n(Oujda, n=6)"]

# ------------------------------------------------------------------ planches
# (nom, légende, [(série, page, rang), ...], disposition, hauteur de cellule)
PLANCHES = [
    ("planche01_signes_cliniques",
     "Signes cliniques de l’OI chez l’enfant : déformations des membres, sclérotiques bleutées, dentinogenèse imparfaite (illustrations de la littérature citées par les thèses sources).",
     [("A", 62, 0), ("A", 63, 0), ("A", 64, 0), ("A", 64, 1)], [[0, 1], [2, 3]], 420),
    ("planche02_deformations_sclerotiques",
     "Déformation de la jambe « en lame de sabre » et déformation du fémur « en crosse » (littérature citée par la thèse source B).",
     [("B", 87, 0), ("B", 87, 1)], [[0, 1]], 420),
    ("planche03_radio_serieA",
     "Aspects radiologiques de l’OI : ostéopénie, incurvation des os longs et fractures (série A et illustration de la littérature).",
     [("A", 38, 0), ("A", 38, 1), ("A", 68, 0)], [[0, 1, 2]], 620),
    ("planche04_radio_serieB",
     "Série B : radiographies des membres inférieurs (jambe de profil, fémurs « en crosse », calcifications « pop-corn » des genoux, bandes métaphysaires denses).",
     [("B", 50, 0), ("B", 51, 0), ("B", 52, 0), ("B", 52, 1)], [[0, 1], [2, 3]], 520),
    ("planche05_crane_os_longs",
     "Radiographie du crâne (os wormiens) et radiographies d’os longs d’enfants atteints d’OI (littérature citée par la thèse source B).",
     [("B", 95, 0), ("B", 96, 0), ("B", 96, 1)], [[0, 1, 2]], 520),
    ("planche06_embrochage_enclouage_A",
     "Série A : embrochage centromédullaire du tibia (haut), enclouage télescopique du fémur et du tibia et migration d’une pièce en T (bas).",
     [("A", 41, 0), ("A", 41, 1), ("A", 41, 2), ("A", 42, 0), ("A", 42, 1), ("A", 43, 0)], [[0, 1, 2], [3, 4, 5]], 520),
    ("planche07_materiel",
     "Clou de Bailey-Dubow (haut) et clou de Fassier-Duval (bas), avec agrandissement des extrémités filetées (littérature citée par la thèse source A).",
     [("A", 86, 0), ("A", 86, 1), ("A", 86, 2)], [[0], [1, 2]], 380),
    ("planche08_schemas_techniques",
     "Principe de l’enclouage télescopique du fémur et du tibia : coulissement de la partie mâle dans la partie femelle avec la croissance.",
     [("A", 87, 0), ("A", 89, 0), ("A", 92, 0)], [[0, 1, 2]], 520),
    ("planche09_croissance_quatre_segments",
     "Évolution d’un enclouage avec la croissance et enclouage des quatre segments des membres inférieurs (littérature citée par les thèses sources).",
     [("A", 90, 0), ("A", 94, 0)], [[0, 1]], 620),
    ("planche10_postop_serieB",
     "Série B : radiographies postopératoires des membres inférieurs (clous de Fassier-Duval des fémurs, broches des tibias).",
     [("B", 58, 0), ("B", 59, 0), ("B", 60, 0), ("B", 61, 0), ("B", 62, 0)], [[0, 1, 2], [3, 4]], 620),
    ("planche11_radio_serieC",
     "Série C : radiographies de face des membres inférieurs après embrochage et enclouage télescopique.",
     [("C", 43, 0), ("C", 46, 0), ("C", 49, 0), ("C", 50, 0), ("C", 53, 0), ("C", 57, 0)], [[0, 1, 2], [3, 4, 5]], 620),
    ("planche12_serieC_cranes_suivi",
     "Série C : radiographies du crâne (os wormiens) et clichés de suivi d’un fémur (clou télescopique et broche).",
     [("C", 55, 0), ("C", 56, 0), ("C", 60, 0), ("C", 61, 0), ("C", 62, 0)], [[0], [1, 2, 3, 4]], 560),
    ("planche13_histologie_collagene",
     "Anomalies histologiques de l’os dans l’OI et structure de la triple hélice du collagène de type I (schémas de la littérature).",
     [("A", 52, 0), ("A", 54, 0), ("A", 55, 0)], [[0], [1, 2]], 420),
]


def _charger(dossier_img, ref):
    s, p, k = ref
    return Image.open(os.path.join(dossier_img, s, f"{s}_p{p}_k{k}.png")).convert("RGB")


def composer_planche(dossier_img, sortie, nom, refs, layout, cell_h, W=1500, gap=12):
    rows = []
    for r in layout:
        ims = [_charger(dossier_img, refs[i]) for i in r]
        sc = [im.resize((int(im.width * cell_h / im.height), cell_h)) for im in ims]
        tot = sum(s.width for s in sc) + gap * (len(sc) - 1)
        if tot > W:
            k = W / tot
            sc = [s.resize((int(s.width * k), int(s.height * k))) for s in sc]
        rows.append(sc)
    H = sum(max(s.height for s in r) for r in rows) + gap * (len(rows) - 1)
    P = Image.new("RGB", (W, H), "white")
    y = 0
    for r in rows:
        tot = sum(s.width for s in r) + gap * (len(r) - 1)
        x = (W - tot) // 2
        for s in r:
            P.paste(s, (x, y)); x += s.width + gap
        y += max(s.height for s in r) + gap
    chemin = os.path.join(sortie, nom + ".jpg")
    P.save(chemin, quality=82)
    return chemin


def toutes_les_planches(dossier_img, sortie):
    res = {}
    for nom, legende, refs, layout, h in PLANCHES:
        try:
            res[nom] = (composer_planche(dossier_img, sortie, nom, refs, layout, h), legende)
        except FileNotFoundError:
            pass  # image absente (PDF différent) : la planche est ignorée
    return res


# ------------------------------------------------------------------ graphiques
def _save(fig, sortie, nom):
    fig.tight_layout()
    chemin = os.path.join(sortie, nom + ".png")
    fig.savefig(chemin, dpi=140)
    plt.close(fig)
    return chemin


def g_epidemiologie(sortie):
    V, t = D.V, D.total
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.6))
    g, f = np.array(V["garcons"]), np.array([s["n"] for s in D.SERIES.values()]) - np.array(V["garcons"])
    ax[0].bar(S3, g, color=C1, label="Garçons"); ax[0].bar(S3, f, bottom=g, color=C2, label="Filles")
    ax[0].set_title(f"Sexe par série\n(total : {t('garcons')} garçons, {D.n_total() - t('garcons')} filles)")
    ax[0].legend(frameon=False); ax[0].set_ylabel("Nombre de patients"); ax[0].tick_params(axis="x", labelsize=8)
    p = [100 * a / D.SERIES[k]["n"] for a, k in zip(V["atcd_familiaux"], D.KEYS)]
    ax[1].bar(S3, p, color=C3); ax[1].set_ylim(0, 65)
    ax[1].set_title(f"Antécédents familiaux d’OI (%)\n(total : {D.frac('atcd_familiaux')})")
    for i, v in enumerate(p): ax[1].text(i, v + 1, f"{v:.0f} %", ha="center")
    ax[1].tick_params(axis="x", labelsize=8)
    lab = ["Fractures", "Déformations", "Boiterie"]; vals = [t("revel_fractures"), t("revel_deformations"), t("revel_boiterie")]
    ax[2].barh(lab[::-1], vals[::-1], color=[C4, C2, C1][::-1]); ax[2].set_title(f"Circonstances de découverte (n={D.n_total()})")
    for i, x in enumerate(vals[::-1]): ax[2].text(x + .3, i, f"{x} ({100 * x / D.n_total():.1f} %)", va="center")
    ax[2].set_xlim(0, 26)
    return _save(fig, sortie, "graphique01_epidemiologie")


def g_signes(sortie):
    N, fig = D.n_total(), None
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    sites = ["Fémur", "Tibia", "Avant-bras", "Humérus", "Côtes"]
    cles = ["fx_femur", "fx_tibia", "fx_avant_bras", "fx_humerus", "fx_cotes"]
    v = [100 * D.total(c) / N for c in cles]
    ax[0].bar(sites, v, color=C1); ax[0].set_ylim(0, 115); ax[0].set_ylabel("% des patients"); ax[0].set_title("Siège des fractures (effectif global)")
    for i, x in enumerate(v): ax[0].text(i, x + 2, f"{x:.1f} %", ha="center")
    sg = ["Hyperlaxité", "Sclérotiques\nbleutées", "Dentinogenèse\nimparfaite", "Petite taille", "Surdité"]
    cs = ["hyperlaxite", "sclerotiques", "di", "petite_taille", "surdite"]
    w = [100 * D.total(c) / D.n_total(c) for c in cs]
    ax[1].bar(sg, w, color=C3); ax[1].set_ylim(0, 85); ax[1].set_ylabel("%"); ax[1].set_title("Signes extra-squelettiques et taille")
    for i, x in enumerate(w): ax[1].text(i, x + 1.5, f"{x:.1f} %", ha="center")
    ax[1].tick_params(axis="x", labelsize=9)
    return _save(fig, sortie, "graphique02_signes_cliniques")


def g_sillence(sortie):
    V, N = D.V, D.n_total()
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    t1, t3, t4 = np.array(V["sillence_I"]), np.array(V["sillence_III"]), np.array(V["sillence_IV"])
    x = np.arange(3)
    ax[0].bar(x, t1, color=C3, label="Type I"); ax[0].bar(x, t4, bottom=t1, color=C4, label="Type IV"); ax[0].bar(x, t3, bottom=t1 + t4, color=C2, label="Type III")
    ax[0].set_xticks(x); ax[0].set_xticklabels(S3, fontsize=8); ax[0].legend(frameon=False); ax[0].set_ylabel("Nombre de patients")
    ax[0].set_title(f"Classification de Sillence par série\n(I {D.fmt_pct(100 * t1.sum() / N)} · III {D.fmt_pct(100 * t3.sum() / N)} · IV {D.fmt_pct(100 * t4.sum() / N)})")
    rad = ["Fractures", "Déformations", "Ostéopénie", "Bandes métaphysaires\ndenses", "Calcifications\n« pop-corn »"]
    cs = ["rx_fractures", "rx_deformations", "rx_osteopenie", "rx_bandes", "rx_popcorn"]
    rv = [100 * D.total(c) / D.n_total(c) for c in cs]
    ax[1].bar(rad, rv, color=C1); ax[1].set_ylim(0, 115); ax[1].set_ylabel("%"); ax[1].set_title("Signes radiologiques (effectif global)")
    for i, x_ in enumerate(rv): ax[1].text(i, x_ + 2, f"{x_:.1f} %", ha="center")
    ax[1].tick_params(axis="x", labelsize=8)
    return _save(fig, sortie, "graphique03_sillence_radiologie")


def g_bisphosphonates(sortie):
    V = D.V
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    b = list(V["bp_fx_avant"]) + [D.total("bp_fx_avant")]; a = list(V["bp_fx_apres"]) + [D.total("bp_fx_apres")]
    n = list(V["bp_traites"]) + [D.total("bp_traites")]
    lab = [f"Série {k}\n(n={n[i]})" for i, k in enumerate(D.KEYS)] + [f"Total\n(n={n[3]})"]
    x = np.arange(4); w = .38
    ax[0].bar(x - w / 2, b, w, color=C2, label="Avant bisphosphonates"); ax[0].bar(x + w / 2, a, w, color=C3, label="Après")
    ax[0].set_xticks(x); ax[0].set_xticklabels(lab); ax[0].legend(frameon=False)
    ax[0].set_title(f"Fractures sous bisphosphonates\n({b[3]} → {a[3]} : −{100 * (b[3] - a[3]) / b[3]:.0f} %)")
    for i in range(4):
        ax[0].text(x[i] - w / 2, b[i] + 1, b[i], ha="center"); ax[0].text(x[i] + w / 2, a[i] + 1, a[i], ha="center")
    pb, pa = [4, 4, 5, 5, 10], [0, 1, 1, 0, 4]; x = np.arange(5)
    ax[1].bar(x - w / 2, pb, w, color=C2, label="Avant"); ax[1].bar(x + w / 2, pa, w, color=C3, label="Après")
    ax[1].set_xticks(x); ax[1].set_xticklabels([f"Patient {i + 1}" for i in x], fontsize=9)
    ax[1].set_title("Série A : fractures par enfant traité"); ax[1].legend(frameon=False)
    return _save(fig, sortie, "graphique04_bisphosphonates")


def g_techniques(sortie):
    V = D.V
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    ax[0].bar(S3, V["encl"], color=C1, label="Enclouage télescopique")
    ax[0].bar(S3, V["embr_seul"], bottom=V["encl"], color=C4, label="Embrochage seul")
    ax[0].legend(frameon=False, loc="upper right"); ax[0].set_ylabel("Patients"); ax[0].set_ylim(0, 15)
    ax[0].set_title(f"Technique chirurgicale par série\n(enclouage {D.total('encl')}/{D.n_total()})"); ax[0].tick_params(axis="x", labelsize=8)
    nb = D.total("encl")
    c = ["Migration", "Fracture sur\nmatériel", "Infection", "Réintervention"]
    cv = [100 * D.total(k) / nb for k in ("cx_migration", "cx_fracture", "cx_infection", "cx_reintervention")]
    ax[1].bar(c, cv, color=C2); ax[1].set_ylim(0, 35); ax[1].set_ylabel("%")
    ax[1].set_title(f"Complications de l’enclouage télescopique\n({nb} patients)")
    for i, v in enumerate(cv): ax[1].text(i, v + .8, f"{v:.1f} %", ha="center")
    return _save(fig, sortie, "graphique05_techniques_complications")


def g_evolution(sortie):
    V = D.V
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    ns = np.array([D.SERIES[k]["n"] for k in D.KEYS] + [D.n_total()], float)
    au = np.array(list(V["evo_autonome"]) + [D.total("evo_autonome")]) / ns * 100
    ai = np.array(list(V["evo_aide"]) + [D.total("evo_aide")]) / ns * 100
    na = np.array(list(V["evo_non"]) + [D.total("evo_non")]) / ns * 100
    x = np.arange(4)
    ax[0].bar(x, au, color=C3, label="Autonome"); ax[0].bar(x, ai, bottom=au, color=C4, label="Avec aide"); ax[0].bar(x, na, bottom=au + ai, color=C2, label="Non autonome")
    ax[0].set_xticks(x); ax[0].set_xticklabels(["Série A", "Série B", "Série C", "Ensemble"]); ax[0].set_ylabel("% des patients")
    ax[0].set_title("Évolution fonctionnelle (autonomie à la marche)")
    ax[0].legend(frameon=False, loc="lower center", ncol=3, fontsize=9, bbox_to_anchor=(.5, -.28))
    for i in range(4):
        ax[0].text(i, au[i] / 2, f"{au[i]:.0f}", ha="center", color="white"); ax[0].text(i, au[i] + ai[i] / 2, f"{ai[i]:.0f}", ha="center")
        ax[0].text(i, au[i] + ai[i] + na[i] / 2, f"{na[i]:.0f}", ha="center", color="white")
    x = np.arange(2)
    ax[1].bar(x - .2, [58, 54], .4, color=C2, label="Avant"); ax[1].bar(x + .2, [3, 16], .4, color=C3, label="Après")
    ax[1].set_xticks(x); ax[1].set_xticklabels(["Enclouage\n(5 patients)", "Embrochage\n(6 patients)"]); ax[1].legend(frameon=False)
    ax[1].set_title("Série C : fractures avant et après chaque technique\n(mêmes enfants)")
    for i, (p, q) in enumerate([(58, 3), (54, 16)]):
        ax[1].text(i - .2, p + 1, p, ha="center"); ax[1].text(i + .2, q + 1, q, ha="center")
    return _save(fig, sortie, "graphique06_evolution")


def g_litterature(sortie):
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    n = ["Boutaud", "Finidori", "Mazen", "Gamal\n(enclouage)", "Série A", "Série B", "Série C"]
    ag = [4, 3.5, 6, 4.8] + [round(D.SERIES[k]["age_chir"], 2) for k in D.KEYS]
    ax[0].bar(n, ag, color=[C4] * 4 + [C1] * 3); ax[0].set_ylabel("Âge moyen (ans)")
    ax[0].set_title("Âge moyen : littérature (jaune) et séries (bleu)")
    for i, v in enumerate(ag): ax[0].text(i, v + .15, f"{v:g}", ha="center")
    ax[0].tick_params(axis="x", labelsize=8)
    m = ["Finidori\n(n=5)", "Boutaud\n(n=14)", "Série A", "Série B", "Série C", "Effectif\nglobal (23)"]
    V = D.V
    a = [80, 50] + [100 * V["evo_autonome"][i] / D.SERIES[k]["n"] for i, k in enumerate(D.KEYS)] + [100 * D.total("evo_autonome") / D.n_total()]
    ai = [20, 28] + [100 * V["evo_aide"][i] / D.SERIES[k]["n"] for i, k in enumerate(D.KEYS)] + [100 * D.total("evo_aide") / D.n_total()]
    na = [0, 22] + [100 * V["evo_non"][i] / D.SERIES[k]["n"] for i, k in enumerate(D.KEYS)] + [100 * D.total("evo_non") / D.n_total()]
    x = np.arange(6)
    ax[1].bar(x, a, color=C3, label="Autonome"); ax[1].bar(x, ai, bottom=a, color=C4, label="Avec aide"); ax[1].bar(x, na, bottom=np.array(a) + np.array(ai), color=C2, label="Non autonome")
    ax[1].set_xticks(x); ax[1].set_xticklabels(m, fontsize=8); ax[1].set_ylabel("%"); ax[1].set_title("Autonomie à la marche : comparaison avec la littérature")
    ax[1].legend(frameon=False, ncol=3, fontsize=9, loc="lower center", bbox_to_anchor=(.5, -.3))
    return _save(fig, sortie, "graphique07_litterature")


def g_algorithme(sortie):
    fig, ax = plt.subplots(figsize=(13, 9)); ax.set_xlim(0, 13); ax.set_ylim(0, 9); ax.axis("off")

    def box(x, y, w, h, t, c, fs=10):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12", fc=c, ec="#333", lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)

    def arr(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.3, color="#333"))
    box(3.5, 8, 6, .8, "Suspicion d’OI : fractures pour traumatismes minimes, déformations,\nsclérotiques bleutées, dents ambrées, antécédents familiaux", "#F2CC8F")
    box(3.5, 6.7, 6, .9, "Confirmation : radiographies, bilan phosphocalcique normal,\nélimination des diagnostics différentiels (maltraitance, ostéoporoses…)\nClassification de Sillence ± étude moléculaire, conseil génétique", "#CDE7F0")
    arr(6.5, 8, 6.5, 7.6)
    box(.3, 4.9, 5.6, 1.2, "AVANT L’ÂGE DE LA MARCHE\nTraitement médical (bisphosphonates dès 6 semaines si forme sévère)\nImmobilisation courte et orthopédique des fractures\nChirurgie exceptionnelle (broches fines)", "#E8F3E8", 9.5)
    box(7.1, 4.9, 5.6, 1.2, "APRÈS L’ÂGE DE LA MARCHE\nÉvaluer : déformations ? fréquence des fractures ? calibre médullaire ?", "#E8F3E8", 9.5)
    arr(5.2, 6.7, 3.1, 6.1); arr(7.8, 6.7, 9.9, 6.1)
    box(7.1, 3.1, 2.7, 1.3, "Membres non déformés\nOrthèses cruro-pédieuses\n(types III-IV)\nBisphosphonates si indiqués", "#FDE9E4", 9)
    box(10.1, 3.1, 2.6, 1.3, "Membres déformés ou\nfractures fréquentes\n→ CHIRURGIE", "#FDE9E4", 9)
    arr(8.4, 4.9, 8.4, 4.4); arr(11.4, 4.9, 11.4, 4.4)
    box(8.6, 1.2, 4.2, 1.5, "Fémur, tibia, humérus : enclouage télescopique\n(Bailey-Dubow ou Fassier-Duval) + ostéotomies\nAvant-bras ; petit enfant : embrochage\ntélescopique ou élastique stable", "#F6D6CE", 9)
    arr(11.4, 3.1, 11.0, 2.7)
    box(.3, 1.2, 7.8, 1.5, "POUR TOUS : rééducation continue, orthèses, hydrothérapie\nSuivi ORL (dès 10 ans), dentaire, rachidien, cardiaque, psychosocial\nÉducation des parents et projet scolaire personnalisé\nSurveillance du matériel (migration, ouverture du clou, fracture)", "#E3E0F0", 9.5)
    arr(10.7, 1.2, 8.1, 1.9)
    chemin = os.path.join(sortie, "graphique08_algorithme.png")
    fig.savefig(chemin, dpi=140, bbox_inches="tight"); plt.close(fig)
    return chemin


def g_clous(sortie):
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    n = ["Bailey-Dubow", "Sheffield", "Fassier-Duval", "Vis-blocage\n(« corkscrew »)", "Distal-femelle"]
    comp = [49.6, 61.1, 37.1, 14.9, 46.7]; rev = [25.7, 24.5, 30.5, 9.0, 6.7]; x = np.arange(5); w = .38
    ax[0].bar(x - w / 2, comp, w, color=C2, label="Taux de complications"); ax[0].bar(x + w / 2, rev, w, color=C1, label="Taux de révision")
    ax[0].set_xticks(x); ax[0].set_xticklabels(n, fontsize=8); ax[0].set_ylabel("% (moyenne pondérée)"); ax[0].legend(frameon=False)
    ax[0].set_title("Clous télescopiques : complications et révisions\n(revue systématique, J Child Orthop 2026)")
    for i in range(5):
        ax[0].text(x[i] - w / 2, comp[i] + 1, f"{comp[i]}", ha="center", fontsize=9); ax[0].text(x[i] + w / 2, rev[i] + 1, f"{rev[i]}", ha="center", fontsize=9)
    lab = ["Survie à 5 ans\nfémur (FD)", "Survie à 5 ans\ntibia (FD)", "Survie après\nrévision fémorale", "Membres révisés\n(série taïwanaise)"]
    v = [63, 64, 85, 55]
    ax[1].bar(lab, v, color=[C3, C3, C3, C4]); ax[1].set_ylim(0, 100); ax[1].set_ylabel("%")
    ax[1].set_title("Clou de Fassier-Duval : survie et révisions\n(séries publiées)")
    for i, t in enumerate(v): ax[1].text(i, t + 2, f"{t} %", ha="center")
    ax[1].tick_params(axis="x", labelsize=8)
    return _save(fig, sortie, "graphique09_clous_litterature")


def g_diagnostic(sortie):
    fig, ax = plt.subplots(figsize=(13, 8.2)); ax.set_xlim(0, 13); ax.set_ylim(0, 8.2); ax.axis("off")

    def box(x, y, w, h, t, c, fs=9.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.12", fc=c, ec="#333", lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)

    def arr(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=1.3, color="#333"))
    box(3.2, 7.2, 6.6, .8, "Enfant avec fractures pour traumatismes minimes\nou déformations osseuses ou antécédent familial", "#F2CC8F")
    box(.3, 5.4, 3.9, 1.3, "INTERROGATOIRE\nÂge de début, nombre de fractures,\nantécédents familiaux, consanguinité,\nsurdité, dents", "#CDE7F0")
    box(4.5, 5.4, 4.0, 1.3, "EXAMEN CLINIQUE\nSclérotiques, dents, laxité, taille,\ndéformations, rachis, thorax", "#CDE7F0")
    box(8.8, 5.4, 4.0, 1.3, "IMAGERIE ET BIOLOGIE\nRadiographies, ostéopénie, os wormiens ;\ncalcium, phosphore, PAL, vit. D normaux", "#CDE7F0")
    arr(5.0, 7.2, 2.2, 6.7); arr(6.5, 7.2, 6.5, 6.7); arr(8.0, 7.2, 10.8, 6.7)
    box(3.2, 3.7, 6.6, 1.1, "Diagnostic différentiel : maltraitance (Silverman), ostéoporose juvénile idiopathique,\nhypophosphatasie, dysplasie fibreuse, ostéoporoses secondaires", "#FDE9E4")
    arr(2.2, 5.4, 4.8, 4.8); arr(6.5, 5.4, 6.5, 4.8); arr(10.8, 5.4, 8.2, 4.8)
    box(.3, 1.9, 5.6, 1.3, "CLASSIFICATION DE SILLENCE\nType I, II, III, IV (± V à VII)\nSévérité clinique et radiologique", "#E8F3E8")
    box(7.1, 1.9, 5.6, 1.3, "ÉTUDE MOLÉCULAIRE (si possible)\nCOL1A1, COL1A2, autres gènes\nConseil génétique, diagnostic prénatal", "#E8F3E8")
    arr(5.0, 3.7, 3.1, 3.2); arr(8.0, 3.7, 9.9, 3.2)
    box(3.2, .2, 6.6, 1.1, "BILAN D’EXTENSION ET PRISE EN CHARGE\nORL, dentaire, rachis, cœur, rein ; densitométrie ;\nplan thérapeutique médico-chirurgical", "#E3E0F0")
    arr(3.1, 1.9, 4.8, 1.3); arr(9.9, 1.9, 8.2, 1.3)
    chemin = os.path.join(sortie, "graphique10_diagnostic.png")
    fig.savefig(chemin, dpi=140, bbox_inches="tight"); plt.close(fig)
    return chemin


GRAPHIQUES = [
    ("graphique01_epidemiologie", g_epidemiologie, "Sexe, antécédents familiaux et circonstances de découverte."),
    ("graphique02_signes_cliniques", g_signes, "Siège des fractures et signes extra-squelettiques."),
    ("graphique03_sillence_radiologie", g_sillence, "Classification de Sillence et signes radiologiques."),
    ("graphique04_bisphosphonates", g_bisphosphonates, "Effet des bisphosphonates sur le nombre de fractures."),
    ("graphique05_techniques_complications", g_techniques, "Techniques chirurgicales et complications de l’enclouage."),
    ("graphique06_evolution", g_evolution, "Évolution fonctionnelle et fractures avant/après chirurgie (série C)."),
    ("graphique07_litterature", g_litterature, "Comparaison avec la littérature (âge et autonomie à la marche)."),
    ("graphique08_algorithme", g_algorithme, "Algorithme de prise en charge proposé."),
    ("graphique10_diagnostic", g_diagnostic, "Démarche diagnostique devant une suspicion d’ostéogenèse imparfaite."),
    ("graphique09_clous_litterature", g_clous, "Complications et révisions des clous télescopiques dans la littérature récente."),
]


def tous_les_graphiques(sortie):
    res = {}
    for nom, fn, legende in GRAPHIQUES:
        res[nom] = (fn(sortie), legende)
    return res
