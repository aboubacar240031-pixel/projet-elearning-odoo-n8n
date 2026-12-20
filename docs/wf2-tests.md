# Tests du workflow 2

| Test | Situation | Résultat attendu |
|---|---|---|
| A | Attestation déjà émise | status sent, message "déjà émise", aucun doublon |
| B | Étudiant éligible | attestation créée, email avec PDF, état Envoyée |
| C | Étudiant non éligible | status not_eligible, 2 emails (étudiant et enseignant) |
| D | Boîte mail arrêtée | status error, attestation à l'état Erreur avec message |
