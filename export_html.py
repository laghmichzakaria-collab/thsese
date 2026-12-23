"""Export HTML autonome (images intégrées) : lisible sur téléphone et ouvrable dans Word."""
import base64, html, mimetypes, os, re


def _inline(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def md_vers_html(md, dossier_images, titre="Thèse"):
    out, lignes, i, fig = [], md.split("\n"), 0, 0
    while i < len(lignes):
        l = lignes[i]
        if not l.strip():
            i += 1; continue
        m = re.match(r"(#{1,4})\s+(.*)", l)
        if m:
            n = min(len(m.group(1)), 4); out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>"); i += 1; continue
        if l.lstrip().startswith("|"):
            bloc = []
            while i < len(lignes) and lignes[i].lstrip().startswith("|"):
                bloc.append([c.strip() for c in lignes[i].strip().strip("|").split("|")]); i += 1
            bloc = [r for k, r in enumerate(bloc) if not (k == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in r))]
            h = "".join(f"<th>{_inline(c)}</th>" for c in bloc[0])
            b = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in bloc[1:])
            out.append(f"<div class='t'><table><tr>{h}</tr>{b}</table></div>"); continue
        m = re.match(r"!\[(.*?)\]\((.*?)\)", l.strip())
        if m:
            p = os.path.join(dossier_images, m.group(2))
            if os.path.exists(p):
                fig += 1
                mime = mimetypes.guess_type(p)[0] or "image/png"
                data = base64.b64encode(open(p, "rb").read()).decode()
                out.append(f"<figure><img src='data:{mime};base64,{data}'><figcaption>Figure {fig} : {html.escape(m.group(1))}</figcaption></figure>")
            i += 1; continue
        if re.match(r"\s*([-*]|\d+\.)\s+", l):
            ordre = bool(re.match(r"\s*\d+\.", l)); items = []
            while i < len(lignes) and re.match(r"\s*([-*]|\d+\.)\s+", lignes[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lignes[i])); i += 1
            tag = "ol" if ordre else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        if l.lstrip().startswith(">"):
            out.append(f"<blockquote>{_inline(l.lstrip()[1:].strip())}</blockquote>"); i += 1; continue
        out.append(f"<p>{_inline(l.strip())}</p>"); i += 1
    css = ("body{font-family:Georgia,serif;max-width:900px;margin:auto;padding:12px;line-height:1.55}"
           "h1,h2,h3,h4{color:#1F3864;font-family:Arial,sans-serif}img{max-width:100%}figure{margin:16px 0;text-align:center}"
           "figcaption{font-size:.85em;font-style:italic}.t{overflow-x:auto}table{border-collapse:collapse;font-size:.85em}"
           "td,th{border:1px solid #999;padding:4px 6px;vertical-align:top}th{background:#D9E2F3}blockquote{margin-left:1em;color:#444}")
    return f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(titre)}</title><style>{css}</style></head><body>{''.join(out)}</body></html>"
