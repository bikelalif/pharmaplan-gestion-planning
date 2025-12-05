import sqlite3

conn = sqlite3.connect("utilisateurs.db")
cursor = conn.cursor()

# Supprimer tous les utilisateurs pour repartir proprement
cursor.execute("DELETE FROM utilisateurs")
conn.commit()

print("✅ Tous les utilisateurs ont été supprimés.")
conn.close()
