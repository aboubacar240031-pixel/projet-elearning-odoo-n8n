# Tuteur IA (Oumar)

## Ce qu'il fait
Sur la page d'un cours, l'étudiant inscrit pose une question. L'IA répond uniquement d'après le contenu du cours (en citant le chapitre) et tient compte des 3 derniers échanges. Si elle n'a pas la réponse, la question est transmise à l'enseignant (menu « Questions du tuteur », filtre « À traiter »).

## Importer le workflow et créer les credentials (sur chaque PC)

Les credentials ne sont pas exportées avec le workflow : chacun crée les siennes dans son n8n, avec **exactement les noms ci-dessous**, sinon les blocs restent en erreur.

### 1. Créer les deux credentials
Dans n8n (http://localhost:5678) : **Overview → Credentials → Create credential**.

| Nom (exact) | Type | À saisir |
|---|---|---|
| `Odoo account` | Odoo API | Site URL `http://odoo:8069`, Database `db_projet_erp`, Username : l'e-mail de son compte Odoo, Password : le mot de passe de ce compte |
| `Google Gemini(PaLM) Api account` | Google Gemini(PaLM) Api | Sa propre clé API, créée sur https://aistudio.google.com/apikey |

`Odoo account` existe déjà si le workflow d'attestation (WF2) a été importé : ne pas la recréer.
Les mots de passe et la clé API ne se saisissent que dans n8n : ils ne vont jamais dans Git ni dans une capture.

### 2. Importer le workflow
1. Si un ancien « WF1 - Tuteur IA » existe, l'archiver : deux workflows avec le même webhook `tuteur-ia` se bloquent.
2. Créer un nouveau workflow, puis **⋯ → Import from file** et choisir `workflows/wf1_tuteur_ia.json`.
3. Dans chaque bloc marqué d'un triangle rouge (blocs Odoo et bloc **Gemini**), sélectionner la credential correspondante.
4. Dans le bloc **Gemini**, choisir un modèle rapide de type *flash-lite* dans la liste. Au-delà de 30 secondes, Odoo abandonne et transmet la question à l'enseignant.
5. Cliquer sur **Publish**.

### 3. Mettre à jour le module
```
docker compose exec odoo odoo -u elearning_suivi -d db_projet_erp --stop-after-init
docker compose restart odoo
```

## Formats d'échange
- Widget → Odoo : `POST /elearning/tutor/ask` (JSON-RPC) avec `course_id`, `question`
- Historique : `POST /elearning/tutor/history` (JSON-RPC) avec `course_id`
- Odoo → n8n : `POST {elearning.n8n_base_url}/webhook/tuteur-ia` avec `course_id`, `student_id`, `question`
- Réponse : `{"status": "answered" | "escalated", "answer": "texte"}`
- Refus (étudiant non inscrit ou question vide) : `status` vaut `error`

## Tests
1. Inscrit au cours, poser une question du cours : réponse de l'IA avec le chapitre cité.
2. Poser une question hors cours : elle apparaît dans « Questions du tuteur », état « À traiter », avec une activité.
3. n8n arrêté (`docker compose stop n8n`) : la question apparaît quand même dans « À traiter ».
4. L'enseignant répond et clique sur « Répondre » : la réponse apparaît dans le chat de l'étudiant à la visite suivante.
5. Question de suivi (« Donne un exemple d'un tel logiciel. ») : comprise grâce à la mémoire des 3 derniers échanges.
