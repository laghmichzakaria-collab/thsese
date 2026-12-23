#!/usr/bin/env python3
"""Générateur de thèse v2 : n'importe quel nombre de PDF + dernières études PubMed.

Interface graphique :   python app_these.py
Ligne de commande :
    python app_these.py --pdf a.pdf b.pdf c.pdf d.pdf --requete "osteogenesis imperfecta AND children" --sortie sortie
    python app_these.py --dossier mes_pdf --requete "scoliosis AND surgery" --annees 3 --max-pubmed 30
    python app_these.py --pdf a.pdf --hors-ligne --requete "..."       (réutilise le cache PubMed)
"""
import argparse, glob, os, sys, warnings
warnings.filterwarnings("ignore")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from these_app import pipeline


def lister_pdfs(chemins, dossier):
    pdfs = list(chemins or [])
    if dossier:
        pdfs += sorted(glob.glob(os.path.join(dossier, "**", "*.pdf"), recursive=True) + glob.glob(os.path.join(dossier, "*.PDF")))
    vus, res = set(), []
    for p in pdfs:
        a = os.path.abspath(p)
        if a not in vus:
            vus.add(a); res.append(a)
    return res


def interface():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext, ttk
    import threading
    fen = tk.Tk(); fen.title("Générateur de thèse v2"); fen.geometry("820x700")
    pdfs = []
    cadre = tk.LabelFrame(fen, text="1. Documents PDF (nombre illimité)"); cadre.pack(fill="x", padx=8, pady=4)
    liste = tk.Listbox(cadre, height=7, selectmode="extended"); liste.pack(side="left", fill="both", expand=True, padx=4, pady=4)
    barre = tk.Frame(cadre); barre.pack(side="right", padx=4)

    def ajouter():
        for f in filedialog.askopenfilenames(filetypes=[("PDF", "*.pdf")]):
            if f not in pdfs:
                pdfs.append(f); liste.insert("end", os.path.basename(f))

    def dossier():
        d = filedialog.askdirectory()
        for f in lister_pdfs([], d):
            if f not in pdfs:
                pdfs.append(f); liste.insert("end", os.path.basename(f))

    def retirer():
        for i in reversed(liste.curselection()):
            liste.delete(i); pdfs.pop(i)
    tk.Button(barre, text="Ajouter des PDF", command=ajouter, width=18).pack(pady=2)
    tk.Button(barre, text="Ajouter un dossier", command=dossier, width=18).pack(pady=2)
    tk.Button(barre, text="Retirer la sélection", command=retirer, width=18).pack(pady=2)
    c2 = tk.LabelFrame(fen, text="2. Thèse et PubMed"); c2.pack(fill="x", padx=8, pady=4)
    v = {k: tk.StringVar(value=d) for k, d in {"titre": "", "requete": "", "annees": "5", "max": "25", "email": "", "cle": "", "sortie": os.path.join(ICI, "sortie")}.items()}
    for i, (lib, k) in enumerate([("Titre (vide = automatique)", "titre"), ("Requête PubMed (anglais)", "requete"), ("Années récentes (0 = toutes)", "annees"),
                                  ("Nombre d’études", "max"), ("E-mail (recommandé par NCBI)", "email"), ("Clé API NCBI (facultatif)", "cle"), ("Dossier de sortie", "sortie")]):
        tk.Label(c2, text=lib).grid(row=i, column=0, sticky="w", padx=4); tk.Entry(c2, textvariable=v[k], width=60).grid(row=i, column=1, pady=1)
    hl = tk.BooleanVar(); tk.Checkbutton(c2, text="Mode hors ligne (cache PubMed)", variable=hl).grid(row=7, column=1, sticky="w")
    profil = ttk.Combobox(c2, values=["auto (tout PDF)", "oi3 (3 thèses ostéogenèse imparfaite, 100+ pages)"], width=55, state="readonly"); profil.current(0)
    tk.Label(c2, text="Profil").grid(row=8, column=0, sticky="w", padx=4); profil.grid(row=8, column=1, pady=2)
    journal = scrolledtext.ScrolledText(fen, height=14); journal.pack(fill="both", expand=True, padx=8, pady=4)

    def log(m):
        fen.after(0, lambda: (journal.insert("end", str(m) + "\n"), journal.see("end")))

    def lancer():
        def tache():
            try:
                res = pipeline.generer(pdfs, v["sortie"].get(), v["titre"].get(), v["requete"].get(), int(v["annees"].get() or 0), int(v["max"].get() or 25),
                                       profil="oi3" if profil.get().startswith("oi3") else "auto", hors_ligne=hl.get(), email=v["email"].get(),
                                       api_key=v["cle"].get(), log=log)
                fen.after(0, lambda: messagebox.showinfo("Terminé", "\n".join(f"{k} : {p}" for k, p in res.items())))
            except Exception as e:
                fen.after(0, lambda: messagebox.showerror("Erreur", str(e)))
        threading.Thread(target=tache, daemon=True).start()
    tk.Button(fen, text="Générer la thèse", command=lancer, bg="#2E6F95", fg="white", width=30).pack(pady=6)
    fen.mainloop()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", nargs="*", help="un nombre quelconque de PDF")
    ap.add_argument("--dossier", help="dossier contenant des PDF (récursif)")
    ap.add_argument("--sortie", default=os.path.join(ICI, "sortie"))
    ap.add_argument("--titre", default="")
    ap.add_argument("--requete", default="", help="requête PubMed (anglais conseillé, opérateurs AND/OR)")
    ap.add_argument("--annees", type=int, default=5, help="années récentes (0 = toutes)")
    ap.add_argument("--max-pubmed", type=int, default=25)
    ap.add_argument("--tri", choices=["date", "relevance"], default="date")
    ap.add_argument("--profil", choices=["auto", "oi3"], default="auto")
    ap.add_argument("--hors-ligne", action="store_true")
    ap.add_argument("--email", default=os.environ.get("NCBI_EMAIL", ""))
    ap.add_argument("--api-key", default=os.environ.get("NCBI_API_KEY", ""))
    ap.add_argument("--interligne", type=float, default=1.5); ap.add_argument("--taille", type=int, default=12)
    ap.add_argument("--serment", action="store_true", help="ajouter le serment d’Hippocrate")
    a = ap.parse_args()
    if len(sys.argv) == 1:
        interface()
    else:
        res = pipeline.generer(lister_pdfs(a.pdf, a.dossier), a.sortie, a.titre, a.requete, a.annees, a.max_pubmed, a.tri, a.profil,
                               a.hors_ligne, a.email, a.api_key, a.interligne, a.taille, a.serment)
        for k, p in res.items():
            print(f"{k} : {p}")
