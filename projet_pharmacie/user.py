import sqlite3
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QComboBox, QPushButton, QHBoxLayout, QDateEdit, QTimeEdit,
    QMessageBox
)
from PyQt5.QtCore import QDate, QTime

class OngletEmployes(QWidget):
    def __init__(self, mode="ajout", roles_autorises=("employe",), parent=None):
        super().__init__(parent)
        self.mode = mode
        self.roles_autorises = roles_autorises
        self.utilisateur_actuel = None

        layout = QVBoxLayout()

        self.utilisateur_box = QComboBox()
        self.bouton_actualiser = QPushButton("Actualiser")
        self.bouton_actualiser.clicked.connect(self.charger_utilisateurs)
        self.utilisateur_box.currentIndexChanged.connect(self.charger_evenements)

        hlayout_top = QHBoxLayout()
        hlayout_top.addWidget(QLabel("Utilisateur :"))
        hlayout_top.addWidget(self.utilisateur_box)
        hlayout_top.addWidget(self.bouton_actualiser)

        layout.addLayout(hlayout_top)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Date", "Heure", "Événement"])
        layout.addWidget(self.table)

        if self.mode == "ajout":
            self.date_picker = QDateEdit()
            self.date_picker.setDate(QDate.currentDate())

            self.heure_debut = QTimeEdit()
            self.heure_debut.setDisplayFormat("HH:mm")
            self.heure_debut.setTime(QTime(9, 0))

            self.heure_fin = QTimeEdit()
            self.heure_fin.setDisplayFormat("HH:mm")
            self.heure_fin.setTime(QTime(10, 0))

            self.type_box = QComboBox()
            self.type_box.addItems(["travail", "congé", "maladie", "imprévu"])

            self.bouton_ajouter = QPushButton("Ajouter")
            self.bouton_ajouter.clicked.connect(self.ajouter_evenement)

            self.bouton_supprimer = QPushButton("Supprimer")
            self.bouton_supprimer.clicked.connect(self.supprimer_evenement)

            form_layout = QHBoxLayout()
            form_layout.addWidget(self.date_picker)
            form_layout.addWidget(self.heure_debut)
            form_layout.addWidget(self.heure_fin)
            form_layout.addWidget(self.type_box)
            form_layout.addWidget(self.bouton_ajouter)
            layout.addLayout(form_layout)

            layout.addWidget(self.bouton_supprimer)

        self.setLayout(layout)
        self.charger_utilisateurs()

    def charger_utilisateurs(self):
        self.utilisateur_box.clear()
        try:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            placeholder = ','.join('?' for _ in self.roles_autorises)
            cursor.execute(f"SELECT identifiant FROM utilisateurs WHERE role IN ({placeholder})", self.roles_autorises)
            utilisateurs = cursor.fetchall()
            conn.close()
            for (identifiant,) in utilisateurs:
                self.utilisateur_box.addItem(identifiant)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur chargement utilisateurs : {e}")

    def charger_evenements(self):
        utilisateur = self.utilisateur_box.currentText()
        if not utilisateur:
            return
        self.table.setRowCount(0)
        try:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute("SELECT date, heure_debut, heure_fin, type_evenement FROM plannings WHERE utilisateur = ? ORDER BY date", (utilisateur,))
            evenements = cursor.fetchall()
            conn.close()
            for i, (date, heure_deb, heure_fin, evt) in enumerate(evenements):
                self.table.insertRow(i)
                self.table.setItem(i, 0, QTableWidgetItem(date))
                self.table.setItem(i, 1, QTableWidgetItem(f"{heure_deb} - {heure_fin}"))
                self.table.setItem(i, 2, QTableWidgetItem(evt))
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur chargement plannings : {e}")

    def ajouter_evenement(self):
        utilisateur = self.utilisateur_box.currentText()
        date = self.date_picker.date().toString("yyyy-MM-dd")
        heure_debut = self.heure_debut.time().toString("HH:mm")
        heure_fin = self.heure_fin.time().toString("HH:mm")
        type_evt = self.type_box.currentText()

        if self.heure_debut.time() >= self.heure_fin.time():
            QMessageBox.critical(self, "Erreur", "Heure début >= heure fin")
            return

        try:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM plannings
                WHERE utilisateur = ? AND date = ? AND (
                    (heure_debut <= ? AND heure_fin > ?) OR
                    (heure_debut < ? AND heure_fin >= ?)
                )
            """, (utilisateur, date, heure_debut, heure_debut, heure_fin, heure_fin))
            conflit = cursor.fetchone()
            if conflit:
                QMessageBox.warning(self, "Conflit", "Un événement existe déjà à cette heure.")
                conn.close()
                return
            cursor.execute("""
                INSERT INTO plannings (utilisateur, date, type_evenement, heure_debut, heure_fin)
                VALUES (?, ?, ?, ?, ?)
            """, (utilisateur, date, type_evt, heure_debut, heure_fin))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Succès", "Événement ajouté !")
            self.charger_evenements()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur ajout événement : {e}")

    def supprimer_evenement(self):
        utilisateur = self.utilisateur_box.currentText()
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Erreur", "Aucune ligne sélectionnée")
            return

        date = self.table.item(selected, 0).text()
        heure = self.table.item(selected, 1).text()
        type_evt = self.table.item(selected, 2).text()
        heure_deb, heure_fin = heure.split(" - ")

        try:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM plannings
                WHERE utilisateur = ? AND date = ? AND type_evenement = ? AND heure_debut = ? AND heure_fin = ?
            """, (utilisateur, date, type_evt, heure_deb, heure_fin))
            conn.commit()
            conn.close()
            self.charger_evenements()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur suppression événement : {e}")
