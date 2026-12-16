from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ElearningProject(models.Model):
    _name = "elearning.project"
    _description = "Projet pédagogique"
    _order = "deadline, id"

    name = fields.Char(string="Titre du projet", required=True)
    course_id = fields.Many2one(
        comodel_name="slide.channel",
        string="Cours",
        required=True,
        ondelete="cascade",
    )
    description = fields.Html(string="Consigne")
    deadline = fields.Datetime(string="Date limite")
    is_published = fields.Boolean(string="Publié", default=False)
    criterion_ids = fields.One2many(
        comodel_name="elearning.grade.criterion",
        inverse_name="project_id",
        string="Grille de notation",
    )
    submission_ids = fields.One2many(
        comodel_name="elearning.submission",
        inverse_name="project_id",
        string="Rendus",
    )
    total_weight = fields.Float(
        string="Total des poids (%)",
        compute="_compute_total_weight",
        store=True,
    )

    @api.depends("criterion_ids.weight")
    def _compute_total_weight(self):
        for project in self:
            project.total_weight = sum(project.criterion_ids.mapped("weight"))

    @api.constrains("is_published", "criterion_ids")
    def _check_publication_criteria_weight(self):
        for project in self:
            if project.is_published:
                total = sum(project.criterion_ids.mapped("weight"))
                if abs(total - 100.0) > 1e-6:
                    raise ValidationError(
                        "Impossible de publier le projet : la somme des poids des critères "
                        "doit être égale à 100 % (actuellement %.2f %%)." % total
                    )


class ElearningGradeCriterion(models.Model):
    _name = "elearning.grade.criterion"
    _description = "Critère de notation"
    _order = "id"

    project_id = fields.Many2one(
        comodel_name="elearning.project",
        string="Projet",
        required=True,
        ondelete="cascade",
    )
    name = fields.Char(string="Critère", required=True)
    weight = fields.Float(string="Pondération (%)", required=True, default=0.0)
    max_score = fields.Float(string="Note maximale", required=True, default=20.0)
    grade_line_ids = fields.One2many(
        comodel_name="elearning.grade.line",
        inverse_name="criterion_id",
        string="Notes par rendu",
    )

    @api.constrains("weight", "max_score")
    def _check_criterion_values(self):
        for criterion in self:
            if criterion.weight < 0.0:
                raise ValidationError("La pondération d'un critère ne peut pas être négative.")
            if criterion.max_score <= 0.0:
                raise ValidationError("La note maximale d'un critère doit être strictement positive.")
