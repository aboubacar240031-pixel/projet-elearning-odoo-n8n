# Tuteur IA (Oumar)

## Ce qu'il fait
Sur la page d'un cours, l'étudiant inscrit pose une question. L'IA répond uniquement d'après le contenu du cours, sinon la question est transmise à l'enseignant (menu « Questions du tuteur »).

## Configuration (sur chaque PC)
1. Créer une clé sur https://aistudio.google.com/apikey (ne jamais la mettre dans Git).
2. Dans n8n, créer les credentials `Odoo account` (Odoo API, URL `http://odoo:8069`) et Google Gemini.
3. Importer `workflows/wf1_tuteur_ia.json`, sélectionner les credentials et le modèle, puis publier.

## Formats d'échange
- Widget → Odoo : `POST /elearning/tutor/ask` (JSON-RPC) avec `course_id`, `question`
- Historique : `POST /elearning/tutor/history` (JSON-RPC) avec `course_id`
- Odoo → n8n : `POST /webhook/tuteur-ia` avec `course_id`, `student_id`, `question`
- Réponse : `{"status": "answered" | "escalated", "answer": "texte"}`
- Refus (étudiant non inscrit ou question vide) : `status` vaut `error`

## Tests
1. Question du cours : réponse de l'IA.
2. Question hors cours : transmise à l'enseignant.
3. n8n arrêté (`docker compose stop n8n`) : la question apparaît dans « À traiter ».
4. L'enseignant répond : la réponse apparaît à la visite suivante de l'étudiant.
