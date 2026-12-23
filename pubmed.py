"""Connexion à PubMed (NCBI E-utilities) : recherche des dernières études et génération d'un chapitre.

- Utilise uniquement la bibliothèque standard (urllib, xml) : fonctionne sur ordinateur et sur Android.
- Respecte les règles NCBI : paramètres `tool` et `email`, au plus 3 requêtes/s (10/s avec une clé API).
- Cache local JSON : en mode hors ligne ou en cas d'échec réseau, la dernière recherche en cache est réutilisée.
- Le transport HTTP est injectable (tests sans réseau).
"""
import datetime, hashlib, json, os, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, asdict
from typing import List

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
OUTIL = "generateur_these"


class PubMedErreur(Exception):
    pass


@dataclass
class Article:
    pmid: str
    titre: str = ""
    resume: str = ""
    revue: str = ""
    annee: str = ""
    auteurs: List[str] = field(default_factory=list)
    doi: str = ""
    types: List[str] = field(default_factory=list)

    @property
    def url(self):
        return f"https://pubmed.ncbi.nlm.nih.gov/{self.pmid}/"

    def auteurs_courts(self, n=3):
        a = self.auteurs[:n]
        return ", ".join(a) + (" et al." if len(self.auteurs) > n else "")


def _http(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": f"{OUTIL}/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _url(endpoint, params):
    return BASE + endpoint + "?" + urllib.parse.urlencode(params)


def _texte(el):
    return "".join(el.itertext()).strip() if el is not None else ""


def parser_xml(xml_texte):
    """Convertit la réponse efetch (PubmedArticleSet) en liste d'Article."""
    racine = ET.fromstring(xml_texte)
    res = []
    for pa in racine.iter("PubmedArticle"):
        mc = pa.find("MedlineCitation")
        if mc is None:
            continue
        art = mc.find("Article")
        a = Article(pmid=_texte(mc.find("PMID")))
        a.titre = re.sub(r"\s+", " ", _texte(art.find("ArticleTitle")) if art is not None else "")
        if art is not None:
            parties = []
            for t in art.iter("AbstractText"):
                lab = t.get("Label")
                parties.append((lab + " : " if lab else "") + _texte(t))
            a.resume = re.sub(r"\s+", " ", " ".join(parties)).strip()
            j = art.find("Journal")
            if j is not None:
                a.revue = _texte(j.find("ISOAbbreviation")) or _texte(j.find("Title"))
                pd = j.find("JournalIssue/PubDate")
                if pd is not None:
                    y = _texte(pd.find("Year"))
                    if not y:
                        m = re.search(r"(19|20)\d{2}", _texte(pd.find("MedlineDate")))
                        y = m.group(0) if m else ""
                    a.annee = y
            if not a.annee:
                ad = art.find("ArticleDate/Year")
                a.annee = _texte(ad)
            for au in art.iter("Author"):
                nom = _texte(au.find("LastName")); ini = _texte(au.find("Initials"))
                if nom:
                    a.auteurs.append(f"{nom} {ini}".strip())
                elif au.find("CollectiveName") is not None:
                    a.auteurs.append(_texte(au.find("CollectiveName")))
            for pt in art.iter("PublicationType"):
                a.types.append(_texte(pt))
        for ai in pa.iter("ArticleId"):
            if ai.get("IdType") == "doi":
                a.doi = _texte(ai)
        res.append(a)
    return res


def construire_terme(requete, annees):
    terme = requete.strip()
    if annees and annees > 0:
        debut = datetime.date.today().year - annees
        terme += f' AND ("{debut}/01/01"[Date - Publication] : "3000"[Date - Publication])'
    return terme


def _cle_cache(terme, retmax, tri):
    return hashlib.sha1(f"{terme}|{retmax}|{tri}".encode()).hexdigest()[:16]


def rechercher(requete, retmax=20, annees=5, tri="date", email="", api_key="", cache_dir=None,
               hors_ligne=False, transport=None, pause=None, log=print):
    """Retourne (articles, infos). `tri` : 'date' (plus récents) ou 'relevance'.
    infos = {requete, terme, total, date, source: 'pubmed'|'cache', tri}"""
    transport = transport or _http
    terme = construire_terme(requete, annees)
    cache_fichier = os.path.join(cache_dir, f"pubmed_{_cle_cache(terme, retmax, tri)}.json") if cache_dir else None
    if cache_fichier:
        os.makedirs(cache_dir, exist_ok=True)

    def depuis_cache():
        if cache_fichier and os.path.exists(cache_fichier):
            with open(cache_fichier, encoding="utf-8") as f:
                d = json.load(f)
            return [Article(**a) for a in d["articles"]], {**d["infos"], "source": "cache"}
        return None

    if hors_ligne:
        r = depuis_cache()
        if r:
            log("PubMed : mode hors ligne, résultats du cache utilisés.")
            return r
        raise PubMedErreur("Mode hors ligne et aucun résultat en cache pour cette recherche.")
    if pause is None:
        pause = 0.11 if api_key else 0.34
    base = {"tool": OUTIL}
    if email:
        base["email"] = email
    if api_key:
        base["api_key"] = api_key
    try:
        p = {**base, "db": "pubmed", "term": terme, "retmode": "json", "retmax": retmax,
             "sort": "pub_date" if tri == "date" else "relevance"}
        d = json.loads(transport(_url("esearch.fcgi", p)))
        er = d.get("esearchresult", {})
        if "ERROR" in er:
            raise PubMedErreur("Requête refusée par PubMed : " + str(er["ERROR"]))
        ids = er.get("idlist", [])
        total = int(er.get("count", len(ids)))
        articles = []
        for i in range(0, len(ids), 100):
            time.sleep(pause)
            lot = ids[i:i + 100]
            x = transport(_url("efetch.fcgi", {**base, "db": "pubmed", "id": ",".join(lot), "retmode": "xml"}))
            parses = {a.pmid: a for a in parser_xml(x)}
            articles += [parses[k] for k in lot if k in parses]
        infos = {"requete": requete, "terme": terme, "total": total, "date": datetime.date.today().isoformat(),
                 "source": "pubmed", "tri": tri}
        if cache_fichier:
            with open(cache_fichier, "w", encoding="utf-8") as f:
                json.dump({"articles": [asdict(a) for a in articles], "infos": infos}, f, ensure_ascii=False)
        log(f"PubMed : {len(articles)} articles récupérés sur {total} résultats.")
        return articles, infos
    except PubMedErreur:
        raise
    except Exception as e:
        r = depuis_cache()
        if r:
            log(f"PubMed : connexion impossible ({e}). Résultats du cache utilisés.")
            return r
        raise PubMedErreur(f"Connexion à PubMed impossible : {e}")


def statistiques(articles):
    par_annee, par_revue, par_type = {}, {}, {}
    for a in articles:
        if a.annee:
            par_annee[a.annee] = par_annee.get(a.annee, 0) + 1
        if a.revue:
            par_revue[a.revue] = par_revue.get(a.revue, 0) + 1
        for t in a.types:
            if t in ("Randomized Controlled Trial", "Systematic Review", "Meta-Analysis", "Review", "Clinical Trial", "Case Reports", "Multicenter Study", "Observational Study"):
                par_type[t] = par_type.get(t, 0) + 1
    return par_annee, par_revue, par_type


def _extrait(resume, n=3, max_car=520):
    from .resume_auto import phrases
    ph = phrases(resume) or [resume]
    sel = ph[:1] + (ph[-(n - 1):] if len(ph) > 1 else [])
    out = " ".join(dict.fromkeys(sel))
    return out[:max_car].rsplit(" ", 1)[0] + ("…" if len(out) > max_car else "")


def chapitre_markdown(articles, infos, graphique=None, nb_resumes=12):
    """Chapitre Markdown « Actualisation PubMed » ; `graphique` = nom de fichier d'un graphique par année."""
    par_annee, par_revue, par_type = statistiques(articles)
    lignes = ["## ACTUALISATION PUBMED : DERNIÈRES ÉTUDES PUBLIÉES", "",
              f"**Requête :** `{infos['requete']}`. **Date de la recherche :** {infos['date']}. "
              f"**Résultats :** {infos['total']} publications correspondantes, dont les {len(articles)} "
              f"{'plus récentes' if infos.get('tri') == 'date' else 'plus pertinentes'} sont présentées ci-dessous "
              f"(source : {'PubMed en ligne' if infos.get('source') == 'pubmed' else 'cache local de la dernière recherche'}).", "",
              "Cette revue est automatique : les titres, revues, années et résumés proviennent de PubMed ; les extraits de résumés "
              "sont des phrases sélectionnées automatiquement et ne remplacent pas la lecture des articles complets, dont "
              "l’évaluation critique reste indispensable.", ""]
    if graphique:
        lignes += [f"![Nombre de publications récupérées par année (requête PubMed).]({graphique})", ""]
    if par_type:
        lignes += ["**Tableau P1 : Types de publications parmi les résultats**", "", "| Type | Nombre |", "|---|---|"]
        lignes += [f"| {k} | {v} |" for k, v in sorted(par_type.items(), key=lambda x: -x[1])] + [""]
    lignes += ["**Tableau P2 : Études récupérées**", "", "| Réf. | Année | Auteurs | Titre | Revue | PMID |", "|---|---|---|---|---|---|"]
    for i, a in enumerate(articles, 1):
        lignes.append(f"| [P{i}] | {a.annee} | {a.auteurs_courts()} | {a.titre} | {a.revue} | {a.pmid} |")
    lignes += ["", "### Résumés des études les plus récentes", ""]
    for i, a in enumerate(articles[:nb_resumes], 1):
        if a.resume:
            lignes += [f"**[P{i}] {a.auteurs_courts(1)} ({a.annee}), {a.revue}.** {a.titre}", "", _extrait(a.resume), ""]
    lignes += ["### Références PubMed", ""]
    for i, a in enumerate(articles, 1):
        lignes.append(f"- **[P{i}]** " + (a.auteurs_courts(6) + ". " if a.auteurs else "") + f"{a.titre} {a.revue}. {a.annee}. PMID {a.pmid}" + (f". doi:{a.doi}" if a.doi else "") + ".")
    return "\n".join(lignes) + "\n"
