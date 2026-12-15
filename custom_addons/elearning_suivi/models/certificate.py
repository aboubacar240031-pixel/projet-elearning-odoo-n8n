from odoo import api, fields, models


class ElearningCertificate(models.Model):
    _name = 'elearning.certificate'
    _description = 'Attestation E-Learning'
    _rec_name = 'number'
    _order = 'id desc'

    student_id = fields.Many2one(
        'res.partner', string='Étudiant', required=True, index=True)
    course_id = fields.Many2one(
        'slide.channel', string='Cours', required=True, index=True)
    issue_date = fields.Date(
        string="Date d'émission", default=fields.Date.context_today)
