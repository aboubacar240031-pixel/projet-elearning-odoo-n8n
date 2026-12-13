from odoo import api, fields, models
from odoo.exceptions import ValidationError


class StudentProject(models.Model):
    _name = "elearning.student.project"
    _description = "Projet étudiant"

    name = fields.Char("Titre", required=True)
    student_id = fields.Many2one("res.partner", "Étudiant", required=True)
    course_id = fields.Many2one("slide.channel", "Cours", required=True)
    deadline = fields.Date("Date limite")
    description = fields.Text("Description")
    grade = fields.Float("Note /20")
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
        self.write({"state": "validated"})
