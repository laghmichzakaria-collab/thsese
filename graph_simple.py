"""Graphiques en barres avec Pillow seul (aucune dépendance à matplotlib : fonctionne sur Android)."""
from PIL import Image, ImageDraw, ImageFont

COULEURS = ["#2E6F95", "#E07A5F", "#81B29A", "#F2CC8F", "#6D597A", "#B56576"]


def _police(taille):
    for nom in ("DejaVuSans.ttf", "arial.ttf", "Roboto-Regular.ttf", "/system/fonts/Roboto-Regular.ttf"):
        try:
            return ImageFont.truetype(nom, taille)
        except Exception:
            continue
    return ImageFont.load_default()


def barres(donnees, titre, chemin, ylabel="", largeur=1100, hauteur=620):
    """donnees : liste de (étiquette, valeur)."""
    img = Image.new("RGB", (largeur, hauteur), "white")
    d = ImageDraw.Draw(img)
    ft, fl, fv = _police(26), _police(18), _police(18)
    d.text((largeur // 2, 24), titre, fill="#222", font=ft, anchor="mm")
    if not donnees:
        d.text((largeur // 2, hauteur // 2), "Aucune donnée", fill="#666", font=ft, anchor="mm")
        img.save(chemin); return chemin
    x0, y0, x1, y1 = 90, 70, largeur - 30, hauteur - 110
    vmax = max(v for _, v in donnees) or 1
    pas = max(1, round(vmax / 5))
    for g in range(0, int(vmax) + pas, pas):
        y = y1 - (y1 - y0) * g / (vmax * 1.08)
        d.line([(x0, y), (x1, y)], fill="#e6e6e6")
        d.text((x0 - 10, y), str(g), fill="#555", font=fv, anchor="rm")
    n = len(donnees); w = (x1 - x0) / n
    for i, (lab, val) in enumerate(donnees):
        bx0 = x0 + i * w + w * 0.15; bx1 = x0 + (i + 1) * w - w * 0.15
        by = y1 - (y1 - y0) * val / (vmax * 1.08)
        d.rectangle([bx0, by, bx1, y1], fill=COULEURS[i % len(COULEURS)])
        d.text(((bx0 + bx1) / 2, by - 12), f"{val:g}", fill="#222", font=fv, anchor="mm")
        lab = str(lab)
        lab = lab if len(lab) <= 14 else lab[:13] + "…"
        d.text(((bx0 + bx1) / 2, y1 + 22), lab, fill="#333", font=fl, anchor="mm")
    d.line([(x0, y1), (x1, y1)], fill="#333", width=2); d.line([(x0, y0), (x0, y1)], fill="#333", width=2)
    if ylabel:
        d.text((20, (y0 + y1) // 2), ylabel, fill="#555", font=fl, anchor="mm")
    img.save(chemin)
    return chemin
