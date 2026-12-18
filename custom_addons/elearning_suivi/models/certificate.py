import base64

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
    number = fields.Char(
        string='Numéro', readonly=True, copy=False, index=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('number'):
                vals['number'] = self.env['ir.sequence'].next_by_code(
                    'elearning.certificate')
        return super().create(vals_list)

    _unique_student_course = models.Constraint(
        'UNIQUE(student_id, course_id)',
        'Une attestation existe déjà pour cet étudiant et ce cours.',
    )
    _unique_number = models.Constraint(
        'UNIQUE(number)',
        "Ce numéro d'attestation existe déjà.",
    )

    send_state = fields.Selection(
        [('pending', 'En attente'), ('sent', 'Envoyée'), ('error', 'Erreur')],
        string="Statut d'envoi", default='pending', required=True)
    error_message = fields.Text(string="Message d'erreur")

    pdf = fields.Binary(string='PDF', attachment=True)
    pdf_filename = fields.Char(string='Nom du fichier PDF')
