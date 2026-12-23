"""Conversion d'un texte Markdown simplifié en document Word (python-docx).

Éléments gérés : titres #..####, paragraphes, **gras**, *italique*, listes à puces / numérotées,
citations (>), tableaux (|...|), images ![légende](fichier) numérotées automatiquement,
saut de page avant les titres de niveau 2, table des matières, numéros de page.
"""
import os, re
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

POLICE = "Times New Roman"


def _champ(run, code):
    for t, txt in (("begin", None), (None, code), ("separate", None), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); run._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; run._r.append(e)


def _ombre(cell, couleur):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), couleur)
    tcPr.append(sh)


class Thesis:
    def __init__(self, interligne=1.5, taille=12):
        self.doc = Document()
        self.fig = 0
        self.interligne, self.taille = interligne, taille
        s = self.doc.sections[0]
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin = s.right_margin = Cm(3.0)
        s.top_margin = s.bottom_margin = Cm(2.5)
        st = self.doc.styles["Normal"]
        st.font.name, st.font.size = POLICE, Pt(taille)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), POLICE)
        st.paragraph_format.line_spacing = interligne
        st.paragraph_format.space_after = Pt(8)
        for n, (tail, col) in {1: (18, "1F3864"), 2: (16, "1F3864"), 3: (14, "2E5597"), 4: (12, "2E5597")}.items():
            h = self.doc.styles[f"Heading {n}"]
            h.font.name, h.font.size, h.font.bold = POLICE, Pt(tail), True
            h.font.color.rgb = RGBColor.from_string(col)
            h.element.rPr.rFonts.set(qn("w:eastAsia"), POLICE)
            h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(14), Pt(6)
            h.paragraph_format.keep_with_next = True
        self._pied_de_page()
        self._maj_champs()

    # ---------- structure
    def _pied_de_page(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(); r.font.size = Pt(10); _champ(r, "PAGE")

    def _maj_champs(self):
        e = OxmlElement("w:updateFields"); e.set(qn("w:val"), "true")
        self.doc.settings.element.append(e)

    def saut_page(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def page_titre(self, titre, sous_titre, lignes):
        for _ in range(3): self.doc.add_paragraph()
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(titre); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = RGBColor.from_string("1F3864")
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(sous_titre); r.font.size = Pt(15); r.bold = True
        for _ in range(3): self.doc.add_paragraph()
        for l in lignes:
            p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run(l).font.size = Pt(13)
        self.saut_page()

    def table_des_matieres(self):
        p = self.doc.add_paragraph(); r = p.add_run("TABLE DES MATIÈRES"); r.bold = True; r.font.size = Pt(16)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p = self.doc.add_paragraph(); _champ(p.add_run(), 'TOC \\o "1-3" \\h \\z \\u')
        q = self.doc.add_paragraph("(Clic droit sur la table puis « Mettre à jour les champs » pour l’actualiser.)")
        q.runs[0].italic = True; q.runs[0].font.size = Pt(9)
        self.saut_page()

    # ---------- texte
    def _runs(self, par, texte, taille=None, gras=False):
        pos = 0
        for m in re.finditer(r"\*\*(.+?)\*\*|\*(.+?)\*", texte):
            if m.start() > pos:
                self._run(par, texte[pos:m.start()], taille, gras)
            if m.group(1) is not None:
                self._run(par, m.group(1), taille, True)
            else:
                self._run(par, m.group(2), taille, gras, True)
            pos = m.end()
        if pos < len(texte):
            self._run(par, texte[pos:], taille, gras)

    @staticmethod
    def _run(par, t, taille, gras, ital=False):
        r = par.add_run(t); r.bold = gras or None; r.italic = ital or None
        if taille: r.font.size = Pt(taille)

    def _tableau(self, lignes):
        rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lignes]
        rows = [r for i, r in enumerate(rows) if not (i == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in r))]
        nc = max(len(r) for r in rows)
        t = self.doc.add_table(rows=len(rows), cols=nc); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, r in enumerate(rows):
            for j in range(nc):
                c = t.cell(i, j); c.text = ""
                par = c.paragraphs[0]; par.paragraph_format.line_spacing = 1.0; par.paragraph_format.space_after = Pt(2)
                self._runs(par, r[j] if j < len(r) else "", 9, gras=(i == 0))
                if i == 0: _ombre(c, "D9E2F3")
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def _image(self, legende, chemin):
        if not os.path.exists(chemin):
            return
        self.fig += 1
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(chemin, width=Cm(15))
        c = self.doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.add_run(f"Figure {self.fig} : {legende}"); r.italic = True; r.font.size = Pt(10)
        c.paragraph_format.line_spacing = 1.0

    def ajouter_markdown(self, md, dossier_images, saut_avant_h2=True):
        lignes = md.split("\n"); i = 0
        while i < len(lignes):
            l = lignes[i]
            if not l.strip():
                i += 1; continue
            m = re.match(r"(#{1,4})\s+(.*)", l)
            if m:
                n = len(m.group(1))
                if n == 2 and saut_avant_h2:
                    self.saut_page()
                self.doc.add_heading(m.group(2).strip(), level=n if n > 1 else 1)
                i += 1; continue
            if l.lstrip().startswith("|"):
                bloc = []
                while i < len(lignes) and lignes[i].lstrip().startswith("|"):
                    bloc.append(lignes[i]); i += 1
                self._tableau(bloc); continue
            m = re.match(r"!\[(.*?)\]\((.*?)\)", l.strip())
            if m:
                self._image(m.group(1), os.path.join(dossier_images, m.group(2))); i += 1; continue
            if l.lstrip().startswith(">"):
                p = self.doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1)
                self._runs(p, l.lstrip()[1:].strip(), self.taille - 1); i += 1; continue
            m = re.match(r"\s*([-*]|\d+\.)\s+(.*)", l)
            if m:
                style = "List Number" if m.group(1)[0].isdigit() else "List Bullet"
                p = self.doc.add_paragraph(style=style); self._runs(p, m.group(2)); i += 1; continue
            p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            self._runs(p, l.strip()); i += 1

    def enregistrer(self, chemin):
        self.doc.save(chemin)
