import sqlite3
import bcrypt

# Connexion à la base
conn = sqlite3.connect("utilisateurs.db")
cursor = conn.cursor()

# Activer les clés étrangères
cursor.execute("PRAGMA foreign_keys = ON")

# Supprimer les anciennes tables si elles existent
cursor.execute("DROP TABLE IF EXISTS plannings")
cursor.execute("DROP TABLE IF EXISTS utilisateurs")

# Créer la table utilisateurs avec identifiant comme clé primaire
cursor.execute("""
CREATE TABLE utilisateurs (
    identifiant TEXT PRIMARY KEY,
    mot_de_passe TEXT NOT NULL,
    role TEXT CHECK(role IN ('employe', 'gerant', 'admin')) NOT NULL
)
""")

# Créer la table plannings avec clé étrangère sur identifiant
cursor.execute("""
CREATE TABLE plannings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utilisateur TEXT NOT NULL,
    date TEXT NOT NULL,
    type_evenement TEXT NOT NULL,
    heure_debut TEXT,
    heure_fin TEXT,
    FOREIGN KEY (utilisateur) REFERENCES utilisateurs(identifiant) ON DELETE CASCADE
)
""")

# Ajout d'utilisateurs avec hash de mot de passe
utilisateurs = [
    ("employe", bcrypt.hashpw("1234".encode(), bcrypt.gensalt()).decode(), "employe"),
    ("gerantase", bcrypt.hashpw("admin".encode(), bcrypt.gensalt()).decode(), "gerant"),
    ("admin", bcrypt.hashpw("admin".encode(), bcrypt.gensalt()).decode(), "admin")
]

for u in utilisateurs:
    try:
        cursor.execute("INSERT INTO utilisateurs (identifiant, mot_de_passe, role) VALUES (?, ?, ?)", u)
    except sqlite3.IntegrityError:
        pass

conn.commit()
conn.close()

print("✅ Base réinitialisée avec identifiant comme clé primaire et suppression en cascade.")
