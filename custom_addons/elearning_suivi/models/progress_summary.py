from odoo import api, fields, models


class ProgressSummary(models.Model):
    _name = 'elearning.progress_summary'
    _description = "Synthèse de l'étudiant par cours"
    _rec_name = 'student_id'

    student_id = fields.Many2one(
        'res.partner', string='Étudiant', required=True, ondelete='cascade')
    course_id = fields.Many2one(
        'slide.channel', string='Cours', required=True, ondelete='cascade')

    average_score = fields.Float(
        string='Moyenne (/20)', compute='_compute_results', digits=(16, 2))
    attendance_rate = fields.Float(
        string="Taux d'assiduité (%)", compute='_compute_results', digits=(16, 2))
    min_score = fields.Float(
        string='Note minimale', compute='_compute_results')
    min_attendance_rate = fields.Float(
        string='Assiduité minimale (%)', compute='_compute_results')
    is_eligible = fields.Boolean(
        string='Éligible', compute='_compute_results')
    eligibility_message = fields.Char(
        string='Explication', compute='_compute_results')

    #certificate_ids = fields.One2many(
    #   'elearning.certificate', 'summary_id', string='Attestations')

    _unique_student_course = models.Constraint(
        'UNIQUE(student_id, course_id)',
        "Une seule synthèse par étudiant et par cours.",
    )

    @api.depends('student_id', 'course_id')
    def _compute_results(self):
        Submission = self.env['elearning.submission'].sudo()
        Attendance = self.env['elearning.attendance'].sudo()
        Rule = self.env['elearning.course_rule'].sudo()
        for rec in self:
            # Seuils du cours (valeurs par défaut si aucune règle)
            rule = Rule.search([('course_id', '=', rec.course_id.id)], limit=1)
            min_score = rule.min_score if rule else 10.0
            min_att = rule.min_attendance_rate if rule else 75.0

            # RM5 : seuls les rendus validés comptent
            subs = Submission.search([
                ('student_id', '=', rec.student_id.id),
                ('course_id', '=', rec.course_id.id),
                ('state', '=', 'validated'),
            ])
            average = sum(subs.mapped('final_score')) / len(subs) if subs else 0.0

            # RM6 : présences / (présences + absences), les "excused" sont ignorées
            lines = Attendance.search([
                ('student_id', '=', rec.student_id.id),
                ('course_id', '=', rec.course_id.id),
            ])
            present = len(lines.filtered(lambda l: l.state == 'present'))
            absent = len(lines.filtered(lambda l: l.state == 'absent'))
            total = present + absent
            rate = present / total * 100.0 if total else 0.0

            # RM7 : éligibilité
            ok_score = average >= min_score
            ok_att = rate >= min_att
            missing = []
            if not ok_score:
                missing.append("moyenne %g sur %g requis" % (round(average, 2), min_score))
            if not ok_att:
                missing.append("assiduité %g %% sur %g %% requis" % (round(rate, 2), min_att))

            rec.average_score = round(average, 2)
            rec.attendance_rate = round(rate, 2)
            rec.min_score = min_score
            rec.min_attendance_rate = min_att
            rec.is_eligible = ok_score and ok_att
            rec.eligibility_message = (
                "Éligible à l'attestation." if rec.is_eligible else ", ".join(missing))