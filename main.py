"""Application Android (Kivy) : choix de PDF, requête PubMed, génération de la thèse."""
import os, shutil, sys, threading, traceback

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
try:  # certificats HTTPS (nécessaires pour PubMed sur Android)
    import certifi
    os.environ["SSL_CERT_FILE"] = certifi.where()
except ImportError:
    pass

from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.utils import platform

ANDROID = platform == "android"
CHOISIR, ENREGISTRER = 1001, 1002
MIMES = {"docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
         "html": "text/html"}


class Racine(BoxLayout):
    def __init__(self, donnees, **kw):
        super().__init__(orientation="vertical", padding=dp(10), spacing=dp(8), **kw)
        self.entree = os.path.join(donnees, "pdf")
        self.sortie = os.path.join(donnees, "sortie")
        shutil.rmtree(self.entree, ignore_errors=True)
        os.makedirs(self.entree, exist_ok=True)
        self.pdfs, self.resultats, self.a_enregistrer = [], {}, None

        self.add_widget(Label(text="Générateur de thèse", size_hint_y=None, height=dp(36), font_size="20sp"))
        self.liste = Label(text="Aucun PDF choisi", size_hint_y=None, height=dp(80), halign="left", valign="top",
                           shorten=False)
        self.liste.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.liste)
        self.ligne([("Ajouter des PDF", self.choisir), ("Vider", self.vider)])
        self.requete = self.champ("Requête PubMed (ex. scoliosis AND children)")
        self.annees = self.champ("Années récentes", "5", "int")
        self.maxi = self.champ("Nombre d'études", "20", "int")
        self.email = self.champ("E-mail (recommandé par NCBI)")
        self.btn = self.ligne([("Générer la thèse", self.lancer)])[0]
        self.save_docx, self.save_html = self.ligne([("Enregistrer Word", lambda *_: self.enregistrer("docx")),
                                                     ("Enregistrer HTML", lambda *_: self.enregistrer("html"))])
        self.save_docx.disabled = self.save_html.disabled = True
        sv = ScrollView()
        self.journal = Label(text="", size_hint_y=None, halign="left", valign="top")
        self.journal.bind(texture_size=lambda w, s: setattr(w, "height", s[1]),
                          width=lambda w, v: setattr(w, "text_size", (v, None)))
        sv.add_widget(self.journal)
        self.add_widget(sv)
        if ANDROID:
            from android import activity
            activity.bind(on_activity_result=self.retour_android)

    def champ(self, aide, texte="", filtre=None):
        w = TextInput(text=texte, hint_text=aide, multiline=False, input_filter=filtre,
                      size_hint_y=None, height=dp(44))
        self.add_widget(w)
        return w

    def ligne(self, boutons):
        boite = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        res = []
        for texte, action in boutons:
            b = Button(text=texte)
            b.bind(on_release=action)
            boite.add_widget(b)
            res.append(b)
        self.add_widget(boite)
        return res

    @mainthread
    def log(self, m):
        self.journal.text += str(m) + "\n"

    # --- fichiers (sélecteur Android natif : aucune permission de stockage requise)
    def intention(self, action, mime):
        from jnius import autoclass
        Intent = autoclass("android.content.Intent")
        i = Intent(action)
        i.addCategory(Intent.CATEGORY_OPENABLE)
        i.setType(mime)
        return i

    def activite(self):
        from jnius import autoclass
        return autoclass("org.kivy.android.PythonActivity").mActivity

    def choisir(self, *_):
        if not ANDROID:
            self.log("Le choix de fichiers fonctionne sur Android. Sur PC : python app_these.py")
            return
        i = self.intention("android.intent.action.OPEN_DOCUMENT", "application/pdf")
        from jnius import autoclass
        i.putExtra(autoclass("android.content.Intent").EXTRA_ALLOW_MULTIPLE, True)
        self.activite().startActivityForResult(i, CHOISIR)

    def enregistrer(self, fmt):
        self.a_enregistrer = self.resultats[fmt]
        if not ANDROID:
            self.log(self.a_enregistrer)
            return
        from jnius import autoclass, cast
        Intent = autoclass("android.content.Intent")
        i = self.intention("android.intent.action.CREATE_DOCUMENT", MIMES[fmt])
        nom = autoclass("java.lang.String")(os.path.basename(self.a_enregistrer))
        i.putExtra(Intent.EXTRA_TITLE, cast("java.lang.CharSequence", nom))
        self.activite().startActivityForResult(i, ENREGISTRER)

    def retour_android(self, code, resultat, data):
        if resultat != -1 or data is None or code not in (CHOISIR, ENREGISTRER):
            return
        try:
            resolveur = self.activite().getContentResolver()
            if code == ENREGISTRER:
                fd = resolveur.openFileDescriptor(data.getData(), "wt").detachFd()
                with open(self.a_enregistrer, "rb") as src, os.fdopen(fd, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                self.log("Fichier enregistré.")
                return
            lot = data.getClipData()
            uris = [lot.getItemAt(k).getUri() for k in range(lot.getItemCount())] if lot else [data.getData()]
            for uri in uris:
                nom = f"document_{len(self.pdfs) + 1}.pdf"
                curseur = resolveur.query(uri, None, None, None, None)
                if curseur:
                    if curseur.moveToFirst():
                        col = curseur.getColumnIndex("_display_name")
                        if col >= 0:
                            nom = os.path.basename(curseur.getString(col))
                    curseur.close()
                dossier = os.path.join(self.entree, str(len(self.pdfs)))
                os.makedirs(dossier, exist_ok=True)
                chemin = os.path.join(dossier, nom)
                fd = resolveur.openFileDescriptor(uri, "r").detachFd()
                with os.fdopen(fd, "rb") as src, open(chemin, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                self.pdfs.append(chemin)
            self.afficher_liste()
        except Exception as e:
            self.log(f"Erreur de fichier : {e}")

    @mainthread
    def afficher_liste(self):
        noms = [os.path.basename(p) for p in self.pdfs]
        debut = f"{len(noms)} PDF : " if noms else ""
        self.liste.text = debut + ", ".join(noms) if noms else "Aucun PDF choisi"

    def vider(self, *_):
        if self.btn.disabled:
            return
        shutil.rmtree(self.entree, ignore_errors=True)
        os.makedirs(self.entree, exist_ok=True)
        self.pdfs = []
        self.afficher_liste()

    def lancer(self, *_):
        if not self.pdfs:
            self.log("Choisissez au moins un PDF.")
            return
        self.btn.disabled = self.save_docx.disabled = self.save_html.disabled = True
        self.journal.text = ""
        args = (list(self.pdfs), self.sortie, "", self.requete.text.strip(),
                int(self.annees.text or 0), int(self.maxi.text or 20))
        email = self.email.text.strip()

        def tache():
            try:
                from these_app import pipeline
                shutil.rmtree(os.path.join(self.sortie, "_images"), ignore_errors=True)
                self.termine(pipeline.generer(*args, email=email, formats=("html", "docx", "md"), log=self.log))
            except Exception as e:
                self.log("Erreur : " + str(e))
                self.log(traceback.format_exc()[-600:])
                self.termine({})
        threading.Thread(target=tache, daemon=True).start()

    @mainthread
    def termine(self, resultats):
        self.resultats = resultats
        self.btn.disabled = False
        self.save_docx.disabled = "docx" not in resultats
        self.save_html.disabled = "html" not in resultats
        if resultats:
            self.log("\nTerminé. Touchez « Enregistrer » pour garder le document.")


class ThesesApp(App):
    title = "Générateur de thèse"

    def build(self):
        Window.softinput_mode = "below_target"
        return Racine(self.user_data_dir)


if __name__ == "__main__":
    ThesesApp().run()
