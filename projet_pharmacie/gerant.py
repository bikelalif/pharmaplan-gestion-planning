import sqlite3
import bcrypt

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QMessageBox,
    QTableWidget, QTableWidgetItem, QDateEdit, QTimeEdit
)
from PyQt5.QtCore import QDate, QTime
from employe import FenetreEmploye
from agenda import VueAgenda
from user import OngletEmployes
from user_agenda import AgendaVisuelEmployes

class OngletEmployesComplet(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        self.tabs = QTabWidget()
        self.evenements_tab = OngletEmployes(mode="ajout")
        self.agenda_tab = AgendaVisuelEmployes()

        self.tabs.addTab(self.evenements_tab, "Événements")
        self.tabs.addTab(self.agenda_tab, "Planning")

        layout.addWidget(self.tabs)
        self.setLayout(layout)


class FenetreGerant(QMainWindow):
    def __init__(self, utilisateur, login_window=None):
        super().__init__()
        self.utilisateur = utilisateur
        self.login_window = login_window
        self.setWindowTitle(f"Gérant - {utilisateur}")
        self.setGeometry(200, 100, 800, 600)

        self.bouton_deconnexion = QPushButton("Déconnexion")
        self.bouton_deconnexion.setFixedWidth(100)
        self.bouton_deconnexion.clicked.connect(self.deconnexion)

        top_layout = QHBoxLayout()
        top_layout.addStretch()
        top_layout.addWidget(self.bouton_deconnexion)

        self.tabs = QTabWidget()

        self.onglet_utilisateurs = QWidget()
        self.init_onglet_utilisateurs()
        self.tabs.addTab(self.onglet_utilisateurs, "Gestion")

        self.onglet_employes_complet = OngletEmployesComplet()
        self.tabs.addTab(self.onglet_employes_complet, "Employés")

        self.onglet_mon_planning = QWidget()
        self.init_onglet_mon_planning()
        self.tabs.addTab(self.onglet_mon_planning, "Événements")

        self.vue_agenda = VueAgenda()
        self.tabs.addTab(self.vue_agenda, "Planning")

        main_layout = QVBoxLayout()
        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.tabs)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    def deconnexion(self):
        self.close()
        if self.login_window:
            self.login_window.reset_fields()
            self.login_window.show()

    def init_onglet_utilisateurs(self):
        layout = QVBoxLayout()

        label = QLabel("Ajouter un utilisateur :")
        self.champ_identifiant = QLineEdit()
        self.champ_identifiant.setPlaceholderText("Identifiant")

        self.champ_mdp = QLineEdit()
        self.champ_mdp.setPlaceholderText("Mot de passe")
        self.champ_mdp.setEchoMode(QLineEdit.Password)

        self.champ_role = QComboBox()
        self.champ_role.addItems(["employe"])  # restriction ici !

        bouton_ajout = QPushButton("Ajouter utilisateur")
        bouton_ajout.clicked.connect(self.ajouter_utilisateur)

        self.table_utilisateurs = QTableWidget()
        self.table_utilisateurs.setColumnCount(2)
        self.table_utilisateurs.setHorizontalHeaderLabels(["Identifiant", "Rôle"])

        bouton_supprimer = QPushButton("Supprimer utilisateur sélectionné")
        bouton_supprimer.clicked.connect(self.supprimer_utilisateur)

        bouton_refresh = QPushButton("Actualiser")
        bouton_refresh.clicked.connect(self.charger_utilisateurs)

        form_layout = QHBoxLayout()
        form_layout.addWidget(self.champ_identifiant)
        form_layout.addWidget(self.champ_mdp)
        form_layout.addWidget(self.champ_role)
        form_layout.addWidget(bouton_ajout)

        layout.addWidget(label)
        layout.addLayout(form_layout)
        layout.addWidget(self.table_utilisateurs)
        layout.addWidget(bouton_supprimer)
        layout.addWidget(bouton_refresh)
        self.onglet_utilisateurs.setLayout(layout)

        self.charger_utilisateurs()

    def charger_utilisateurs(self):
        self.table_utilisateurs.setRowCount(0)
        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT identifiant, role FROM utilisateurs WHERE role = 'employe'")
        for i, (identifiant, role) in enumerate(cursor.fetchall()):
            self.table_utilisateurs.insertRow(i)
            self.table_utilisateurs.setItem(i, 0, QTableWidgetItem(identifiant))
            self.table_utilisateurs.setItem(i, 1, QTableWidgetItem(role))
        conn.close()

    def supprimer_utilisateur(self):
        selected = self.table_utilisateurs.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Attention", "Aucune ligne sélectionnée.")
            return

        identifiant = self.table_utilisateurs.item(selected, 0).text()
        if identifiant == self.utilisateur:
            QMessageBox.warning(self, "Erreur", "Vous ne pouvez pas supprimer votre propre compte.")
            return

        confirm = QMessageBox.question(
            self, "Confirmation", f"Supprimer l'utilisateur {identifiant} ?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM utilisateurs WHERE identifiant = ?", (identifiant,))
            cursor.execute("DELETE FROM plannings WHERE utilisateur = ?", (identifiant,))
            conn.commit()
            conn.close()
            self.charger_utilisateurs()

    def ajouter_utilisateur(self):
        identifiant = self.champ_identifiant.text()
        mdp = self.champ_mdp.text()
        role = self.champ_role.currentText()

        if not identifiant or not mdp:
            QMessageBox.warning(self, "Erreur", "Identifiant et mot de passe obligatoires.")
            return

        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT identifiant FROM utilisateurs WHERE identifiant = ?", (identifiant,))
        if cursor.fetchone():
            QMessageBox.critical(self, "Erreur", "Cet identifiant est déjà utilisé.")
            conn.close()
            return

        mdp_hash = bcrypt.hashpw(mdp.encode(), bcrypt.gensalt()).decode()
        try:
            cursor.execute(
                "INSERT INTO utilisateurs (identifiant, mot_de_passe, role) VALUES (?, ?, ?)",
                (identifiant, mdp_hash, role)
            )
            conn.commit()
            QMessageBox.information(self, "Succès", f"Utilisateur {identifiant} ajouté.")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur inattendue : {str(e)}")
        finally:
            conn.close()
        self.champ_identifiant.clear()
        self.champ_mdp.clear()
        self.charger_utilisateurs()

    def init_onglet_mon_planning(self):
        layout = QVBoxLayout()

        label = QLabel(f"Ajouter un événement pour {self.utilisateur} :")

        self.date_picker_gerant = QDateEdit()
        self.date_picker_gerant.setDate(QDate.currentDate())

        self.heure_debut_gerant = QTimeEdit()
        self.heure_debut_gerant.setDisplayFormat("HH:mm")
        self.heure_debut_gerant.setTime(QTime(9, 0))

        self.heure_fin_gerant = QTimeEdit()
        self.heure_fin_gerant.setDisplayFormat("HH:mm")
        self.heure_fin_gerant.setTime(QTime(10, 0))

        self.type_box_gerant = QComboBox()
        self.type_box_gerant.addItems(["travail", "congé", "maladie", "imprévu"])

        bouton_ajouter = QPushButton("Ajouter")
        bouton_ajouter.clicked.connect(self.ajouter_evenement_gerant)

        self.bouton_supprimer_gerant = QPushButton("Supprimer l’événement sélectionné")
        self.bouton_supprimer_gerant.clicked.connect(self.supprimer_evenement_gerant)

        form_layout = QHBoxLayout()
        form_layout.addWidget(self.date_picker_gerant)
        form_layout.addWidget(self.heure_debut_gerant)
        form_layout.addWidget(self.heure_fin_gerant)
        form_layout.addWidget(self.type_box_gerant)
        form_layout.addWidget(bouton_ajouter)

        self.table_gerant = QTableWidget()
        self.table_gerant.setColumnCount(3)
        self.table_gerant.setHorizontalHeaderLabels(["Date", "Heure", "Événement"])

        layout.addWidget(label)
        layout.addLayout(form_layout)
        layout.addWidget(self.table_gerant)
        layout.addWidget(self.bouton_supprimer_gerant)

        self.onglet_mon_planning.setLayout(layout)
        self.charger_evenements_gerant()

    def ajouter_evenement_gerant(self):
        date = self.date_picker_gerant.date().toString("yyyy-MM-dd")
        heure_debut = self.heure_debut_gerant.time().toString("HH:mm")
        heure_fin = self.heure_fin_gerant.time().toString("HH:mm")
        type_evt = self.type_box_gerant.currentText()

        if heure_debut >= heure_fin:
            QMessageBox.warning(self, "Erreur", "L'heure de fin doit être après l'heure de début.")
            return

        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO plannings (utilisateur, date, type_evenement, heure_debut, heure_fin) VALUES (?, ?, ?, ?, ?)",
            (self.utilisateur, date, type_evt, heure_debut, heure_fin)
        )
        conn.commit()
        conn.close()
        self.charger_evenements_gerant()

    def charger_evenements_gerant(self):
        self.table_gerant.setRowCount(0)
        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute("SELECT date, heure_debut, heure_fin, type_evenement FROM plannings WHERE utilisateur = ? ORDER BY date", (self.utilisateur,))
        resultats = cursor.fetchall()
        conn.close()

        for ligne, (date, heure_deb, heure_fin, evt) in enumerate(resultats):
            self.table_gerant.insertRow(ligne)
            self.table_gerant.setItem(ligne, 0, QTableWidgetItem(date))
            self.table_gerant.setItem(ligne, 1, QTableWidgetItem(f"{heure_deb} - {heure_fin}"))
            self.table_gerant.setItem(ligne, 2, QTableWidgetItem(evt))

    def supprimer_evenement_gerant(self):
        selected = self.table_gerant.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Attention", "Aucune ligne sélectionnée.")
            return

        date = self.table_gerant.item(selected, 0).text()
        heure = self.table_gerant.item(selected, 1).text()
        type_evt = self.table_gerant.item(selected, 2).text()
        heure_deb, heure_fin = heure.split(" - ")

        confirm = QMessageBox.question(
            self, "Confirmation",
            f"Supprimer l’événement '{type_evt}' du {date} ({heure}) ?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM plannings WHERE utilisateur = ? AND date = ? AND type_evenement = ? AND heure_debut = ? AND heure_fin = ?",
                (self.utilisateur, date, type_evt, heure_deb, heure_fin)
            )
            conn.commit()
            conn.close()
            self.charger_evenements_gerant()