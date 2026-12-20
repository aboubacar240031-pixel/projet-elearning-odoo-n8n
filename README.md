# Plateforme E-Learning intelligente (Odoo 19 + n8n)

Projet final de Gestion des Technologies de l'Information - ISG Sousse.

Une plateforme de formation en ligne sous Odoo 19 : suivi des projets et des notes, assiduité, tuteur IA intégré aux cours et attestations générées et envoyées automatiquement par un workflow n8n.

## Équipe

| Membre | Responsabilités |
|---|---|
| Aboubacar (chef d'équipe) | Squelette du module, attestations (modèle, PDF), Workflow 2, README |
| Moussa | Projets, rendus et notation avancée |
| Moctar | Assiduité, synthèse et éligibilité, configuration du site |
| Oumar | Tuteur IA : Workflow 1, route Odoo, widget de chat |

## Architecture

    Navigateur  -->  Odoo 19 (8069)  <-- webhooks / JSON-RPC -->  n8n (5678)
                         |                                           |
                    PostgreSQL 16                         Gemini et boîte mail de test

- **Odoo 19** : modules natifs (Site Web, eLearning, Événements, Sondages, Facturation) et le module personnalisé `elearning_suivi`.
- **n8n** : deux workflows avancés, exportés dans le dossier `workflows/`.
- **Mailpit** : boîte mail de test locale pour vérifier les emails envoyés par n8n.

## Démarrage

### Prérequis

Docker Desktop, Git, GitHub Desktop et Visual Studio Code.

### Lancer l'environnement

    git clone https://github.com/aboubacar240031-pixel/projet-elearning-odoo-n8n.git
    cd projet-elearning-odoo-n8n
    docker compose up -d
    docker ps

Les quatre conteneurs `odoo`, `db`, `n8n` et `mailpit` doivent être `Up`.

| Service | Adresse |
|---|---|
| Odoo | http://localhost:8069 |
| n8n | http://localhost:5678 |
| Boîte mail de test (Mailpit) | http://localhost:8025 |

### Créer la base Odoo

Ouvrir http://localhost:8069 et remplir le formulaire :

| Champ | Valeur |
|---|---|
| Master Password | `master_password_123` |
| Database Name | `db_projet_erp` |
| Email | votre email personnel |
| Password | `admin` |
| Language | Français |
| Country | Tunisia |
| Demo data | décoché |

### Installer les modules

Dans **Applications** (mode développeur : http://localhost:8069/odoo?debug=1), installer le module **Suivi E-Learning**. Il installe automatiquement eLearning.

Pour appliquer une modification du code après un `git pull` :

    docker compose exec odoo odoo -u elearning_suivi -d db_projet_erp --stop-after-init
    docker compose restart odoo
