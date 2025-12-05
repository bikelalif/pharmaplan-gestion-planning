import sqlite3

conn = sqlite3.connect("utilisateurs.db")
cursor = conn.cursor()

# Ajout des colonnes heure_debut et heure_fin si elles n'existent pas déjà
try:
    cursor.execute("ALTER TABLE plannings ADD COLUMN heure_debut TEXT DEFAULT '09:00'")
except sqlite3.OperationalError:
    print("La colonne heure_debut existe déjà.")

try:
    cursor.execute("ALTER TABLE plannings ADD COLUMN heure_fin TEXT DEFAULT '10:00'")
except sqlite3.OperationalError:
    print("La colonne heure_fin existe déjà.")

conn.commit()
conn.close()

print("✅ Colonnes ajoutées avec succès.")
