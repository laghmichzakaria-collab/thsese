# Générateur de thèse v2

Application qui fabrique une thèse de synthèse à partir d’**un nombre quelconque de PDF** et des **dernières études PubMed**,
sur ordinateur (Windows / macOS / Linux) et sur **Android (APK à compiler, voir plus bas)**.

## Ce qu’elle fait

1. **Lit n’importe quel PDF** (1, 3, 10, 50…) : titre, auteur, année, sections (introduction, méthodes, résultats, discussion, conclusion),
   images, légendes de figures, et détecte des **indicateurs chiffrés** (nombre de cas, âge moyen, sexe, recul, période, pourcentages).
2. **Cumule et compare** les sources (total des cas, moyenne pondérée de l’âge, détection des **doublons** entre sources).
3. **Se connecte à PubMed** (NCBI E-utilities) : recherche par requête, filtre sur les dernières années, tri par date,
   récupère titres, auteurs, revues, résumés, DOI/PMID, puis écrit un chapitre « Actualisation PubMed »
   (tableaux, graphique par année, résumés, références [P1…Pn]). Cache local pour le mode hors ligne.
4. **Assemble** un document Word (A4, Times 12, interligne 1,5, table des matières, listes des figures et tableaux),
   un fichier HTML autonome (lisible sur téléphone) et un fichier Markdown.
5. **Profil « oi3 »** : pour les 3 thèses d’origine sur l’ostéogenèse imparfaite, génère la thèse détaillée de plus de 100 pages
   (105 pages mesurées) en y ajoutant le chapitre PubMed en direct.

## Installation sur ordinateur

```
pip install -r requirements.txt
python app_these.py                 # interface graphique
python app_these.py --pdf a.pdf b.pdf c.pdf d.pdf e.pdf --requete "osteogenesis imperfecta AND children" --annees 3 --max-pubmed 30
python app_these.py --dossier mes_pdf --requete "scoliosis AND surgery"
python app_these.py --profil oi3 --pdf these_marrakech.pdf Lafdil.pdf Marya.pdf --requete "osteogenesis imperfecta AND children"
```
Options PubMed : `--annees` (0 = toutes), `--max-pubmed`, `--tri date|relevance`, `--email` (recommandé par NCBI),
`--api-key` (facultatif, 10 requêtes/s au lieu de 3), `--hors-ligne` (réutilise le cache).
Écrivez la requête en **anglais** avec les opérateurs AND / OR (exemple : `osteogenesis imperfecta AND (bisphosphonates OR denosumab)`).

## Obtenir l’APK Android

L’APK ne peut pas être compilé sur un simple téléphone : il faut un environnement Linux avec le SDK Android. Le plus simple :

1. Créez un dépôt GitHub (privé ou public) et envoyez-y **tout ce dossier**.
2. Onglet **Actions → « Construire l’APK » → Run workflow** (ou faites un « push »). La compilation dure 20 à 40 minutes.
3. Téléchargez l’artefact `generateur-these-apk` : il contient `bin/*.apk`.
4. Sur le téléphone : autorisez « installer des applications inconnues », ouvrez l’APK, installez.
5. Dans l’application : « Ajouter des PDF », saisissez la requête PubMed, « Générer la thèse », puis « Enregistrer Word » ou « Enregistrer HTML ».

Alternative : sur un PC Linux ou Google Colab, `pip install buildozer cython==0.29.36` puis `buildozer -v android debug` dans ce dossier.

## Limites à connaître

- **L’APK n’a pas été compilé ni testé** par l’auteur de ce projet (les serveurs Android n’étaient pas accessibles) : la première compilation peut
  demander un ajustement (versions de recettes python-for-android, notamment `lxml` et `python-docx`). Si le Word échoue sur le téléphone,
  l’application produit automatiquement le HTML et le Markdown.
- **La connexion PubMed n’a pas été testée en direct** (réseau indisponible) : le client est validé par des tests avec réponses simulées
  (`python tests/test_pubmed.py`). Au premier essai réel, vérifiez que les articles reviennent ; sinon, l’erreur est affichée et la thèse
  est générée sans le chapitre PubMed.
- La détection automatique (titre, auteur, indicateurs) est **heuristique** : relisez toujours les valeurs. Un **PDF scanné** sans texte
  nécessite un OCR préalable.
- Les résumés sont des extraits de phrases choisies automatiquement, pas une rédaction : la thèse finale doit être relue et complétée.
- Sur Android 11 et plus, l’accès aux fichiers peut être restreint : choisissez les PDF avec le bouton de l’application.
- Respectez les règles NCBI (identification par e-mail, pas plus de 3 requêtes/s sans clé).
