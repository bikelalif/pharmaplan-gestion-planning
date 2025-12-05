from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGraphicsView, QGraphicsScene, QComboBox, QMessageBox
from PyQt5.QtGui import QBrush, QColor, QPen, QFont
from PyQt5.QtCore import Qt, QRectF, QDate
import sqlite3
from datetime import datetime, timedelta, date

class AgendaVisuelUtilisateurs(QWidget):
    def __init__(self):
        super().__init__()

        self.date_lundi = self.get_date_lundi(QDate.currentDate())

        layout = QVBoxLayout()

        self.utilisateur_box = QComboBox()
        self.utilisateur_box.currentIndexChanged.connect(self.mettre_a_jour_affichage)
        self.bouton_actualiser = QPushButton("Actualiser")
        self.bouton_actualiser.clicked.connect(self.actualiser_utilisateurs)

        nav_layout = QHBoxLayout()
        self.label_lundi = QLabel()
        self.label_semaine = QLabel()
        self.bouton_prec = QPushButton("< Semaine préc")
        self.bouton_suiv = QPushButton("Semaine suiv >")
        self.bouton_prec.clicked.connect(self.semaine_precedente)
        self.bouton_suiv.clicked.connect(self.semaine_suivante)
        nav_layout.addWidget(self.label_lundi)
        nav_layout.addStretch()
        nav_layout.addWidget(self.bouton_prec)
        nav_layout.addWidget(self.label_semaine)
        nav_layout.addWidget(self.bouton_suiv)
        nav_layout.addWidget(self.utilisateur_box)
        nav_layout.addWidget(self.bouton_actualiser)

        self.vue = QGraphicsView()
        self.scene = QGraphicsScene()
        self.vue.setScene(self.scene)

        layout.addLayout(nav_layout)
        layout.addWidget(self.vue)
        self.setLayout(layout)

        self.actualiser_utilisateurs()

    def get_date_lundi(self, qdate):
        while qdate.dayOfWeek() != 1:
            qdate = qdate.addDays(-1)
        return qdate

    def semaine_precedente(self):
        self.date_lundi = self.date_lundi.addDays(-7)
        self.mettre_a_jour_affichage()

    def semaine_suivante(self):
        self.date_lundi = self.date_lundi.addDays(7)
        self.mettre_a_jour_affichage()

    def actualiser_utilisateurs(self):
        self.utilisateur_box.clear()
        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT identifiant FROM utilisateurs WHERE role = 'employe' OR role = 'gerant'")
        utilisateurs = cursor.fetchall()
        conn.close()

        for (identifiant,) in utilisateurs:
            self.utilisateur_box.addItem(identifiant)
        self.mettre_a_jour_affichage()

    def mettre_a_jour_affichage(self):
        self.scene.clear()
        semaine = self.date_lundi.weekNumber()[0]
        annee = self.date_lundi.year()
        self.label_lundi.setText(f"Lundi : {self.date_lundi.toString('dddd dd MMMM yyyy')}")
        self.label_semaine.setText(f"Semaine {semaine} - {annee}")

        heure_debut, heure_fin = 7, 20
        ligne_hauteur = 60
        colonne_largeur = 120
        marge_gauche = 60
        marge_haut = 40

        jours = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
        for j, jour in enumerate(jours):
            date_jour = self.date_lundi.addDays(j).toString("dd/MM")
            self.scene.addText(f"{jour}\n{date_jour}").setPos(marge_gauche + j * colonne_largeur + 10, 10)

        for h in range(heure_debut, heure_fin + 1):
            self.scene.addText(f"{h}h").setPos(10, marge_haut + (h - heure_debut) * ligne_hauteur)

        pen = QPen(Qt.gray)
        for j in range(7):
            for h in range(heure_debut, heure_fin):
                rect = QRectF(marge_gauche + j * colonne_largeur, marge_haut + (h - heure_debut) * ligne_hauteur, colonne_largeur, ligne_hauteur)
                self.scene.addRect(rect, pen)

        self.afficher_evenements(marge_gauche, marge_haut, ligne_hauteur, colonne_largeur, heure_debut)

    def afficher_evenements(self, marge_gauche, marge_haut, ligne_hauteur, colonne_largeur, heure_debut):
        utilisateur = self.utilisateur_box.currentText()
        if not utilisateur:
            return

        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT date, type_evenement, heure_debut, heure_fin FROM plannings WHERE utilisateur = ?", (utilisateur,))
            evenements = cursor.fetchall()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible de se connecter à la base : {e}")
            return
        finally:
            conn.close()

        couleurs = {
            "travail": QColor("lightgreen"),
            "congé": QColor("lightskyblue"),
            "maladie": QColor("lightcoral"),
            "imprévu": QColor("orange")
        }

        for date_str, type_evt, heure_deb, heure_fin in evenements:
            try:
                date_evt = datetime.strptime(date_str, "%Y-%m-%d").date()
                heure_deb_obj = datetime.strptime(heure_deb, "%H:%M").time()
                heure_fin_obj = datetime.strptime(heure_fin, "%H:%M").time()
            except:
                continue

            lundi = date(self.date_lundi.year(), self.date_lundi.month(), self.date_lundi.day())
            if not (lundi <= date_evt <= lundi + timedelta(days=6)):
                continue

            jour_index = date_evt.weekday()
            debut_minutes = heure_deb_obj.hour * 60 + heure_deb_obj.minute
            fin_minutes = heure_fin_obj.hour * 60 + heure_fin_obj.minute
            top = marge_haut + ((debut_minutes - heure_debut * 60) / 60) * ligne_hauteur
            height = ((fin_minutes - debut_minutes) / 60) * ligne_hauteur
            left = marge_gauche + jour_index * colonne_largeur

            rect = QRectF(left + 1, top + 1, colonne_largeur - 2, height - 2)
            brush = QBrush(couleurs.get(type_evt, QColor("lightgray")))
            block = self.scene.addRect(rect, QPen(Qt.black), brush)

            text = self.scene.addText(f"{type_evt}\n{heure_deb}-{heure_fin}")
            text.setFont(QFont("Arial", 8))
            text.setDefaultTextColor(Qt.black)
            text.setPos(left + 5, top + 5)