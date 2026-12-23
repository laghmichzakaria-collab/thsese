"""Orchestrateur : N PDF quelconques + recherche PubMed -> thèse (DOCX, HTML, Markdown)."""
import os, shutil, sys, traceback
from . import sources as SRC, indicateurs as IND, pubmed as PM, generique as GEN, graph_simple as GS, chapitres
from .export_html import md_vers_html


def _remplacer(md, stats):
    import re
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(stats.get(m.group(1), m.group(0))), md)


def generer(pdfs, sortie, titre="", requete="", annees=5, max_pubmed=25, tri="date", profil="auto",
            hors_ligne=False, email="", api_key="", interligne=1.5, taille=12, serment=False,
            formats=("docx", "html", "md"), log=print, transport=None):
    pdfs = [p for p in pdfs if p and os.path.exists(p)]
    if not pdfs:
        raise ValueError("Aucun PDF valide fourni.")
    sortie = os.path.abspath(sortie)
    img_dir, fig_dir, cache = (os.path.join(sortie, d) for d in ("_images", "figures", "_cache"))
    for d in (img_dir, fig_dir, cache):
        os.makedirs(d, exist_ok=True)

    # --- PubMed (premier, car indépendant des PDF)
    articles, infos, md_pubmed, note = [], None, "", ""
    if requete:
        try:
            articles, infos = PM.rechercher(requete, retmax=max_pubmed, annees=annees, tri=tri, email=email,
                                            api_key=api_key, cache_dir=cache, hors_ligne=hors_ligne, transport=transport, log=log)
            par_an, _, _ = PM.statistiques(articles)
            gnom = None
            if par_an:
                gnom = "graphique_pubmed_par_annee.png"
                GS.barres(sorted(par_an.items()), "Publications PubMed récupérées par année", os.path.join(fig_dir, gnom), "articles")
            md_pubmed = PM.chapitre_markdown(articles, infos, gnom)
        except PM.PubMedErreur as e:
            note = f"La recherche PubMed n’a pas pu être réalisée : {e}"
            log("PubMed : " + str(e))

    if profil == "oi3":
        return _profil_oi3(pdfs, sortie, md_pubmed or ("## ACTUALISATION PUBMED\n\n" + note + "\n" if note else ""),
                           fig_dir, interligne, taille, log)

    # --- sources quelconques
    log(f"Lecture de {len(pdfs)} PDF…")
    sources = []
    for i, p in enumerate(pdfs):
        try:
            s = SRC.charger(p, img_dir, i, log)
            s.indicateurs = IND.detecter(s)
            s.planches = GEN.planches_source(s, i, fig_dir)
            sources.append(s)
        except Exception as e:
            log(f"  Échec de lecture de {os.path.basename(p)} : {e}")
            if os.environ.get("THESE_DEBUG"):
                traceback.print_exc()
    if not sources:
        raise ValueError("Aucun PDF n’a pu être lu (fichiers protégés ou corrompus ?).")
    cumul = IND.cumuler(sources)
    graph_cas = None
    cas = [(f"Source {i + 1}", s.indicateurs["nb_cas"]["valeur"]) for i, s in enumerate(sources) if "nb_cas" in s.indicateurs]
    if cas:
        graph_cas = "graphique_cas_par_source.png"
        GS.barres(cas, "Nombre de cas détecté par source", os.path.join(fig_dir, graph_cas), "cas")
    titre = titre or GEN.titre_auto(sources)
    blocs = GEN.construire(sources, cumul, titre, fig_dir, graph_cas, md_pubmed, note)
    return _ecrire(blocs, titre, sortie, fig_dir, interligne, taille, serment, formats, log)


def _ecrire(blocs, titre, sortie, fig_dir, interligne, taille, serment, formats, log):
    blocs = sorted(blocs, key=lambda b: b[0])
    sorties = {}
    md_total = "\n\n".join(md for _, md in blocs)
    if "docx" in formats:
        try:
            from .docx_builder import Thesis
        except Exception as e:  # python-docx indisponible (ex. Android) : on garde HTML et Markdown
            log(f"Word indisponible ({e}) : export HTML et Markdown uniquement.")
            formats = tuple(f for f in formats if f != "docx") or ("html",)
    if "docx" in formats:
        t = Thesis(interligne=interligne, taille=taille)
        t.page_titre(titre.upper(), "Thèse de synthèse générée automatiquement",
                     ["Thèse présentée et soutenue publiquement le [date de soutenance]", "par [Nom et prénom du candidat]", "", "Jury : [à compléter]"])
        if serment:
            t.ajouter_markdown(chapitres.SERMENT, fig_dir, saut_avant_h2=False)
        t.table_des_matieres()
        lf, lt = chapitres.listes(blocs, fig_dir)
        t.ajouter_markdown(lf, fig_dir); t.ajouter_markdown(lt, fig_dir)
        for _, md in blocs:
            t.ajouter_markdown(md, fig_dir)
        chemin = os.path.join(sortie, "These_generee.docx")
        t.enregistrer(chemin); sorties["docx"] = chemin
        log(f"Word : {chemin} ({t.fig} figures)")
    if "html" in formats:
        chemin = os.path.join(sortie, "These_generee.html")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(md_vers_html(md_total, fig_dir, titre))
        sorties["html"] = chemin; log(f"HTML : {chemin}")
    if "md" in formats:
        chemin = os.path.join(sortie, "These_generee.md")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(md_total)
        sorties["md"] = chemin
    return sorties


def _profil_oi3(pdfs, sortie, md_pubmed, fig_dir, interligne, taille, log):
    """Profil historique : les 3 thèses sur l'ostéogenèse imparfaite (contenu détaillé de plus de 100 pages)."""
    import generer_these as G
    if len(pdfs) < 3:
        raise ValueError("Le profil « oi3 » nécessite les 3 thèses d’origine (A, B, C).")
    extra = [("05z_pubmed_live.md", md_pubmed)] if md_pubmed else []
    docx = G.generer({"A": pdfs[0], "B": pdfs[1], "C": pdfs[2]}, sortie, interligne, taille, None, log, blocs_extra=extra, fig_extra=fig_dir)
    return {"docx": docx}
