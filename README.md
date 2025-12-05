# 💊 PharmaPlan - Gestion de Planning Pharmacie

## 📌 Description

Application de **gestion de planning** pour pharmacie développée en Python avec interface graphique PyQt5. Permet aux employés et gérants de gérer efficacement les horaires de travail avec un système d'authentification sécurisé.

## 🎯 Fonctionnalités

✅ Gestion des plannings hebdomadaires  
✅ Système de rôles (Employé, Gérant, Administrateur)  
✅ Authentification sécurisée avec hachage bcrypt  
✅ Base de données SQLite locale  
✅ Interface utilisateur intuitive  
✅ Export du planning  
✅ Packagé en .exe (aucune installation Python requise)  

## 👥 Rôles utilisateurs

| Rôle | Permissions |
|------|-------------|
| **Employé** | Consulte et gère son propre planning |
| **Gérant** | Gère les comptes employés et leurs plannings |
| **Administrateur** | Gestion complète (sauf autres admins) |

## 🛠️ Technologies

- **Langage** : Python 3
- **Interface** : PyQt5
- **Base de données** : SQLite
- **Sécurité** : bcrypt (hachage des mots de passe)
- **Packaging** : Inno Setup (.exe)

## 📂 Structure du projet

```
├── projet_pharmacie/              # Code source
├── solution_technique_Bilal_KEFIF.pdf  # Documentation technique
└── solution_technique_Bilal_KEFIF.tex  # Source LaTeX
```

## 🚀 Installation

### Version développeur
```bash
pip install PyQt5 bcrypt
python main.py
```

### Version utilisateur
Télécharger et exécuter le fichier `.exe` fourni.

## 🔒 Sécurité

- Mots de passe hachés avec bcrypt
- Contrôle d'accès basé sur les rôles
- Sessions sécurisées

## 📈 Évolutions prévues

- Refonte graphique moderne
- Mise en réseau de la base de données
- Application mobile

## 👨‍💻 Auteur

**Bilal KEFIF** - ENSIIE 2024-2025
