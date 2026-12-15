#!/usr/bin/env python3
"""FarlouTech : filtre et range des fichiers par format (utile après une récupération)."""
import csv
import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import zipfile
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

SIGNATURES = [
    (b"%PDF", "pdf"), (b"\xff\xd8\xff", "jpg"), (b"\x89PNG", "png"), (b"GIF8", "gif"),
    (b"Rar!", "rar"), (b"7z\xbc\xaf", "7z"), (b"ID3", "mp3"),
    (b"\xd0\xcf\x11\xe0", "ancien_office"),
]
DOUTEUSES = {"", "tmp", "chk", "dat", "bin"}
MARINE, TURQUOISE, FOND, BLANC = "#074877", "#28A0A8", "#F3F7F9", "#FFFFFF"
MAX_LIGNES = 3000  # lignes affichées à l'écran (les actions concernent tous les fichiers filtrés)
POLICE = "Segoe UI" if sys.platform == "win32" else "Helvetica"
LOGO = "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"
ICONE = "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"


def vrai_type(chemin):
    """Devine le format d'après le contenu du fichier."""
    try:
        with open(chemin, "rb") as f:
            debut = f.read(16)
        for signature, ext in SIGNATURES:
            if debut.startswith(signature):
                return ext
        if debut[4:8] == b"ftyp":
            return "heic" if debut[8:12] in (b"heic", b"heix", b"mif1") else "mp4"
        if debut.startswith(b"RIFF"):
            return {b"WAVE": "wav", b"AVI ": "avi", b"WEBP": "webp"}.get(debut[8:12])
        if debut.startswith(b"PK\x03\x04"):
            with zipfile.ZipFile(chemin) as z:
                noms = z.namelist()
            for prefixe, ext in (("word/", "docx"), ("xl/", "xlsx"), ("ppt/", "pptx")):
                if any(n.startswith(prefixe) for n in noms):
                    return ext
            return "zip"
    except (OSError, zipfile.BadZipFile):
        pass
    return None


def categorie(chemin, taille):
    if taille == 0:
        return "vides_0_octet"
    ext = chemin.suffix.lower().lstrip(".")
    if ext in DOUTEUSES:
        return vrai_type(chemin) or ext or "sans_extension"
    return ext


def nom_libre(cible):
    """N'écrase jamais un fichier : ajoute (1), (2)..."""
    nouveau, i = cible, 1
    while nouveau.exists():
        nouveau = cible.with_name(f"{cible.stem} ({i}){cible.suffix}")
        i += 1
    return nouveau


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FarlouTech")
        self.geometry("1100x660")
        self.minsize(900, 500)
        self.configure(bg=FOND)
        self.fichiers, self.visibles, self.historique = [], [], []
        self.categories = []
        self.source = self.destination = None
        self.occupe = False
        self.icone = tk.PhotoImage(data=ICONE)
        self.iconphoto(True, self.icone)
        self.styles()

        haut = tk.Frame(self, bg=BLANC, padx=16, pady=12)
        haut.pack(fill="x")
        self.logo = tk.PhotoImage(data=LOGO)
        tk.Label(haut, image=self.logo, bg=BLANC).pack(side="left")
        ttk.Button(haut, text="2. Dossier de destination", style="Contour.TButton",
                   command=self.choisir_destination).pack(side="right")
        ttk.Button(haut, text="1. Dossier à analyser",
                   command=self.analyser).pack(side="right", padx=8)
        tk.Frame(self, bg=TURQUOISE, height=3).pack(fill="x")

        bas = tk.Frame(self, bg=BLANC, padx=16, pady=10)
        bas.pack(side="bottom", fill="x")
        for texte, style, action in (
                ("Copier et trier", "TButton", lambda: self.trier(False)),
                ("Déplacer et trier", "TButton", lambda: self.trier(True)),
                ("Mettre à supprimer", "Contour.TButton", self.ecarter),
                ("Annuler la dernière action", "Contour.TButton", self.annuler)):
            ttk.Button(bas, text=texte, style=style, command=action).pack(side="left", padx=(0, 8))
        tk.Label(bas, text="farloutech@gmail.com", bg=BLANC, fg=MARINE,
                 font=(POLICE, 9)).pack(side="right")

        self.etat = tk.Label(self, text="Choisissez un dossier à analyser.", bg=FOND,
                             fg=MARINE, font=(POLICE, 10), anchor="w", padx=16, pady=6)
        self.etat.pack(side="bottom", fill="x")

        gauche = tk.Frame(self, bg=MARINE, padx=12, pady=12)
        gauche.pack(side="left", fill="y")
        tk.Label(gauche, text="Formats trouvés", bg=MARINE, fg=BLANC,
                 font=(POLICE, 12, "bold")).pack(anchor="w", pady=(0, 8))
        self.types = tk.Listbox(gauche, selectmode="multiple", width=24, exportselection=False,
                                bg=MARINE, fg=BLANC, selectbackground=TURQUOISE,
                                selectforeground=BLANC, font=(POLICE, 11), bd=0,
                                highlightthickness=0, activestyle="none")
        self.types.pack(fill="y", expand=True)
        self.types.bind("<<ListboxSelect>>", lambda _: self.afficher())

        droite = tk.Frame(self, bg=FOND, padx=16, pady=12)
        droite.pack(side="left", fill="both", expand=True)
        ligne = tk.Frame(droite, bg=FOND)
        ligne.pack(fill="x", pady=(0, 10))
        tk.Label(ligne, text="Rechercher un nom", bg=FOND, fg=MARINE,
                 font=(POLICE, 10, "bold")).pack(side="left", padx=(0, 8))
        self.recherche = tk.StringVar()
        self.recherche.trace_add("write", lambda *_: self.afficher())
        ttk.Entry(ligne, textvariable=self.recherche, font=(POLICE, 11)).pack(
            side="left", fill="x", expand=True)

        self.table = ttk.Treeview(droite, columns=("nom", "type", "taille", "dossier"), show="headings")
        for col, titre, largeur in (("nom", "Nom", 250), ("type", "Format", 90),
                                    ("taille", "Taille (Ko)", 90), ("dossier", "Dossier", 300)):
            self.table.heading(col, text=titre, anchor="w")
            self.table.column(col, width=largeur)
        barre = ttk.Scrollbar(droite, command=self.table.yview)
        self.table.configure(yscrollcommand=barre.set)
        barre.pack(side="right", fill="y")
        self.table.pack(side="left", fill="both", expand=True)
        self.table.bind("<Double-1>", self.ouvrir)

    def styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TButton", background=MARINE, foreground=BLANC, bordercolor=MARINE,
                    lightcolor=MARINE, darkcolor=MARINE, font=(POLICE, 10, "bold"), padding=(14, 7))
        s.map("TButton", background=[("active", "#0B5F9C")])
        s.configure("Contour.TButton", background=BLANC, foreground=MARINE, bordercolor=TURQUOISE,
                    lightcolor=BLANC, darkcolor=BLANC)
        s.map("Contour.TButton", background=[("active", "#E3F4F5")])
        s.configure("Treeview", font=(POLICE, 10), rowheight=28, background=BLANC,
                    fieldbackground=BLANC, borderwidth=0)
        s.map("Treeview", background=[("selected", TURQUOISE)], foreground=[("selected", BLANC)])
        s.configure("Treeview.Heading", background="#E3F4F5", foreground=MARINE,
                    font=(POLICE, 10, "bold"), padding=6, relief="flat")

    # --- tâches longues en arrière-plan ---
    def lancer(self, travail, fin):
        self.occupe = True
        self.etat.config(text="Travail en cours, patientez...")
        resultat = {}

        def executer():
            try:
                resultat["ok"] = travail()
            except Exception as e:
                resultat["erreur"] = e

        fil = threading.Thread(target=executer, daemon=True)
        fil.start()

        def surveiller():
            if fil.is_alive():
                self.after(150, surveiller)
                return
            self.occupe = False
            if "erreur" in resultat:
                messagebox.showerror("Erreur", str(resultat["erreur"]))
            else:
                fin(resultat["ok"])

        surveiller()

    def analyser(self):
        if self.occupe:
            return
        dossier = filedialog.askdirectory(title="Dossier à analyser")
        if not dossier:
            return
        self.source = Path(dossier).resolve()
        self.destination = None
        self.historique = []

        def travail():
            liste = []
            for racine, _, noms in os.walk(self.source):
                for nom in noms:
                    p = Path(racine) / nom
                    try:
                        if not p.is_symlink():
                            taille = p.stat().st_size
                            liste.append((p, categorie(p, taille), taille))
                    except OSError:
                        pass
            return liste

        self.lancer(travail, self.charger)

    def charger(self, liste):
        self.fichiers = liste
        compte = {}
        for _, cat, _ in liste:
            compte[cat] = compte.get(cat, 0) + 1
        self.categories = sorted(compte)
        self.types.delete(0, "end")
        for cat in self.categories:
            self.types.insert("end", f"{cat}  ({compte[cat]})")
        self.afficher()

    def afficher(self):
        choisis = {self.categories[i] for i in self.types.curselection()}
        mot = self.recherche.get().lower()
        self.visibles = [f for f in self.fichiers
                         if (not choisis or f[1] in choisis) and mot in f[0].name.lower()]
        self.table.delete(*self.table.get_children())
        for i, (p, cat, taille) in enumerate(self.visibles[:MAX_LIGNES]):
            self.table.insert("", "end", iid=str(i),
                              values=(p.name, cat, f"{taille / 1024:.1f}", str(p.parent)))
        n = len(self.visibles)
        if n > MAX_LIGNES:
            self.etat.config(text=f"{n} fichiers correspondent ({MAX_LIGNES} affichés). "
                                  f"Les boutons agissent sur les {n}.")
        else:
            self.etat.config(text=f"{n} fichier(s) affiché(s) sur {len(self.fichiers)}")

    def ouvrir(self, evenement):
        ligne = self.table.identify_row(evenement.y)
        if not ligne:
            return
        dossier = self.visibles[int(ligne)][0].parent
        if sys.platform == "win32":
            os.startfile(dossier)
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(dossier)])

    def choisir_destination(self):
        if not self.source:
            messagebox.showinfo("Info", "Choisissez d'abord le dossier à analyser.")
            return False
        dossier = filedialog.askdirectory(title="Dossier de destination")
        if not dossier:
            return False
        dest = Path(dossier).resolve()
        if dest == self.source or self.source in dest.parents or dest in self.source.parents:
            messagebox.showwarning("Attention", "La destination doit être séparée du dossier analysé.")
            return False
        self.destination = dest
        return True

    # --- actions ---
    def transferer(self, elements, deplacer, sous_dossier):
        if self.occupe or not elements:
            return
        if not self.destination and not self.choisir_destination():
            return
        verbe = "Déplacer" if deplacer else "Copier"
        if not messagebox.askyesno("Confirmer", f"{verbe} {len(elements)} fichier(s) ?"):
            return

        def travail():
            faits, erreurs = [], 0
            self.destination.mkdir(exist_ok=True)
            with open(self.destination / "journal_tri.csv", "a", newline="", encoding="utf-8") as f:
                journal = csv.writer(f)
                for element in elements:
                    p, cat, _ = element
                    try:
                        dossier = self.destination / sous_dossier / cat
                        dossier.mkdir(parents=True, exist_ok=True)
                        nom = p.name
                        if p.suffix.lower().lstrip(".") in DOUTEUSES and cat not in DOUTEUSES | {"sans_extension", "vides_0_octet"}:
                            nom = f"{p.name}.{cat}"  # redonne la bonne extension
                        cible = nom_libre(dossier / nom)
                        (shutil.move if deplacer else shutil.copy2)(str(p), str(cible))
                        faits.append((element, cible))
                        journal.writerow([verbe, p, cible])
                    except OSError:
                        erreurs += 1
            return faits, erreurs

        def fin(resultat):
            faits, erreurs = resultat
            self.historique.append((deplacer, faits))
            if deplacer:
                partis = {e[0] for e, _ in faits}
                self.charger([x for x in self.fichiers if x[0] not in partis])
            self.etat.config(text=f"{len(faits)} fichier(s) traité(s), {erreurs} erreur(s)")

        self.lancer(travail, fin)

    def trier(self, deplacer):
        self.transferer(list(self.visibles), deplacer, "Tries")

    def ecarter(self):
        lignes = self.table.selection()
        if lignes:
            elements = [self.visibles[int(i)] for i in lignes]
        elif self.types.curselection() or self.recherche.get():
            elements = list(self.visibles)
        else:
            messagebox.showinfo("Info", "Sélectionnez d'abord un format ou des fichiers.")
            return
        self.transferer(elements, True, "_A_SUPPRIMER")

    def annuler(self):
        if self.occupe or not self.historique:
            return
        deplacer, faits = self.historique.pop()

        def travail():
            revenus, erreurs = [], 0
            for (origine, cat, taille), cible in faits:
                try:
                    if deplacer:
                        retour = nom_libre(origine)
                        shutil.move(str(cible), str(retour))
                        revenus.append((retour, cat, taille))
                    else:
                        cible.unlink()
                except OSError:
                    erreurs += 1
            return revenus, erreurs

        def fin(resultat):
            revenus, erreurs = resultat
            self.charger(self.fichiers + revenus)
            self.etat.config(text=f"Action annulée, {erreurs} erreur(s)")

        self.lancer(travail, fin)


if __name__ == "__main__":
    App().mainloop()
