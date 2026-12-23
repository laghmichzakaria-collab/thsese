"""Génération de la thèse de synthèse à partir d'un nombre quelconque de PDF (profil « auto »)."""
import os, re
from PIL import Image
from . import indicateurs as IND, resume_auto as RA

NOMS_IND = {"nb_cas": "Nombre de cas", "age_moyen_ans": "Âge moyen (ans)", "masculin": "Sexe masculin", "feminin": "Sexe féminin",
            "sex_ratio": "Sex-ratio", "recul_mois": "Recul moyen (mois)", "periode": "Période d’étude",
            "atcd_familiaux_pct": "Antécédents familiaux (%)", "complications_pct": "Complications (%)",
            "infection_pct": "Infection (%)", "autonomie_pct": "Autonomie (%)"}


def _tab(entetes, lignes):
    sortie = ["| " + " | ".join(entetes) + " |", "|" + "---|" * len(entetes)]
    for l in lignes:
        sortie.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in l) + " |")
    return "\n".join(sortie) + "\n"


def planche(images, chemin, largeur=1500, par_ligne=3, hauteur=520, gap=10):
    ims = [Image.open(p["chemin"] if isinstance(p, dict) else p).convert("RGB") for p in images]
    lignes = [ims[i:i + par_ligne] for i in range(0, len(ims), par_ligne)]
    rows = []
    for r in lignes:
        sc = [im.resize((max(1, int(im.width * hauteur / im.height)), hauteur)) for im in r]
        tot = sum(s.width for s in sc) + gap * (len(sc) - 1)
        if tot > largeur:
            k = largeur / tot; sc = [s.resize((max(1, int(s.width * k)), max(1, int(s.height * k)))) for s in sc]
        rows.append(sc)
    H = sum(max(s.height for s in r) for r in rows) + gap * (len(rows) - 1)
    P = Image.new("RGB", (largeur, H), "white"); y = 0
    for r in rows:
        tot = sum(s.width for s in r) + gap * (len(r) - 1); x = (largeur - tot) // 2
        for s in r:
            P.paste(s, (x, y)); x += s.width + gap
        y += max(s.height for s in r) + gap
    P.save(chemin, quality=82)
    return chemin


def _echantillon(images, n):
    if len(images) <= n:
        return images
    pas = len(images) / n
    return [images[int(i * pas)] for i in range(n)]


def planches_source(src, idx, dossier_fig, par_planche=6, max_planches=2):
    res = []
    imgs = _echantillon(src.images, par_planche * max_planches)
    for k in range(0, len(imgs), par_planche):
        lot = imgs[k:k + par_planche]
        if not lot:
            continue
        nom = f"planche_S{idx + 1}_{k // par_planche + 1}.jpg"
        planche(lot, os.path.join(dossier_fig, nom))
        pages = sorted({i["page"] for i in lot})
        legendes = [l["texte"] for l in src.legendes if l["page"] in pages][:2]
        leg = f"Images extraites de la source {idx + 1} (« {src.nom} », pages {pages[0]} à {pages[-1]})."
        if legendes:
            leg += " Légendes d’origine : " + " ; ".join(l[:110] for l in legendes) + "."
        res.append((nom, leg))
    return res


def titre_auto(sources):
    mots = RA.mots_cles([s.titre for s in sources if s.titre], 4)
    return ("Synthèse de " + str(len(sources)) + " travaux : " + ", ".join(mots)) if mots else f"Synthèse de {len(sources)} travaux"


def construire(sources, cumul, titre, fig_dir, graph_cas=None, md_pubmed="", pubmed_note=""):
    """Retourne la liste de (nom, markdown) des chapitres."""
    N = len(sources)
    blocs = []
    total_cas = cumul["nb_cas_total"]
    blocs.append(("00_note.md",
                  f"> **Note sur l’origine des données.** Cette thèse de synthèse a été générée automatiquement à partir de {N} document(s) PDF fournis. "
                  "Les valeurs chiffrées et les extraits sont détectés par analyse du texte : ils doivent être vérifiés dans les documents d’origine. "
                  "Les auteurs et encadrants des travaux sources doivent être cités et crédités, et le regroupement validé par le directeur de thèse."))
    mots = ", ".join(RA.mots_cles([s.texte[:20000] for s in sources], 6))
    blocs.append(("01_introduction.md",
                  f"## INTRODUCTION\n\nCe travail rassemble et compare {N} travaux universitaires (thèses ou mémoires) fournis sous forme de documents PDF "
                  f"({sum(s.n_pages for s in sources)} pages au total). Les termes les plus fréquents de ces documents sont : {mots}.\n\n"
                  "L’exploitation isolée de chaque document est limitée par la taille des effectifs, les différences de méthode et de période. "
                  "Le regroupement permet de décrire l’ensemble des données, de repérer les convergences et les divergences entre les sources, "
                  "et de situer les résultats par rapport aux publications les plus récentes de PubMed.\n\n"
                  "**Objectifs :** (1) présenter chaque source et ses principaux résultats ; (2) cumuler les indicateurs communs lorsqu’ils sont détectables ; "
                  "(3) comparer les sources ; (4) actualiser la discussion avec la littérature récente.\n"))
    lig = [[i + 1, s.titre[:90] or s.nom, s.auteur or "n. r.", s.annee or "n. r.", s.n_pages, len(s.sections), len(s.images)]
           for i, s in enumerate(sources)]
    blocs.append(("02_methodes.md",
                  "## MATÉRIEL ET MÉTHODES\n\n### I. Sources analysées\n\n**Tableau M1 : Documents sources**\n\n"
                  + _tab(["N°", "Titre détecté", "Auteur détecté", "Année", "Pages", "Sections détectées", "Images extraites"], lig)
                  + "\n### II. Méthode d’analyse\n\nChaque PDF est lu automatiquement : extraction du texte, détection des sections (introduction, méthodes, résultats, discussion, conclusion), "
                  "extraction des images et des légendes de figures, puis détection d’indicateurs chiffrés (nombre de cas, âge moyen, sexe, recul, période, pourcentages associés à des mots-clés). "
                  "Les résumés sont des extraits de phrases sélectionnées automatiquement selon leur représentativité. Les indicateurs cumulés sont calculés lorsqu’ils sont détectés dans les sources : "
                  "total des cas, moyenne pondérée de l’âge, effectifs par sexe.\n\n"
                  "### III. Limites de la méthode\n\nLa détection est automatique et peut se tromper (titre, auteur, valeurs ambiguës). Un PDF scanné sans couche texte n’est pas exploitable sans OCR. "
                  "Un même patient peut figurer dans plusieurs sources (chevauchement) : ce risque doit être vérifié manuellement.\n"))
    # résultats
    r = ["## RÉSULTATS ET ANALYSE", "", "### I. Indicateurs cumulés", ""]
    for i, j in cumul.get("doublons", {}).items():
        r.append(f"**Avertissement :** la source {i + 1} a le même nombre de cas et la même période d’étude que la source {j + 1} ; elle est probablement redondante (même série ou extrait) et a été exclue du cumul.")
        r.append("")
    if total_cas:
        r.append(f"Les sources dans lesquelles le nombre de cas a été détecté totalisent **{total_cas} cas**"
                 + (f", d’âge moyen pondéré **{cumul['age_moyen_pondere']:.1f} ans**".replace(".", ",") if cumul["age_moyen_pondere"] else "")
                 + (f", dont {cumul['masculin']} de sexe masculin et {cumul['feminin']} de sexe féminin" if cumul["masculin"] or cumul["feminin"] else "") + ".")
    else:
        r.append("Le nombre de cas n’a pas pu être détecté automatiquement ; les valeurs sont à saisir manuellement.")
    r += ["", "**Tableau R1 : Indicateurs détectés par source**", ""]
    cles = [k for k in NOMS_IND if any(k in s.indicateurs for s in sources)]
    lignes = []
    for k in cles:
        lignes.append([NOMS_IND[k]] + [(f"{s.indicateurs[k]['valeur']:g}".replace(".", ",") if isinstance(s.indicateurs[k]["valeur"], (int, float)) else s.indicateurs[k]["valeur"]) + f" (p. {s.indicateurs[k]['page']})"
                                        if k in s.indicateurs else "n. d." for s in sources])
    r.append(_tab(["Indicateur"] + [f"Source {i + 1}" for i in range(N)], lignes) if lignes else "Aucun indicateur détecté.\n")
    if graph_cas:
        r += [f"![Nombre de cas par source (détecté automatiquement).]({graph_cas})", ""]
    r += ["### II. Résultats par source", ""]
    for i, s in enumerate(sources):
        r += [f"#### Source {i + 1} : {s.titre or s.nom}", "",
              f"*{s.auteur or 'auteur non détecté'}, {s.annee or 'année non détectée'}, {s.n_pages} pages.*", ""]
        for cle, lib in (("resume", "Résumé"), ("resultats", "Principaux résultats"), ("conclusion", "Conclusion de la source")):
            t = s.sections.get(cle)
            if t:
                r += [f"**{lib} (extraits).** {RA.resumer(t, n=4)}", ""]
        if not s.sections:
            r += [f"**Extraits du document.** {RA.resumer(s.texte[:30000], n=5)}", ""]
        if s.indicateurs:
            r += [f"**Tableau R{i + 2} : Indicateurs détectés dans la source {i + 1}**", "",
                  _tab(["Indicateur", "Valeur", "Page", "Contexte"],
                       [[NOMS_IND[k], v["valeur"], v["page"], v["extrait"][:140]] for k, v in s.indicateurs.items() if k in NOMS_IND])]
        for nom, leg in s.planches:
            r += [f"![{leg}]({nom})", ""]
    blocs.append(("03_resultats.md", "\n".join(r) + "\n"))
    # discussion
    d = ["## DISCUSSION", "", "### I. Comparaison des sources", ""]
    comp = []
    for k in ("nb_cas", "age_moyen_ans", "recul_mois", "atcd_familiaux_pct", "autonomie_pct", "complications_pct", "infection_pct"):
        v = [(i + 1, s.indicateurs[k]["valeur"]) for i, s in enumerate(sources) if k in s.indicateurs and isinstance(s.indicateurs[k]["valeur"], (int, float))]
        if len(v) >= 2:
            mn, mx = min(v, key=lambda x: x[1]), max(v, key=lambda x: x[1])
            comp.append(f"- **{NOMS_IND[k]}** : de {mn[1]:g} (source {mn[0]}) à {mx[1]:g} (source {mx[0]}), sur {len(v)} sources renseignées.")
    d += (comp if comp else ["Les indicateurs détectés ne sont pas assez nombreux pour une comparaison chiffrée automatique."]) + [""]
    d += ["### II. Points de convergence et de divergence", "",
          "La comparaison automatique ne remplace pas l’analyse du contenu : les définitions, périodes d’inclusion et critères de jugement doivent être confrontés dans les documents d’origine avant toute interprétation. "
          "Les écarts importants d’un indicateur d’une source à l’autre peuvent traduire une différence réelle (population, traitement, recul) ou un artefact de détection.", "",
          "### III. Limites de l’étude", "",
          "- Données agrégées détectées automatiquement, à vérifier.\n- Hétérogénéité des sources (définitions, périodes, critères).\n- Risque de doublons de patients entre sources.\n- Pas d’analyse statistique inférentielle.\n"]
    blocs.append(("04_discussion.md", "\n".join(d)))
    if md_pubmed:
        blocs.append(("05_pubmed.md", md_pubmed))
    elif pubmed_note:
        blocs.append(("05_pubmed.md", "## ACTUALISATION PUBMED\n\n" + pubmed_note + "\n"))
    concl = (f"## CONCLUSION\n\nCette synthèse regroupe {N} source(s)" + (f" et {total_cas} cas détectés" if total_cas else "")
             + ". Elle fournit une vue d’ensemble des indicateurs communs et une comparaison avec les publications récentes de PubMed. "
             "Les chiffres issus de la détection automatique doivent être validés ; la version finale de la thèse doit être relue, complétée et corrigée par le candidat et son directeur.\n")
    blocs.append(("06_conclusion.md", concl))
    bib = ["## BIBLIOGRAPHIE", "", "**Sources analysées**", ""]
    for i, s in enumerate(sources, 1):
        bib.append(f"{i}. {s.auteur or 'Auteur non détecté'}. {s.titre or s.nom}. {s.annee or 's. d.'}. Document PDF, {s.n_pages} pages.")
    blocs.append(("08_bibliographie.md", "\n".join(bib) + "\n\nLes références PubMed [P1…Pn] figurent à la fin du chapitre « Actualisation PubMed ».\n"))
    ann = ["## ANNEXES", "", "### Annexe 1 : Légendes de figures détectées", ""]
    for i, s in enumerate(sources, 1):
        ann.append(f"**Source {i}.** " + (" ; ".join(f"Fig. {l['numero']} (p. {l['page']}) : {l['texte'][:90]}" for l in s.legendes[:12]) or "aucune légende détectée."))
        ann.append("")
    blocs.append(("09_annexes.md", "\n".join(ann)))
    return blocs
