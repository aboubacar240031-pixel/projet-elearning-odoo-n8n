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
