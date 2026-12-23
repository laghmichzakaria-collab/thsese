"""Chapitres générés à partir des données (tableaux, textes chiffrés, résumés)."""
from . import donnees as D
from .donnees import V, SERIES, KEYS, total, n_total, pct, fmt_pct, frac


def _tab(entetes, lignes):
    out = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in lignes]
    return "\n".join(out) + "\n"


def _cell(cle, k, avec_pct=True):
    v = V[cle][KEYS.index(k)]
    if v is None:
        return "non renseigné"
    n = SERIES[k]["n"]
    return f"{v} ({fmt_pct(pct(v, n))})" if avec_pct else str(v)


def _ligne(libelle, cle, avec_pct=True):
    return [libelle] + [_cell(cle, k, avec_pct) for k in KEYS] + [f"**{frac(cle)}**"]


def abreviations():
    ab = [("OI", "Ostéogenèse imparfaite"), ("BP", "Bisphosphonates"), ("BD", "Clou télescopique de Bailey-Dubow"),
          ("FD", "Clou télescopique de Fassier-Duval"), ("EEM", "Embrochage centromédullaire élastique stable"),
          ("DI", "Dentinogenèse imparfaite"), ("DXA", "Absorptiométrie biphotonique à rayons X"),
          ("DMO", "Densité minérale osseuse"), ("COL1A1 / COL1A2", "Gènes des chaînes α1 et α2 du collagène de type I"),
          ("CHU", "Centre hospitalier universitaire"), ("DS", "Déviation standard"), ("PAL", "Phosphatases alcalines"),
          ("SA", "Semaines d’aménorrhée"), ("AD / AR", "Autosomique dominant / autosomique récessif")]
    return "## LISTE DES ABRÉVIATIONS\n\n" + _tab(["Abréviation", "Signification"], ab)


def methodes():
    s = ["## PATIENTS ET MÉTHODES", "", "### I. Type d’étude et sources des données", "",
         f"Il s’agit d’une étude rétrospective descriptive multicentrique qui regroupe les données de trois séries monocentriques "
         f"publiées sous forme de thèses (tableau M1). L’effectif total est de **{n_total()} enfants**.", "",
         "**Tableau M1 : Description des trois séries regroupées**", ""]
    s.append(_tab(["", "Série A – Marrakech", "Série B – Oujda (1)", "Série C – Oujda (2)"], [
        ["Source"] + [SERIES[k]["source"] for k in KEYS],
        ["Centre"] + [SERIES[k]["centre"] for k in KEYS],
        ["Période d’inclusion"] + [SERIES[k]["periode"] for k in KEYS],
        ["Effectif"] + [SERIES[k]["n"] for k in KEYS],
        ["Critère chirurgical d’inclusion"] + [SERIES[k]["critere"] for k in KEYS],
        ["Recul"] + [SERIES[k]["recul"] for k in KEYS]]))
    return "\n".join(s) + "\n"


def resultats_courts(fig):
    """fig : dict nom_fichier -> légende (déjà générés)."""
    d = D.stats_globales()
    s = ["## RÉSULTATS ET ANALYSE", "", "### I. Données épidémiologiques", "", "#### A. Âge", "",
         "**Tableau R1 : Âge moyen à l’acte chirurgical selon les séries**", ""]
    s.append(_tab(["Série", "Âge moyen", "Extrêmes publiés"], [
        ["A (n = 12)", "5 ans 1 mois", "3 – 8 ans"], ["B (n = 5)", "8 ans 9 mois", "5 – 12 ans"],
        ["C (n = 6)", "9 ans 7 mois", "5 – 13 ans"], [f"**Ensemble (n = {d['N']})**", f"**≈ {d['AGE_CHIR_TXT']}**", "3 – 13 ans"]]))
    s += ["#### B. Sexe", "",
          f"L’effectif comprend **{total('garcons')} garçons ({fmt_pct(pct(total('garcons'), d['N']))})** et "
          f"**{d['FILLES']} filles ({d['P_FILLES']})**. La série A est à prédominance féminine (10 filles sur 12) alors que les séries B et C "
          "ne comptent que des garçons.", "",
          "#### C. Antécédents familiaux et circonstances de découverte", "",
          "**Tableau R2 : Antécédents familiaux, consanguinité et circonstances de découverte**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Cas similaires dans la famille", "atcd_familiaux"), _ligne("Consanguinité", "consanguinite"),
        _ligne("Révélation par des fractures", "revel_fractures"), _ligne("Révélation par des déformations", "revel_deformations"),
        _ligne("Révélation par une boiterie", "revel_boiterie")]))
    s.append(f"![{fig.get('graphique01_epidemiologie', '')}](graphique01_epidemiologie.png)\n")
    s += ["### II. Données cliniques", "", "#### A. Signes squelettiques", "",
          f"Tous les enfants ont présenté des fractures multiples (moyenne pondérée de **{d['FX_MOY_TXT']} fractures par patient**, extrêmes 2 à 20). "
          f"Le fémur est atteint chez {d['P_fx_femur']} des patients.", "",
          "**Tableau R3 : Siège des fractures selon les patients**", ""]
    s.append(_tab(["Siège", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Fémur", "fx_femur"), _ligne("Tibia", "fx_tibia"), _ligne("Avant-bras", "fx_avant_bras"),
        _ligne("Humérus", "fx_humerus"), _ligne("Côtes", "fx_cotes"), _ligne("Association fémur-tibia", "fx_femur_tibia"),
        _ligne("Déformations osseuses", "deformations"), _ligne("Petite taille", "petite_taille"),
        _ligne("Hyperlaxité ligamentaire", "hyperlaxite")]))
    s += ["#### B. Signes extra-squelettiques et classification de Sillence", "",
          "**Tableau R4 : Signes extra-squelettiques et classification de Sillence**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Sclérotiques bleutées", "sclerotiques"), _ligne("Dentinogenèse imparfaite", "di"), _ligne("Surdité", "surdite"),
        _ligne("Sillence type I", "sillence_I"), _ligne("Sillence type III", "sillence_III"), _ligne("Sillence type IV", "sillence_IV")]))
    s.append(f"![{fig.get('graphique02_signes_cliniques', '')}](graphique02_signes_cliniques.png)\n")
    s += ["### III. Données radiologiques", "", "**Tableau R5 : Signes radiologiques**", ""]
    s.append(_tab(["Signe", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Fractures", "rx_fractures"), _ligne("Déformations", "rx_deformations"), _ligne("Ostéopénie", "rx_osteopenie"),
        _ligne("Bandes métaphysaires denses", "rx_bandes"), _ligne("Calcifications « pop-corn »", "rx_popcorn")]))
    s.append(f"![{fig.get('graphique03_sillence_radiologie', '')}](graphique03_sillence_radiologie.png)\n")
    for nom in ("planche03_radio_serieA", "planche04_radio_serieB", "planche05_crane_os_longs"):
        if nom in fig: s.append(f"![{fig[nom]}]({nom}.jpg)\n")
    s += ["### IV. Données thérapeutiques", "", "#### A. Bisphosphonates", "",
          f"Les bisphosphonates ont été administrés à **{frac('bp_traites')}** des enfants ; le nombre total de fractures est passé de "
          f"**{d['BP_AVANT']} à {d['BP_APRES']}** (réduction de {d['BP_REDUC']}).", "",
          "**Tableau R6 : Bisphosphonates et fractures avant/après traitement**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Enfants traités", "bp_traites"), _ligne("Fractures avant traitement", "bp_fx_avant", False),
        _ligne("Fractures après traitement", "bp_fx_apres", False)]))
    s.append(f"![{fig.get('graphique04_bisphosphonates', '')}](graphique04_bisphosphonates.png)\n")
    s += ["#### B. Chirurgie et complications", "",
          f"Les {d['N']} enfants ont été opérés : **{frac('encl').split(' ')[0]} par enclouage télescopique ({d['P_encl']})**.", "",
          "**Tableau R7 : Techniques chirurgicales et complications de l’enclouage**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Enclouage télescopique", "encl", False), _ligne("Embrochage exclusif", "embr_seul", False),
        ["Fracture sur matériel"] + [_cell("cx_fracture", k, False) for k in KEYS] + [f"**{total('cx_fracture')}/{d['N_ENCL']} ({d['P_cx_fracture']})**"],
        ["Migration du matériel"] + [_cell("cx_migration", k, False) for k in KEYS] + [f"**{total('cx_migration')}/{d['N_ENCL']} ({d['P_cx_migration']})**"],
        ["Infection sur matériel"] + [_cell("cx_infection", k, False) for k in KEYS] + [f"**{total('cx_infection')}/{d['N_ENCL']} ({d['P_cx_infection']})**"],
        ["Patients réopérés"] + [_cell("cx_reintervention", k, False) for k in KEYS] + [f"**{total('cx_reintervention')}/{d['N_ENCL']} ({d['P_cx_reintervention']})**"]]))
    s.append(f"![{fig.get('graphique05_techniques_complications', '')}](graphique05_techniques_complications.png)\n")
    for nom in ("planche06_embrochage_enclouage_A", "planche10_postop_serieB", "planche11_radio_serieC", "planche12_serieC_cranes_suivi"):
        if nom in fig: s.append(f"![{fig[nom]}]({nom}.jpg)\n")
    s += ["### V. Évolution", "", "**Tableau R8 : Évolution fonctionnelle (autonomie à la marche)**", ""]
    s.append(_tab(["Résultat", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Marche autonome (bon résultat)", "evo_autonome"), _ligne("Marche avec aide (résultat moyen)", "evo_aide"),
        _ligne("Non autonome (mauvais résultat)", "evo_non")]))
    s.append(f"![{fig.get('graphique06_evolution', '')}](graphique06_evolution.png)\n")
    s += ["### VI. Les six observations de la série C", "", "**Tableau R9 : Observations individuelles de la série C**", ""]
    s.append(_tab(["Patient", "Début", "Famille", "Signes cliniques", "Bisphosphonates", "Chirurgie", "Évolution"], D.CAS_C))
    return "\n".join(s) + "\n"


def resumes():
    d = D.stats_globales()
    fr = (f"## RÉSUMÉS\n\n### Résumé\n\nCe travail regroupe trois séries rétrospectives (Marrakech, 12 cas ; Oujda, 5 et 6 cas) portant sur l’ostéogenèse "
          f"imparfaite de l’enfant. L’effectif est de {d['N']} enfants ({total('garcons')} garçons, {d['FILLES']} filles), d’âge moyen à la chirurgie d’environ "
          f"{d['AGE_CHIR_TXT']}. Des antécédents familiaux étaient présents chez {d['P_atcd_familiaux']} des enfants. Tous avaient des fractures du fémur "
          f"({d['FX_MOY_TXT']} fractures en moyenne) et {d['P_deformations']} des déformations. Les bisphosphonates ont été administrés à {d['T_bp_traites']} enfants "
          f"(fractures : {d['BP_AVANT']} avant, {d['BP_APRES']} après). {d['T_encl']} enfants ont eu un enclouage télescopique (migration {d['P_cx_migration']}, "
          f"fracture sur matériel {d['P_cx_fracture']}, infection {d['P_cx_infection']}). À la fin du suivi, {d['P_evo_autonome']} marchaient sans aide.\n")
    en = (f"### Summary\n\nThis work pools three retrospective series (Marrakech, 12 cases; Oujda, 5 and 6 cases) on osteogenesis imperfecta in children. "
          f"There were {d['N']} children ({total('garcons')} boys, {d['FILLES']} girls), with a mean age at surgery of about {d['AGE_CHIR']:.1f} years. "
          f"All had femoral fractures and {d['P_deformations']} had bone deformities. Bisphosphonates were given to {d['T_bp_traites']} children (fractures: "
          f"{d['BP_AVANT']} before, {d['BP_APRES']} after). {d['T_encl']} children underwent telescopic rodding. At follow-up, {d['P_evo_autonome']} walked independently.\n")
    return fr + "\n" + en


def _fig(fig, nom, ext="png"):
    return f"![{fig.get(nom, '')}]({nom}.{ext})\n" if nom in fig else ""


def resultats(fig):
    """Chapitre Résultats complet : tableaux calculés + commentaires + figures."""
    d = D.stats_globales()
    N = d["N"]
    s = ["## RÉSULTATS ET ANALYSE", "", "### I. Données épidémiologiques", "", "#### A. Âge", "",
         "L’âge est un élément épidémiologique et pronostique important, car il conditionne la technique chirurgicale possible et l’évolution des déformations. "
         "Les modes de mesure diffèrent d’une série à l’autre (première consultation pour la série A, acte chirurgical pour les séries B et C), ce qui limite la comparaison directe.", "",
         "**Tableau R1 : Âge des patients selon les séries**", ""]
    s.append(_tab(["Série", "Âge moyen", "Extrêmes", "Moment de la mesure"], [
        ["A (n = 12)", "4 ans 8 mois", "9 jours – 11 ans", "Première consultation"],
        ["A (n = 12)", "5 ans 1 mois", "3 – 8 ans", "Acte chirurgical"],
        ["B (n = 5)", "8 ans 9 mois", "5 – 12 ans", "Première consultation et première intervention"],
        ["C (n = 6)", "9 ans 7 mois", "5 – 13 ans", "Acte chirurgical"],
        [f"**Ensemble (n = {N})**", f"**≈ {d['AGE_CHIR_TXT']}**", "3 – 13 ans", "Acte chirurgical (moyenne pondérée)"]]))
    s += ["#### B. Sexe et origine", "",
          f"L’effectif comprend **{total('garcons')} garçons ({fmt_pct(pct(total('garcons'), N))})** et **{d['FILLES']} filles ({d['P_FILLES']})**, soit un sex-ratio de "
          f"{total('garcons') / d['FILLES']:.1f}".replace(".", ",") + ". La répartition est très différente d’une série à l’autre : la série A est à nette prédominance féminine "
          "(10 filles et 2 garçons, soit 83 % de filles) alors que les séries B et C ne comportent que des garçons (5 sur 5 et 6 sur 6). Seule la série C renseigne l’origine géographique : "
          "4 patients d’origine urbaine (66,7 %) et 2 d’origine rurale (33,3 %).", "",
          "#### C. Antécédents familiaux et consanguinité", "",
          "**Tableau R2 : Antécédents familiaux d’OI, consanguinité et circonstances de découverte**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Cas similaires dans la famille", "atcd_familiaux"), _ligne("Consanguinité", "consanguinite"),
        _ligne("Révélation par des fractures", "revel_fractures"), _ligne("Révélation par des déformations", "revel_deformations"),
        _ligne("Révélation par une boiterie", "revel_boiterie")]))
    s += ["Dans la série A, les cas familiaux comprenaient un frère atteint, un père atteint, et deux sœurs, un oncle et une tante paternels atteints ; dans la série B, un frère atteint, "
          "et un père, un frère, un oncle et un cousin paternels atteints ; dans la série C, un frère, un père et deux sœurs, et un père, un frère, des oncles et des cousins paternels. "
          "Dans la série C, des fausses couches ont été rapportées dans trois familles et une mort-née dans une famille ; une cécité congénitale bilatérale a été notée chez deux frères d’un patient "
          "(consanguinité du 2e degré). Aucun cas n’a été diagnostiqué en période anténatale.", "",
          "#### D. Circonstances de découverte et autonomie initiale", "",
          f"Les fractures ont révélé la maladie chez {d['F_revel_fractures']} des enfants, les déformations des membres inférieurs chez {d['F_revel_deformations']} et une boiterie chez un enfant. "
          "Seule la série B précise l’autonomie avant la prise en charge : 2 patients non autonomes (40 %), 2 patients marchant avec aide (40 %) et 1 patient autonome (20 %).", "",
          "#### E. Représentation graphique", "",
          "Les figures suivantes résument les principales données épidémiologiques et cliniques. Elles permettent de visualiser l’hétérogénéité des séries (sex-ratio, antécédents familiaux) "
          "et la constance de certains signes (atteinte fémorale, déformations).", "", _fig(fig, "graphique01_epidemiologie"),
          "La première figure met en évidence l’absence de dominance d’un sexe dans l’effectif global, qui masque une répartition très contrastée entre les séries, la fréquence croissante des antécédents familiaux "
          "d’une série à l’autre (25 %, 40 %, 50 %), compatible avec la transmission autosomique dominante, et la place centrale des fractures comme mode de révélation.", ""]
    s += ["### II. Données cliniques", "", "#### A. Signes squelettiques", "",
          f"Tous les enfants ont présenté des fractures multiples. Le nombre moyen de fractures par patient est de 7 (2 à 12) dans la série A, de 7,2 (3 à 20) dans la série B et de 11 (5 à 20) avant l’admission dans la série C, "
          f"soit une moyenne pondérée d’environ **{d['FX_MOY_TXT']} fractures par patient**. Dans la série A, deux sœurs jumelles atteintes ont présenté respectivement 4 et 12 fractures, illustrant la variabilité intrafamiliale.", "",
          "**Tableau R3 : Siège des fractures et signes squelettiques selon les patients**", ""]
    s.append(_tab(["Siège / signe", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Fémur", "fx_femur"), _ligne("Tibia", "fx_tibia"), _ligne("Avant-bras", "fx_avant_bras"),
        _ligne("Humérus", "fx_humerus"), _ligne("Côtes", "fx_cotes"), _ligne("Association fémur-tibia", "fx_femur_tibia"),
        _ligne("Déformations osseuses", "deformations"), _ligne("Petite taille (< -2 DS)", "petite_taille"),
        _ligne("Hyperlaxité ligamentaire", "hyperlaxite")]))
    s += ["Les déformations étaient présentes chez 12/12 patients de la série A (toutes aux membres inférieurs, dont 3 patients avec atteinte des quatre membres), chez 4/5 de la série B (12 déformations au total, "
          "soit 2,4 par malade) et chez 5/6 de la série C (3 aux membres inférieurs, 1 aux quatre membres, 1 aux membres inférieurs avec scoliose). La petite taille n’est pas renseignée dans la série C.", "",
          "#### B. Signes extra-squelettiques", "", "**Tableau R4 : Signes extra-squelettiques et classification de Sillence**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Sclérotiques bleutées", "sclerotiques"), _ligne("Dentinogenèse imparfaite", "di"), _ligne("Surdité", "surdite"),
        _ligne("Sillence type I (légère)", "sillence_I"), _ligne("Sillence type III (sévère)", "sillence_III"), _ligne("Sillence type IV (modérée)", "sillence_IV")]))
    s += ["Aucune forme létale (type II) n’est incluse, ce qui est attendu puisque le critère d’inclusion est le traitement chirurgical d’enfants survivants. La recherche de marqueurs génétiques n’a pas été réalisée, "
          "ce qui rend la détermination du type clinique approximative.", "",
          _fig(fig, "graphique02_signes_cliniques"),
          "Cette figure illustre la prédominance de l’atteinte des membres inférieurs : le fémur est fracturé chez tous les enfants et le tibia chez plus des deux tiers, alors que les membres supérieurs sont moins souvent touchés. "
          "Elle reflète les contraintes mécaniques de la marche et justifie que la chirurgie préventive cible d’abord le fémur et le tibia.", "",
          _fig(fig, "graphique03_sillence_radiologie"),
          "Les trois séries comportent à la fois des formes légères (type I), intermédiaires (type IV) et sévères (type III), avec une part croissante de formes sévères dans les séries d’Oujda (40 % et 50 %) par rapport à celle de Marrakech (16,7 %), "
          "compatible avec un recrutement plus tardif des enfants d’Oujda.", "",
          "### III. Données radiologiques", "",
          "Les signes radiologiques principaux sont l’ostéopénie, les fractures et les déformations osseuses. Ils résultent de la fragilité constitutionnelle de la trame collagénique, aggravée par l’immobilisation prolongée et la sous-utilisation musculaire. "
          "La densitométrie osseuse n’a été réalisée chez aucun patient des séries A et C.", "", "**Tableau R5 : Signes radiologiques**", ""]
    s.append(_tab(["Signe", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Fractures", "rx_fractures"), _ligne("Déformations", "rx_deformations"), _ligne("Ostéopénie", "rx_osteopenie"),
        _ligne("Bandes métaphysaires denses", "rx_bandes"), _ligne("Calcifications « pop-corn »", "rx_popcorn")]))
    s += ["Un enfant de la série C présentait des os wormiens à la radiographie du crâne. Les clichés suivants illustrent la triade radiologique de l’OI : os hypertransparent à corticale mince, incurvation en arc de l’os long et fractures à différents stades d’évolution. "
          "L’incurvation du fémur à concavité postéro-interne (« en crosse ») traduit l’action des muscles adducteurs et ischio-jambiers sur un os fragile ; les calcifications « pop-corn » siègent au voisinage des plaques de croissance du genou ; les bandes métaphysaires denses marquent chaque cure de bisphosphonates.", ""]
    for nom in ("planche03_radio_serieA", "planche04_radio_serieB", "planche05_crane_os_longs"):
        s.append(_fig(fig, nom, "jpg"))
    s += ["### IV. Données thérapeutiques", "", "#### A. Traitement médical par bisphosphonates", "",
          f"Les bisphosphonates ont été administrés à **{frac('bp_traites')}** des enfants (pamidronate intraveineux). Le nombre moyen de cures est de 5,8 (3 à 11) dans la série A, de 2 dans la série B et de 7 (2 à 17) dans la série C. "
          f"Le nombre total de fractures est passé de **{d['BP_AVANT']} à {d['BP_APRES']}** (réduction de {d['BP_REDUC']}), soit de 7,6 à 1,6 fracture par enfant en moyenne ; il s’agit d’une comparaison brute avant/après, sans tenir compte de la durée d’observation de chaque période.", "",
          "**Tableau R6 : Bisphosphonates et fractures avant/après traitement**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Enfants traités", "bp_traites"), _ligne("Fractures avant traitement", "bp_fx_avant", False),
        _ligne("Fractures après traitement", "bp_fx_apres", False)]))
    s += ["**Tableau R6 bis : Évolution du nombre de fractures sous bisphosphonates (série A)**", ""]
    s.append(_tab(["Patient", "Âge (ans)", "Sexe", "Type de Sillence", "Cures", "Fractures avant", "Fractures après"],
                  [[1, 4, "F", "IV", 5, 4, 0], [2, 8, "M", "IV", 6, 4, 1], [3, 6, "F", "III", 6, 5, 1], [4, 9, "F", "IV", 11, 5, 0], [5, 11, "F", "III", 3, 10, 4]]))
    s += [_fig(fig, "graphique04_bisphosphonates"),
          "La réduction du nombre de fractures est observée dans chacune des trois séries et chez chacun des cinq enfants de la série A, à des degrés divers : l’enfant n° 5, qui avait présenté 10 fractures avant traitement, en a encore eu 4 après trois cures seulement, "
          "ce qui rappelle que l’effet est cumulatif et dépend du nombre de cures.", "",
          "#### B. Traitement chirurgical", "",
          f"Les {N} enfants ont été opérés : **{d['T_encl']} par enclouage télescopique ({d['P_encl']})** et {total('embr_seul')} par embrochage exclusif. Dans la série B, 14 interventions ont été réalisées chez les 5 patients (2,8 par patient), "
          "dont 9 sur le fémur (6 par enclouage de Fassier-Duval et 3 par embrochage élastique stable) et 5 sur le tibia. Dans la série C, des broches de Métaizeau de calibres 25, 30, 35 et 40 ont été utilisées.", "",
          "**Tableau R7 : Techniques chirurgicales et complications de l’enclouage télescopique**", ""]
    s.append(_tab(["Variable", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Enclouage télescopique", "encl", False), _ligne("Embrochage exclusif", "embr_seul", False),
        ["Fracture sur matériel"] + [_cell("cx_fracture", k, False) for k in KEYS] + [f"**{total('cx_fracture')}/{d['N_ENCL']} ({d['P_cx_fracture']})**"],
        ["Migration du matériel"] + [_cell("cx_migration", k, False) for k in KEYS] + [f"**{total('cx_migration')}/{d['N_ENCL']} ({d['P_cx_migration']})**"],
        ["Infection sur matériel"] + [_cell("cx_infection", k, False) for k in KEYS] + [f"**{total('cx_infection')}/{d['N_ENCL']} ({d['P_cx_infection']})**"],
        ["Patients réopérés"] + [_cell("cx_reintervention", k, False) for k in KEYS] + [f"**{total('cx_reintervention')}/{d['N_ENCL']} ({d['P_cx_reintervention']})**"]]))
    s += [_fig(fig, "planche06_embrochage_enclouage_A", "jpg"),
          "L’embrochage consiste à introduire une ou deux broches dans le canal médullaire pour armer l’os, sans accompagner la croissance ; l’enclouage télescopique utilise un clou en deux parties emboîtées, fixées à chaque extrémité de l’os, dont la longueur augmente avec la croissance. "
          "La migration de la pièce en T est la complication la plus spécifique du clou de Bailey-Dubow.", "",
          _fig(fig, "graphique05_techniques_complications"),
          "L’enclouage télescopique est la technique dominante dans les trois séries, mais chaque série a conservé une part d’embrochage, en général chez le jeune enfant ou lorsque le calibre médullaire ne permettait pas encore un clou télescopique. "
          "Les complications de l’enclouage sont fréquentes mais n’ont pas remis en cause l’intérêt de la technique.", "",
          "#### C. Résultats postopératoires détaillés", "",
          "**Embrochage.** Dans la série A (1 patient), une fracture sur matériel avec cassure de broche, une reprise et une pseudarthrose après la deuxième intervention ont été notées. Dans la série B, une infection avec gêne due à la broche a été observée. "
          "Dans la série C (6 patients), 2 fractures sur matériel, 1 déformation de broche après traumatisme minime et 5 patients réopérés (3 patients 1 reprise, 1 patient 3 reprises, 1 patient 7 reprises) ont été rapportés, ainsi que deux cas de raideur du genou. "
          "Dans cette série, le nombre de fractures avant et après embrochage était de 54 puis 16, et le nombre de déformations passait de 5 à 1.", "",
          "**Enclouage télescopique.** Dans la série A (11 patients, 15 os), on note 3 fractures sur matériel, 4 migrations (2 ouvertures de la pièce en T, 2 migrations de clou), 1 infection et 3 patients réopérés (2 repositionnements du clou fémoral, 1 changement de matériel tibial). "
          "Dans la série B (3 patients, 6 fémurs), aucune refracture ni réintervention, mais un défaut de coulissement. Dans la série C (5 patients), le nombre de fractures est passé de 58 à 3 et les 4 déformations préexistantes ont été corrigées ; une migration (à deux reprises), une infection et une fracture sur matériel ont été notées. "
          "Aucune série n’a rapporté de retentissement du clou sur la croissance.", "",
          _fig(fig, "planche10_postop_serieB", "jpg"),
          "Les radiographies postopératoires montrent le résultat attendu après correction des déformations : axe diaphysaire rectiligne, clou occupant toute la hauteur de l’os et fixé aux deux extrémités.", "",
          "#### D. Rééducation", "",
          "Dans la série B, 3 patients sur 5 (60 %) ont bénéficié d’une rééducation ; dans la série C, une rééducation postopératoire a été instituée chez les six patients ; elle n’est pas quantifiée dans la série A.", "",
          "### V. Évolution", "", "**Tableau R8 : Évolution fonctionnelle (autonomie à la marche)**", ""]
    s.append(_tab(["Résultat", "Série A", "Série B", "Série C", "Total"], [
        _ligne("Marche autonome (bon résultat)", "evo_autonome"), _ligne("Marche avec aide (résultat moyen)", "evo_aide"),
        _ligne("Non autonome (mauvais résultat)", "evo_non")]))
    s += ["Pour la série C, les chiffres retenus sont ceux de la synthèse des résultats de la thèse source ; ses observations individuelles décrivent plutôt 2 patients autonomes, 4 marchant avec aide et aucun non autonome. "
          "Dans la série B, l’autonomie est passée de 20 % avant la prise en charge à 60 % après.", "",
          _fig(fig, "graphique06_evolution"),
          f"La proportion d’enfants autonomes est de {d['P_evo_autonome']} pour l’ensemble, avec une forte variabilité entre les séries (de 16,7 % à 60 %) qui reflète la gravité initiale, l’âge à l’intervention et la qualité de la rééducation. "
          "Dans la série C, l’enclouage télescopique a fait passer le nombre de fractures de 58 à 3 chez cinq enfants, alors que l’embrochage seul l’a fait passer de 54 à 16 chez six enfants.", "",
          "### VI. Observations détaillées de la série C", "",
          "La thèse source de la série C présente six observations individuelles, résumées ci-dessous.", "", "**Tableau R9 : Les six observations de la série C**", ""]
    s.append(_tab(["Patient", "Début", "Famille", "Signes cliniques", "Bisphosphonates", "Chirurgie", "Évolution"], D.CAS_C))
    s += [_fig(fig, "planche11_radio_serieC", "jpg"), _fig(fig, "planche12_serieC_cranes_suivi", "jpg"),
          "Ces observations illustrent la diversité de l’expression de la maladie et de la prise en charge : âge de début de 1 mois à 4 ans, atteinte variable des os longs, nombre de réinterventions élevé après embrochage et complications liées au matériel "
          "(infection, migration du clou) qui font de la surveillance rapprochée une nécessité.", ""]
    return "\n".join(s) + "\n"


LIBELLES = {
    "garcons": "Garçons", "atcd_familiaux": "Antécédents familiaux d’OI", "consanguinite": "Consanguinité",
    "revel_fractures": "Révélation par fractures", "revel_deformations": "Révélation par déformations", "revel_boiterie": "Révélation par boiterie",
    "fx_femur": "Fractures du fémur", "fx_tibia": "Fractures du tibia", "fx_avant_bras": "Fractures de l’avant-bras", "fx_humerus": "Fractures de l’humérus",
    "fx_cotes": "Fractures des côtes", "fx_femur_tibia": "Association fémur-tibia", "deformations": "Déformations osseuses", "petite_taille": "Petite taille",
    "hyperlaxite": "Hyperlaxité ligamentaire", "sclerotiques": "Sclérotiques bleutées", "di": "Dentinogenèse imparfaite", "surdite": "Surdité",
    "sillence_I": "Sillence type I", "sillence_III": "Sillence type III", "sillence_IV": "Sillence type IV",
    "rx_fractures": "Radiographie : fractures", "rx_deformations": "Radiographie : déformations", "rx_osteopenie": "Radiographie : ostéopénie",
    "rx_bandes": "Radiographie : bandes métaphysaires denses", "rx_popcorn": "Radiographie : calcifications « pop-corn »",
    "bp_traites": "Enfants traités par bisphosphonates", "bp_fx_avant": "Fractures avant bisphosphonates", "bp_fx_apres": "Fractures après bisphosphonates",
    "encl": "Enclouage télescopique", "embr_seul": "Embrochage exclusif", "cx_fracture": "Fracture sur matériel (enclouage)",
    "cx_migration": "Migration du matériel (enclouage)", "cx_infection": "Infection sur matériel (enclouage)", "cx_reintervention": "Patients réopérés (enclouage)",
    "evo_autonome": "Évolution : marche autonome", "evo_aide": "Évolution : marche avec aide", "evo_non": "Évolution : non autonome",
}


def donnees_annexe():
    lignes = []
    for cle, lib in LIBELLES.items():
        v = V[cle]
        lignes.append([lib] + ["n. r." if x is None else x for x in v] + [total(cle)])
    return ("### Annexe 7 : Données agrégées utilisées pour les calculs\n\n"
            "Valeurs publiées dans les trois thèses sources (n. r. = non renseigné). Ces valeurs sont celles du fichier `these_app/donnees.py` ; "
            "toute modification de ce fichier est répercutée dans les tableaux, graphiques et résumés.\n\n"
            + _tab(["Variable", "Série A (n = 12)", "Série B (n = 5)", "Série C (n = 6)", "Total"], lignes))


SERMENT = """## SERMENT D’HIPPOCRATE

Au moment d’être admis à devenir membre de la profession médicale, je m’engage solennellement à consacrer ma vie au service de l’humanité.

Je garderai à mes maîtres le respect et la reconnaissance qui leur sont dus.

Je pratiquerai ma profession avec conscience et dignité. La santé de mes malades sera mon premier but.

Je ne trahirai pas les secrets qui me seront confiés.

Je maintiendrai par tous les moyens en mon pouvoir l’honneur et les nobles traditions de la profession médicale.

Les médecins seront mes frères.

Aucune considération de religion, de nationalité, de race, aucune considération politique et sociale ne s’interposera entre mon devoir et mon patient.

Je maintiendrai strictement le respect de la vie humaine dès sa conception.

Même sous la menace, je n’userai pas de mes connaissances médicales d’une façon contraire aux lois de l’humanité.

Je m’y engage librement et sur mon honneur.
"""

DEDICACES = """## DÉDICACES

[À compléter par le candidat.]

## REMERCIEMENTS

[À compléter par le candidat : directeur de thèse, président et membres du jury, équipes des services concernés, famille.]
"""


def listes(blocs, fig_dir):
    import os, re
    figs, tabs = [], []
    for _, md in blocs:
        for ligne in md.split("\n"):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", ligne.strip())
            if m and os.path.exists(os.path.join(fig_dir, m.group(2))):
                figs.append(m.group(1))
            m = re.match(r"\*\*(Tableau [^:*]+?) : (.+?)\*\*\s*$", ligne.strip())
            if m:
                tabs.append(f"{m.group(1)} : {m.group(2)}")
    lf = "## LISTE DES FIGURES\n\n" + "\n".join(f"- Figure {i} : {t}" for i, t in enumerate(figs, 1)) + "\n"
    lt = "## LISTE DES TABLEAUX\n\n" + "\n".join(f"- {t}" for t in tabs) + "\n"
    return lf, lt
