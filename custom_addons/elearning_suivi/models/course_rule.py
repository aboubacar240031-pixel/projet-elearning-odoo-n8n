from odoo import api, fields, models
from odoo.exceptions import ValidationError


class CourseRule(models.Model):
    _name = 'elearning.course_rule'
    _description = "Seuils d'éligibilité d'un cours"
    _rec_name = 'course_id'

    course_id = fields.Many2one(
        'slide.channel', string='Cours', required=True, ondelete='cascade')
    min_score = fields.Float(string='Note minimale', default=10.0)
    min_attendance_rate = fields.Float(
        string="Assiduité minimale (%)", default=75.0)

    @api.constrains('course_id')
    def _check_unique_course(self):
        for rule in self:
            if self.search_count([('course_id', '=', rule.course_id.id)]) > 1:
                raise ValidationError("Ce cours a déjà des seuils définis.")

    @api.constrains('min_score', 'min_attendance_rate')
    def _check_ranges(self):
        for rule in self:
            if not 0 <= rule.min_score <= 20:
                raise ValidationError("La note minimale doit être entre 0 et 20.")
            if not 0 <= rule.min_attendance_rate <= 100:
                raise ValidationError("L'assiduité minimale doit être entre 0 et 100.")

    def action_generate_summaries(self):
        Summary = self.env['elearning.progress_summary']
        created = 0
        for rule in self:
            enrolments = self.env['slide.channel.partner'].sudo().search(
                [('channel_id', '=', rule.course_id.id)])
            for partner in enrolments.mapped('partner_id'):
                if not Summary.search_count([
                        ('student_id', '=', partner.id),
                        ('course_id', '=', rule.course_id.id)]):
                    Summary.create({
                        'student_id': partner.id,
                        'course_id': rule.course_id.id,
                    })
                    created += 1
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Synthèses',
                'message': '%d synthèse(s) créée(s).' % created,
                'type': 'success',
                'sticky': False,
            },
        }