from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Attendance(models.Model):
    _name = 'elearning.attendance'
    _description = "Présence à une séance"
    _order = 'session_date desc, student_id'

    student_id = fields.Many2one(
        'res.partner', string='Étudiant', required=True, ondelete='cascade')
    course_id = fields.Many2one(
        'slide.channel', string='Cours', required=True, ondelete='cascade')
    session_date = fields.Date(
        string='Date de la séance', required=True,
        default=fields.Date.context_today)
    state = fields.Selection([
        ('present', 'Présent'),
        ('absent', 'Absent'),
        ('excused', 'Absence justifiée'),
    ], string='Statut', required=True, default='present')

    @api.constrains('student_id', 'course_id', 'session_date')
    def _check_unique_attendance(self):
        for rec in self:
            duplicates = self.search_count([
                ('student_id', '=', rec.student_id.id),
                ('course_id', '=', rec.course_id.id),
                ('session_date', '=', rec.session_date),
            ])
            if duplicates > 1:
                raise ValidationError(
                    "Une présence existe déjà pour cet étudiant, ce cours et cette date.")