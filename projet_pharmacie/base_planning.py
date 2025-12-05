import sqlite3

conn = sqlite3.connect("utilisateurs.db")
cursor = conn.cursor()

# Nouvelle table pour les plannings
cursor.execute("""
CREATE TABLE IF NOT EXISTS plannings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur TEXT NOT NULL,
    date TEXT NOT NULL,
    type_evenement TEXT CHECK(type_evenement IN ('travail', 'congé', 'maladie', 'imprévu')) NOT NULL,
    FOREIGN KEY(utilisateur) REFERENCES utilisateurs(identifiant)
)
""")

conn.commit()
conn.close()

print("✅ Table planning ajoutée !")
