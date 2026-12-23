"""Extraction des images des PDF sources (PyMuPDF), indexées par (page, rang)."""
import os, io
import pymupdf
from PIL import Image

MIN_PX = 250


def extraire_images(pdf, dossier, prefixe):
    """Enregistre les images >= 250 px : <dossier>/<prefixe>_p<page>_k<rang>.png
    (rang = position de l'image parmi les images retenues de la page, à partir de 0).
    Retourne le nombre d'images enregistrées."""
    os.makedirs(dossier, exist_ok=True)
    doc = pymupdf.open(pdf)
    n = 0
    for num, page in enumerate(doc, start=1):
        k = 0
        for info in page.get_images(full=True):
            xref = info[0]
            try:
                brut = doc.extract_image(xref)
                im = Image.open(io.BytesIO(brut["image"]))
            except Exception:
                continue
            if im.width < MIN_PX or im.height < MIN_PX:
                continue
            # écarter les masques de transparence (images binaires/gris uniformes)
            if im.mode in ("1",) :
                continue
            im.convert("RGB").save(os.path.join(dossier, f"{prefixe}_p{num}_k{k}.png"))
            k += 1
            n += 1
    doc.close()
    return n
