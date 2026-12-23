"""Tests sans réseau : analyse XML, recherche avec transport simulé, cache, hors ligne, chapitre."""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from these_app import pubmed as PM

XML = """<?xml version="1.0"?><PubmedArticleSet>
<PubmedArticle><MedlineCitation><PMID>111</PMID><Article><Journal><Title>J Test</Title><ISOAbbreviation>J Test</ISOAbbreviation>
<JournalIssue><PubDate><Year>2025</Year></PubDate></JournalIssue></Journal><ArticleTitle>Telescopic rods in osteogenesis imperfecta.</ArticleTitle>
<Abstract><AbstractText Label="BACKGROUND">Rods are used in children with fragile bones and fractures.</AbstractText><AbstractText Label="RESULTS">Revision rate was 30% at five years in this cohort of patients.</AbstractText><AbstractText Label="CONCLUSION">Telescopic rods reduce reoperation in growing children with this disease.</AbstractText></Abstract>
<AuthorList><Author><LastName>Martin</LastName><Initials>A</Initials></Author><Author><LastName>Durand</LastName><Initials>B</Initials></Author><Author><LastName>Lopez</LastName><Initials>C</Initials></Author><Author><LastName>Ito</LastName><Initials>D</Initials></Author></AuthorList>
<PublicationTypeList><PublicationType>Systematic Review</PublicationType></PublicationTypeList></Article></MedlineCitation>
<PubmedData><ArticleIdList><ArticleId IdType="doi">10.1000/xyz</ArticleId></ArticleIdList></PubmedData></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID>222</PMID><Article><Journal><Title>Other Journal</Title><JournalIssue><PubDate><MedlineDate>2024 Jan-Feb</MedlineDate></PubDate></JournalIssue></Journal>
<ArticleTitle>Denosumab in children.</ArticleTitle></Article></MedlineCitation><PubmedData><ArticleIdList/></PubmedData></PubmedArticle></PubmedArticleSet>"""


class Faux:
    def __init__(self):
        self.appels = []

    def __call__(self, url, timeout=25):
        self.appels.append(url)
        if "esearch" in url:
            return json.dumps({"esearchresult": {"count": "57", "idlist": ["111", "222"]}})
        return XML


class TestPubMed(unittest.TestCase):
    def test_parser(self):
        a = PM.parser_xml(XML)
        self.assertEqual([x.pmid for x in a], ["111", "222"])
        self.assertEqual(a[0].annee, "2025"); self.assertEqual(a[1].annee, "2024")
        self.assertEqual(a[0].doi, "10.1000/xyz"); self.assertIn("RESULTS", a[0].resume)
        self.assertEqual(a[0].auteurs_courts(3), "Martin A, Durand B, Lopez C et al.")

    def test_recherche_cache_et_hors_ligne(self):
        with tempfile.TemporaryDirectory() as d:
            t = Faux()
            arts, infos = PM.rechercher("osteogenesis imperfecta", retmax=2, annees=3, cache_dir=d, transport=t, pause=0)
            self.assertEqual(len(arts), 2); self.assertEqual(infos["total"], 57); self.assertEqual(infos["source"], "pubmed")
            self.assertIn("sort=pub_date", t.appels[0]); self.assertIn("tool=generateur_these", t.appels[0])
            arts2, infos2 = PM.rechercher("osteogenesis imperfecta", retmax=2, annees=3, cache_dir=d, hors_ligne=True)
            self.assertEqual(infos2["source"], "cache"); self.assertEqual(len(arts2), 2)
            # échec réseau -> cache
            def casse(url, timeout=25): raise OSError("réseau coupé")
            arts3, infos3 = PM.rechercher("osteogenesis imperfecta", retmax=2, annees=3, cache_dir=d, transport=casse, pause=0, log=lambda m: None)
            self.assertEqual(infos3["source"], "cache")

    def test_erreurs(self):
        def casse(url, timeout=25): raise OSError("réseau coupé")
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PM.PubMedErreur):
                PM.rechercher("x", cache_dir=d, transport=casse, pause=0, log=lambda m: None)
            with self.assertRaises(PM.PubMedErreur):
                PM.rechercher("x", cache_dir=d, hors_ligne=True)

    def test_chapitre(self):
        arts = PM.parser_xml(XML)
        md = PM.chapitre_markdown(arts, {"requete": "q", "date": "2026-12-23", "total": 57, "source": "pubmed", "tri": "date"}, "g.png")
        self.assertIn("[P1]", md); self.assertIn("PMID 222", md); self.assertIn("57 publications", md)


if __name__ == "__main__":
    unittest.main()
