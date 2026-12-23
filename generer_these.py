#!/usr/bin/env python3
"""Générateur de thèse – Ostéogenèse imparfaite de l'enfant (étude de 23 cas).

Usage graphique :   python generer_these.py
Usage en ligne de commande :
    python generer_these.py --pdf-a these_marrakech.pdf --pdf-b Lafdil.pdf --pdf-c Marya.pdf --sortie sortie
    python generer_these.py --sortie sortie          (réutilise les images déjà extraites)
"""
import argparse, glob, os, re, shutil, sys, warnings
warnings.filterwarnings("ignore")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

from these_app import donnees as D, figures, chapitres
from these_app.extraction import extraire_images
from these_app.docx_builder import Thesis


def remplacer(texte, stats):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(stats.get(m.group(1), m.group(0))), texte)


def lire_contenu():
    """Fichiers de content/*.md, triés par nom (le préfixe numérique fixe l'ordre)."""
    res = {}
    for f in sorted(glob.glob(os.path.join(ICI, "content", "*.md"))):
        with open(f, encoding="utf-8") as fh:
            res[os.path.basename(f)] = fh.read()
    return res


def generer(pdfs=None, sortie="sortie", interligne=1.5, taille=12, donnees_json=None, log=print, blocs_extra=None, fig_extra=None):
    sortie = os.path.abspath(sortie)
    img_dir, fig_dir = os.path.join(sortie, "_images"), os.path.join(sortie, "figures")
    os.makedirs(fig_dir, exist_ok=True)
    D.charger_surcharge(donnees_json)

    # 1. extraction des images des PDF
    if pdfs:
        for s, chemin in pdfs.items():
            if chemin and os.path.exists(chemin):
                n = extraire_images(chemin, os.path.join(img_dir, s), s)
                log(f"Extraction série {s} : {n} images")
    elif not os.path.isdir(img_dir):
        log("Aucun PDF fourni et aucune image en cache : les planches de radiographies seront omises.")

    # 2. figures
    graph = figures.tous_les_graphiques(fig_dir)
    log(f"{len(graph)} graphiques générés")
    planches = figures.toutes_les_planches(img_dir, fig_dir) if os.path.isdir(img_dir) else {}
    log(f"{len(planches)} planches d’images composées")
    if fig_extra and os.path.isdir(fig_extra) and os.path.abspath(fig_extra) != fig_dir:
        for f in os.listdir(fig_extra):
            shutil.copy(os.path.join(fig_extra, f), os.path.join(fig_dir, f))
    legendes = {k: v[1] for k, v in {**graph, **planches}.items()}

    # 3. texte
    stats = D.stats_globales()
    contenu = lire_contenu()
    chapitres_gen = {"02": chapitres.methodes(), "03": chapitres.resultats(legendes), "07": chapitres.resumes()}
    blocs = []
    for nom, md in contenu.items():
        blocs.append((nom, remplacer(md, stats)))
    for pref, md in chapitres_gen.items():
        blocs.append((pref + "_genere.md", remplacer(md, stats)))
    for nom, md in (blocs_extra or []):
        blocs.append((nom, md))
    blocs.sort(key=lambda b: b[0])

    # 4. document Word
    t = Thesis(interligne=interligne, taille=taille)
    t.page_titre("L’OSTÉOGENÈSE IMPARFAITE CHEZ L’ENFANT",
                 f"Étude rétrospective de {stats['N']} cas colligés au CHU Mohammed VI de Marrakech et d’Oujda",
                 ["Thèse présentée et soutenue publiquement le [date de soutenance]",
                  "par [Nom et prénom du candidat]", "pour l’obtention du Doctorat en Médecine", "",
                  "Jury : [à compléter]"])
    t.ajouter_markdown(chapitres.SERMENT, fig_dir, saut_avant_h2=False)
    t.ajouter_markdown(chapitres.DEDICACES, fig_dir)
    t.table_des_matieres()
    lf, lt = chapitres.listes(blocs, fig_dir)
    t.ajouter_markdown(lf, fig_dir)
    t.ajouter_markdown(lt, fig_dir)
    t.ajouter_markdown(chapitres.abreviations(), fig_dir)
    for nom, md in blocs:
        t.ajouter_markdown(md, fig_dir)
    t.ajouter_markdown(chapitres.donnees_annexe(), fig_dir, saut_avant_h2=False)
    docx = os.path.join(sortie, "These_OI_23_cas.docx")
    t.enregistrer(docx)
    with open(os.path.join(sortie, "These_OI_23_cas.md"), "w", encoding="utf-8") as f:
        f.write(chapitres.abreviations() + "\n" + "\n\n".join(md for _, md in blocs))
    log(f"Document généré : {docx} ({t.fig} figures)")
    return docx


def interface():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext
    fen = tk.Tk(); fen.title("Générateur de thèse – Ostéogenèse imparfaite"); fen.geometry("720x520")
    chemins = {k: tk.StringVar() for k in "ABC"}
    sortie = tk.StringVar(value=os.path.join(ICI, "sortie"))
    inter = tk.DoubleVar(value=1.5)
    noms = {"A": "Thèse A (Marrakech, 12 cas)", "B": "Thèse B (Oujda, 5 cas)", "C": "Thèse C (Oujda, 6 cas)"}
    for i, k in enumerate("ABC"):
        tk.Label(fen, text=noms[k]).grid(row=i, column=0, sticky="w", padx=8, pady=4)
        tk.Entry(fen, textvariable=chemins[k], width=55).grid(row=i, column=1)
        tk.Button(fen, text="Parcourir", command=lambda k=k: chemins[k].set(
            filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]) or chemins[k].get())).grid(row=i, column=2)
    tk.Label(fen, text="Dossier de sortie").grid(row=3, column=0, sticky="w", padx=8)
    tk.Entry(fen, textvariable=sortie, width=55).grid(row=3, column=1)
    tk.Button(fen, text="Choisir", command=lambda: sortie.set(filedialog.askdirectory() or sortie.get())).grid(row=3, column=2)
    tk.Label(fen, text="Interligne").grid(row=4, column=0, sticky="w", padx=8)
    tk.Spinbox(fen, from_=1.0, to=2.0, increment=0.25, textvariable=inter, width=6).grid(row=4, column=1, sticky="w")
    journal = scrolledtext.ScrolledText(fen, height=16, width=86); journal.grid(row=6, column=0, columnspan=3, padx=8, pady=8)

    def log(m):
        journal.insert("end", m + "\n"); journal.see("end"); fen.update()

    def lancer():
        try:
            pdfs = {k: v.get() for k, v in chemins.items() if v.get()}
            generer(pdfs or None, sortie.get(), inter.get(), 12, None, log)
            messagebox.showinfo("Terminé", "La thèse a été générée dans : " + sortie.get())
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    tk.Button(fen, text="Générer la thèse", command=lancer, bg="#2E6F95", fg="white", width=24).grid(row=5, column=1, pady=6)
    fen.mainloop()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf-a"); ap.add_argument("--pdf-b"); ap.add_argument("--pdf-c")
    ap.add_argument("--sortie", default=os.path.join(ICI, "sortie"))
    ap.add_argument("--interligne", type=float, default=1.5); ap.add_argument("--taille", type=int, default=12)
    ap.add_argument("--donnees", help="fichier JSON de surcharge des données")
    a = ap.parse_args()
    if len(sys.argv) == 1:
        interface()
    else:
        pdfs = {"A": a.pdf_a, "B": a.pdf_b, "C": a.pdf_c}
        pdfs = {k: v for k, v in pdfs.items() if v}
        generer(pdfs or None, a.sortie, a.interligne, a.taille, a.donnees)
