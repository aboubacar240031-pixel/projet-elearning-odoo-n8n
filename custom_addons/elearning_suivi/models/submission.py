from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class ElearningSubmission(models.Model):
    _name = "elearning.submission"
    _description = "Rendu de projet"
    _order = "submitted_date desc, id desc"

    STATE_SELECTION = [
        ("draft", "Brouillon"),
        ("submitted", "Soumis"),
        ("graded", "Noté"),
        ("validated", "Validé"),
        ("refused", "Refusé"),
    ]

    project_id = fields.Many2one(
        comodel_name="elearning.project",
        string="Projet",
        required=True,
        ondelete="cascade",
    )
    student_id = fields.Many2one(
        comodel_name="res.partner",
        string="Étudiant",
        required=True,
        ondelete="cascade",
    )
    course_id = fields.Many2one(
        comodel_name="slide.channel",
        string="Cours",
        related="project_id.course_id",
        store=True,
        readonly=True,
    )
    file = fields.Binary(string="Fichier du rendu", attachment=True)
    file_name = fields.Char(string="Nom du fichier")
    submitted_date = fields.Datetime(string="Date de dépôt")
    state = fields.Selection(
        selection=STATE_SELECTION,
        string="État",
        default="draft",
        required=True,
    )
    final_score = fields.Float(
        string="Note finale (/20)",
        compute="_compute_final_score",
        store=True,
    )
    grade_line_ids = fields.One2many(
        comodel_name="elearning.grade.line",
        inverse_name="submission_id",
        string="Notes par critère",
    )

    _sql_constraints = [
        (
            "unique_student_project_submission",
            "unique(project_id, student_id)",
            "Un étudiant ne peut déposer qu'un seul rendu par projet.",
        )
    ]

    @api.depends("grade_line_ids.score", "grade_line_ids.criterion_id.weight", "grade_line_ids.criterion_id.max_score")
    def _compute_final_score(self):
        for submission in self:
            total_weighted = 0.0
            for line in submission.grade_line_ids:
                criterion = line.criterion_id
                if criterion and criterion.max_score > 0:
                    normalized_on_20 = (line.score / criterion.max_score) * 20.0
                    total_weighted += normalized_on_20 * (criterion.weight / 100.0)
            submission.final_score = round(max(0.0, min(20.0, total_weighted)), 2)

    def _check_deadline_for_submission(self):
        now = fields.Datetime.now()
        for submission in self:
            deadline = submission.project_id.deadline
            if deadline and now > deadline and not self.env.is_admin():
                raise ValidationError(
                    "La date limite de dépôt est dépassée. Seul un administrateur peut forcer l'envoi."
                )

    def action_submit(self):
        for submission in self:
            submission._check_deadline_for_submission()
            submission.write({
                "state": "submitted",
                "submitted_date": submission.submitted_date or fields.Datetime.now(),
            })

    def action_mark_graded(self):
        for submission in self:
            submission.write({"state": "graded"})

    def action_validate(self):
        for submission in self:
            criteria = submission.project_id.criterion_ids
            graded_criteria = submission.grade_line_ids.filtered(lambda l: l.score is not False).mapped("criterion_id")
            if criteria and not (set(criteria.ids) <= set(graded_criteria.ids)):
                raise UserError(
                    "Impossible de valider : tous les critères de la grille doivent être notés."
                )
            submission.write({"state": "validated"})

    def action_refuse(self):
        for submission in self:
            submission.write({"state": "refused"})

    def write(self, vals):
        if "state" in vals and vals["state"] == "submitted":
            self._check_deadline_for_submission()
            vals.setdefault("submitted_date", fields.Datetime.now())
        for submission in self:
            if submission.state in ("validated", "refused") and not self.env.is_admin():
                allowed_keys = {"state"} if "state" in vals else set()
                if set(vals.keys()) - allowed_keys:
                    raise UserError(
                        "Un rendu validé ou refusé n'est plus modifiable."
                    )
        return super().write(vals)
