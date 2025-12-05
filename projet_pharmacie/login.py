import sys
import sqlite3
import bcrypt

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
from employe import FenetreEmploye
from gerant import FenetreGerant
from admin import FenetreAdmin


class FenetreLogin(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Connexion")
        self.resize(300, 180)

        self.champ_identifiant = QLineEdit()
        self.champ_identifiant.setPlaceholderText("Identifiant")

        self.champ_mdp = QLineEdit()
        self.champ_mdp.setPlaceholderText("Mot de passe")
        self.champ_mdp.setEchoMode(QLineEdit.Password)

        self.bouton_connexion = QPushButton("Se connecter")
        self.bouton_connexion.clicked.connect(self.verifier_connexion)

        # Appuyer sur Entrée lance la connexion
        self.champ_identifiant.returnPressed.connect(self.verifier_connexion)
        self.champ_mdp.returnPressed.connect(self.verifier_connexion)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Identifiant :"))
        layout.addWidget(self.champ_identifiant)
        layout.addWidget(QLabel("Mot de passe :"))
        layout.addWidget(self.champ_mdp)
        layout.addWidget(self.bouton_connexion)

        self.setLayout(layout)

    def verifier_connexion(self):
        identifiant = self.champ_identifiant.text()
        mot_de_passe = self.champ_mdp.text()

        try:
            conn = sqlite3.connect("utilisateurs.db")
            cursor = conn.cursor()
            cursor.execute("SELECT mot_de_passe, role FROM utilisateurs WHERE identifiant = ?", (identifiant,))
            result = cursor.fetchone()
            conn.close()

            if result and bcrypt.checkpw(mot_de_passe.encode(), result[0].encode()):
                role = result[1]
                self.ouvrir_session(role, identifiant)
            else:
                QMessageBox.critical(self, "Erreur", "Identifiants incorrects")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible de se connecter à la base :\n{e}")

    def ouvrir_session(self, role, identifiant):
        self.hide()
        if role == "admin":
            self.fenetre = FenetreAdmin(utilisateur=identifiant, login_window=self)
        elif role == "gerant":
            self.fenetre = FenetreGerant(utilisateur=identifiant, login_window=self)
        else:
            self.fenetre = FenetreEmploye(utilisateur=identifiant, login_window=self)
        self.fenetre.show()

    def reset_fields(self):
        self.champ_identifiant.clear()
        self.champ_mdp.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    fenetre = FenetreLogin()
    fenetre.show()
    sys.exit(app.exec_())
