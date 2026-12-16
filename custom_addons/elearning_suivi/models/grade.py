from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ElearningGradeLine(models.Model):
    _name = "elearning.grade.line"
    _description = "Note par critère"
    _order = "id"

    submission_id = fields.Many2one(
        comodel_name="elearning.submission",
        string="Rendu",
        required=True,
        ondelete="cascade",
    )
    criterion_id = fields.Many2one(
        comodel_name="elearning.grade.criterion",
        string="Critère",
        required=True,
        ondelete="cascade",
    )
    score = fields.Float(string="Note", required=True, default=0.0)
    comment = fields.Text(string="Commentaire")

    _sql_constraints = [
        (
            "unique_submission_criterion",
            "unique(submission_id, criterion_id)",
            "Chaque critère ne peut être noté qu'une seule fois par rendu.",
        )
    ]

    @api.constrains("score", "criterion_id")
    def _check_score_bounds(self):
        for line in self:
            max_score = line.criterion_id.max_score or 20.0
            if line.score < 0.0 or line.score > max_score:
                raise ValidationError(
                    "La note (%.2f) doit être comprise entre 0 et %.2f." % (line.score, max_score)
                )
