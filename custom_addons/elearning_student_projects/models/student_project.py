import requests

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class StudentProject(models.Model):
    _name = "elearning.student.project"
    _description = "Projet étudiant"

    name = fields.Char("Titre", required=True)
    student_id = fields.Many2one("res.partner", "Étudiant", required=True)
    course_id = fields.Many2one("slide.channel", "Cours", required=True)
    deadline = fields.Date("Date limite")
    description = fields.Text("Description")
    grade = fields.Float("Note /20")
    n8n_result = fields.Char("Résultat n8n", readonly=True, copy=False)
    state = fields.Selection(
        [("draft", "Brouillon"), ("submitted", "Soumis"), ("validated", "Validé")],
        string="État",
        default="draft",
    )

    @api.constrains("grade")
    def _check_grade(self):
        for project in self:
            if not 0 <= project.grade <= 20:
                raise ValidationError("La note doit être entre 0 et 20.")

    def action_submit(self):
        self.write({"state": "submitted"})

    def action_validate(self):
        url = "http://n8n:5678/webhook/projet-valide"
        for project in self:
            payload = {
                "id": project.id,
                "titre": project.name,
                "etudiant": project.student_id.name,
                "email": project.student_id.email or "",
                "cours": project.course_id.name,
                "note": project.grade,
            }
            try:
                response = requests.post(url, json=payload, timeout=10)
                response.raise_for_status()
                result = response.json().get("resultat")
            except (requests.RequestException, ValueError) as error:
                raise UserError("n8n ne répond pas correctement : %s" % error)
            project.write({"state": "validated", "n8n_result": result})
