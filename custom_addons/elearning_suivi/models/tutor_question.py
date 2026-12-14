from odoo import fields, models
from odoo.exceptions import UserError


class TutorQuestion(models.Model):
    _name = "elearning.tutor_question"
    _description = "Question au tuteur IA"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc"
    _rec_name = "question"

    course_id = fields.Many2one("slide.channel", "Cours", required=True)
    student_id = fields.Many2one("res.partner", "Étudiant", required=True)
    question = fields.Text("Question", required=True)
    answer = fields.Text("Réponse")
    state = fields.Selection(
        [("answered", "Répondue"), ("escalated", "À traiter")],
        string="État",
        default="escalated",
        required=True,
    )
    date = fields.Datetime("Date", default=fields.Datetime.now)

    def action_answer(self):
        for record in self:
            if not (record.answer or "").strip():
                raise UserError("Saisissez une réponse avant de cliquer sur Répondre.")
            record.state = "answered"
            record.activity_ids.action_feedback(feedback="Réponse envoyée")
