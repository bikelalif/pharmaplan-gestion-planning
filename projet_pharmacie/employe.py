import sqlite3
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QDateEdit, QMessageBox,
    QTableWidget, QTableWidgetItem, QTimeEdit, QSizePolicy, QTabWidget
)
from PyQt5.QtCore import QDate, QTime
from agenda import VueAgenda  # Assure-toi que VueAgenda est importable comme dans le code gérant


class FenetreEmploye(QMainWindow):
    def __init__(self, utilisateur, login_window=None):
        super().__init__()
        self.utilisateur = utilisateur
        self.login_window = login_window
        self.setWindowTitle(f"Employé - {utilisateur}")
        self.setGeometry(200, 100, 750, 500)

        self.tabs = QTabWidget()

        self.onglet_evenements = QWidget()
        self.init_onglet_evenements()
        self.tabs.addTab(self.onglet_evenements, "Événements")

        self.vue_agenda = VueAgenda(utilisateur=self.utilisateur)
        self.tabs.addTab(self.vue_agenda, "Planning")

        layout = QVBoxLayout()
        self.bouton_deconnexion = QPushButton("Déconnexion")
        self.bouton_deconnexion.clicked.connect(self.deconnexion)
        layout.addWidget(self.bouton_deconnexion)
        layout.addWidget(self.tabs)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def deconnexion(self):
        self.close()
        if self.login_window:
            self.login_window.reset_fields()
            self.login_window.show()

    def init_onglet_evenements(self):
        layout = QVBoxLayout()

        label = QLabel(f"Ajouter un événement pour {self.utilisateur} :")

        self.date_picker = QDateEdit()
        self.date_picker.setDate(QDate.currentDate())

        self.heure_debut = QTimeEdit()
        self.heure_debut.setDisplayFormat("HH:mm")
        self.heure_debut.setTime(QTime.currentTime())

        self.heure_fin = QTimeEdit()
        self.heure_fin.setDisplayFormat("HH:mm")
        self.heure_fin.setTime(QTime.currentTime().addSecs(3600))

        self.type_box = QComboBox()
        self.type_box.addItems(["travail", "congé", "maladie", "imprévu"])

        bouton_ajouter = QPushButton("Ajouter")
        bouton_ajouter.clicked.connect(self.ajouter_evenement)

        self.bouton_supprimer = QPushButton("Supprimer l’événement sélectionné")
        self.bouton_supprimer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.bouton_supprimer.clicked.connect(self.supprimer_evenement)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Date", "Heure", "Événement"])

        form_layout = QHBoxLayout()
        form_layout.addWidget(self.date_picker)
        form_layout.addWidget(self.heure_debut)
        form_layout.addWidget(self.heure_fin)
        form_layout.addWidget(self.type_box)
        form_layout.addWidget(bouton_ajouter)

        layout.addWidget(label)
        layout.addLayout(form_layout)
        layout.addWidget(self.table)
        layout.addWidget(self.bouton_supprimer)

        self.onglet_evenements.setLayout(layout)

        self.charger_evenements()

    def ajouter_evenement(self):
        date = self.date_picker.date().toString("yyyy-MM-dd")
        heure_deb = self.heure_debut.time().toString("HH:mm")
        heure_fin = self.heure_fin.time().toString("HH:mm")
        type_evt = self.type_box.currentText()

        if heure_deb >= heure_fin:
            QMessageBox.warning(self, "Erreur", "L'heure de fin doit être après l'heure de début.")
            return

        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO plannings (utilisateur, date, type_evenement, heure_debut, heure_fin) VALUES (?, ?, ?, ?, ?)",
            (self.utilisateur, date, type_evt, heure_deb, heure_fin)
        )
        conn.commit()
        conn.close()

        self.charger_evenements()

    def charger_evenements(self):
        self.table.setRowCount(0)

        conn = sqlite3.connect("utilisateurs.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT date, heure_debut, heure_fin, type_evenement FROM plannings WHERE utilisateur = ? ORDER BY date",
            (self.utilisateur,)
        )
        resultats = cursor.fetchall()
        conn.close()

        for ligne, (date, h_deb, h_fin, evt) in enumerate(resultats):
            self.table.insertRow(ligne)
            self.table.setItem(ligne, 0, QTableWidgetItem(date))
            self.table.setItem(ligne, 1, QTableWidgetItem(f"{h_deb} - {h_fin}"))
            self.table.setItem(ligne, 2, QTableWidgetItem(evt))

    def supprimer_evenement(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Attention", "Aucune ligne sélectionnée.")
            return

        date = self.table.item(selected, 0).text()
        heure = self.table.item(selected, 1).text()
        type_evt = self.table.item(selected, 2).text()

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

            self.charger_evenements()