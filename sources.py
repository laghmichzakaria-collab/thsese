"""Lecture d'un nombre quelconque de PDF : métadonnées, texte, sections, images, légendes.

Dépendance : pypdf (pur Python, fonctionne aussi sur Android). PyMuPDF n'est pas nécessaire.
"""
import io, os, re, unicodedata
from dataclasses import dataclass, field
from typing import Dict, List

from PIL import Image
from pypdf import PdfReader

MIN_PX = 250
MAX_IMAGES = 80

SECTIONS = {
    "resume": r"R[ÉE]SUM[ÉE]|ABSTRACT|SUMMARY",
    "introduction": r"INTRODUCTION|INTRODUCTION G[ÉE]N[ÉE]RALE",
    "methodes": r"PATIENTS ET M[ÉE]THODES|MAT[ÉE]RIEL ET M[ÉE]THODES|M[ÉE]THODES|MATERIAL AND METHODS|METHODS",
    "resultats": r"R[ÉE]SULTATS(?: ET ANALYSE)?|RESULTS",
    "discussion": r"DISCUSSION",
    "conclusion": r"CONCLUSION(?:S| G[ÉE]N[ÉE]RALE)?",
}


@dataclass
class Source:
    chemin: str
    nom: str
    titre: str = ""
    auteur: str = ""
    annee: str = ""
    n_pages: int = 0
    pages: List[str] = field(default_factory=list)
    sections: Dict[str, str] = field(default_factory=dict)
    images: List[dict] = field(default_factory=list)     # {chemin, page}
    legendes: List[dict] = field(default_factory=list)   # {numero, texte, page}
    indicateurs: dict = field(default_factory=dict)

    @property
    def texte(self):
        return "\n".join(self.pages)


def _sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def _titre(lecteur, pages):
    meta = (lecteur.metadata.title or "").strip() if lecteur.metadata else ""
    if meta and len(meta) > 12 and not re.search(r"(?i)untitled|microsoft word|\.docx?$|\.pdf$", meta):
        return meta[:200]
    lignes = [l.strip() for l in (pages[0] if pages else "").split("\n") if l.strip()]
    candidates = [l for l in lignes[:25] if 15 <= len(l) <= 160 and not re.search(r"(?i)universit|facult|royaume|n°|thèse n", l)]
    def score(l):
        sc = len(l) / 40
        if re.search(r"(?i)propos de|[ée]tude|prise en charge|analyse|r[ée]sultats|approche|traitement", l): sc += 3
        if l.count("–") >= 2 or l.count("-") >= 3 or re.search(r"(?i)mots[- ]cl", l): sc -= 4
        return sc
    if candidates:
        return max(candidates[:15], key=score)
    return lignes[0][:160] if lignes else ""


def _auteur(lecteur, pages):
    a = (lecteur.metadata.author or "").strip() if lecteur.metadata else ""
    if a:
        return a[:120]
    m = re.search(r"(?im)^\s*(?:pr[ée]sent[ée]e?\s+par|par|auteur\s*:)\s*(?:mme|mr\.?|m\.|dr\.?)?\s*([A-ZÉÈ][^\n]{4,70})$", "\n".join(pages[:4]))
    return m.group(1).strip() if m else ""


def _annee(lecteur, pages):
    texte = "\n".join(pages[:3])
    annees = [int(a) for a in re.findall(r"\b(19[89]\d|20[0-4]\d)\b", texte)]
    annees = [a for a in annees if a <= 2030]
    return str(max(annees)) if annees else ""


def _sections(texte):
    """Découpe en sections ; pour chaque nom, on garde l'occurrence la plus longue (ignore la table des matières)."""
    reperes = []
    for nom, motif in SECTIONS.items():
        rx = re.compile(r"(?im)^[ \t]*(?:[IVX]+\s*[\.\-\)]\s*|\d+\s*[\.\-\)]\s*)?(?:%s)[ \t]*:?[ \t]*$" % motif)
        for m in rx.finditer(texte):
            reperes.append((m.start(), m.end(), nom))
    reperes.sort()
    res = {}
    for i, (deb, fin, nom) in enumerate(reperes):
        suivant = reperes[i + 1][0] if i + 1 < len(reperes) else len(texte)
        corps = texte[fin:suivant].strip()
        if len(corps) > len(res.get(nom, "")):
            res[nom] = corps
    return {k: v for k, v in res.items() if len(v) > 300}


def _legendes(pages):
    res = []
    rx = re.compile(r"(?im)^\s*(?:Figure|Fig\.?)\s*(\d{1,3})\s*[:\-–.]\s*(.{8,220})$")
    for n, p in enumerate(pages, 1):
        for m in rx.finditer(p):
            res.append({"numero": int(m.group(1)), "texte": m.group(2).strip(), "page": n})
    return res


def _images(lecteur, dossier, prefixe, log):
    os.makedirs(dossier, exist_ok=True)
    res = []
    for n, page in enumerate(lecteur.pages, 1):
        if len(res) >= MAX_IMAGES:
            break
        try:
            imgs = list(page.images)
        except Exception:
            continue
        for k, img in enumerate(imgs):
            try:
                im = Image.open(io.BytesIO(img.data))
                if im.width < MIN_PX or im.height < MIN_PX or im.mode == "1":
                    continue
                chemin = os.path.join(dossier, f"{prefixe}_p{n}_k{k}.png")
                im.convert("RGB").save(chemin)
                res.append({"chemin": chemin, "page": n, "taille": im.size})
            except Exception:
                continue
    return res


def charger(chemin, dossier_images, indice=0, log=print):
    """Charge un PDF quelconque. `indice` sert à préfixer les images (S1, S2, …)."""
    nom = os.path.splitext(os.path.basename(chemin))[0]
    lecteur = PdfReader(chemin)
    pages = []
    for p in lecteur.pages:
        try:
            pages.append(p.extract_text() or "")
        except Exception:
            pages.append("")
    src = Source(chemin=chemin, nom=nom, n_pages=len(pages), pages=pages)
    src.titre, src.auteur, src.annee = _titre(lecteur, pages), _auteur(lecteur, pages), _annee(lecteur, pages)
    src.sections = _sections(src.texte)
    src.legendes = _legendes(pages)
    src.images = _images(lecteur, os.path.join(dossier_images, f"S{indice + 1}"), f"S{indice + 1}", log)
    texte_utile = sum(len(p) for p in pages)
    if texte_utile < 200 * max(1, len(pages)) * 0.2:
        log(f"  Attention : {nom} contient très peu de texte (PDF scanné ?). Un OCR est nécessaire pour l'exploiter.")
    log(f"  {nom} : {len(pages)} pages, {len(src.sections)} sections détectées, {len(src.images)} images, {len(src.legendes)} légendes")
    return src
