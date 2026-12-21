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

## Configuration de n8n

1. Ouvrir http://localhost:5678 et créer le compte propriétaire.
2. Créer trois credentials, **avec exactement ces noms** (les workflows y font référence) :

| Nom | Type | Réglages |
|---|---|---|
| `Odoo account` | Odoo API | URL `http://odoo:8069`, base `db_projet_erp`, votre email, mot de passe `admin` |
| `Mailpit` | SMTP | Host `mailpit`, port `1025`, user `test`, password `test`, SSL désactivé |
| `Gemini` | Google Gemini(PaLM) Api | votre clé de https://aistudio.google.com |

La clé Gemini ne doit **jamais** être enregistrée dans Git.

3. Importer les workflows : menu `...` d'un workflow, puis **Import**, fichier du dossier `workflows/`.

## Workflow 2 : attestation automatique

Fichier : `workflows/wf2_attestation.json`. Il est déclenché par un webhook.

1. Lit l'étudiant dans Odoo.
2. Vérifie l'éligibilité.
3. Si éligible : crée l'attestation (le PDF est généré par Odoo), fait rédiger un message de félicitations par Gemini, envoie l'email avec le PDF et marque l'attestation comme envoyée.
4. Si l'attestation existe déjà : répond sans créer de doublon.
5. Si non éligible : envoie un email à l'étudiant et à l'enseignant.
6. Si l'envoi échoue : l'attestation passe à l'état Erreur avec le message.

Tester le webhook après avoir publié le workflow :

    Invoke-RestMethod -Method Post -Uri http://localhost:5678/webhook/attestation -ContentType 'application/json' -Body '{"summary_id": 1}'

Les scénarios de test sont décrits dans `docs/wf2-tests.md`.

## Structure du dépôt

    custom_addons/elearning_suivi/   module Odoo personnalisé
    workflows/                       exports JSON des workflows n8n
    config/odoo.conf                 configuration d'Odoo
    docs/                            documentation et scénarios de test
    docker-compose.yml               Odoo, PostgreSQL, n8n et Mailpit

## Règles de travail

- Une branche par tâche (`feature/prenom-sujet`), puis une Pull Request relue par le chef d'équipe.
- Chacun modifie uniquement ses propres fichiers.
- Aucun mot de passe ni clé d'API dans le dépôt.

## Fonctionnalités du module `elearning_suivi`

Menu **Suivi E-Learning** dans Odoo :

| Menu | Contenu | Responsable |
|---|---|---|
| Questions du tuteur | Questions des étudiants au tuteur IA, liste « À traiter » pour l'enseignant | Oumar |
| Projets & Rendus | Projets, grille de notation, rendus et notes | Moussa |
| Assiduité et suivi | Seuils par cours, présences, synthèses étudiants (moyenne, assiduité, éligibilité) | Moctar |
| Attestations | Attestations PDF numérotées `ATT-AAAA-NNNN` | Aboubacar |

Sur le site, un **tuteur IA** s'affiche sur la page de chaque cours : il répond d'après le contenu du cours et transmet à l'enseignant les questions hors sujet. Le détail est dans `docs/tuteur-ia.md`.

## Workflow 1 : tuteur IA

Fichier : `workflows/wf1_tuteur_ia.json`. Il utilise les credentials `Odoo account` et `Gemini` (voir plus haut).
