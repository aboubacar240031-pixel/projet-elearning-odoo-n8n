import base64

import requests

from odoo import api, fields, models
from odoo.exceptions import UserError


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
        records = super().create(vals_list)
        for rec in records:
            try:
                with self.env.cr.savepoint():
                    rec._generate_pdf()
            except Exception as exc:
                rec.write({
                    'send_state': 'error',
                    'error_message': 'Génération du PDF impossible : %s' % exc,
                })
        return records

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

    def _generate_pdf(self):
        """Génère le PDF de l'attestation et le range dans le champ pdf."""
        report = self.env['ir.actions.report']
        for rec in self:
            content, _fmt = report._render_qweb_pdf(
                'elearning_suivi.action_report_certificate', rec.ids)
            rec.write({
                'pdf': base64.b64encode(content),
                'pdf_filename': 'Attestation-%s.pdf' % rec.number,
            })

    def action_generate_pdf(self):
        self._generate_pdf()
        return True


class ProgressSummaryCertificate(models.Model):
    """Ajoute à la synthèse le bouton qui lance le workflow 2 (n8n)."""
    _inherit = 'elearning.progress_summary'

    def action_generate_certificate(self):
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param(
            'elearning.n8n_base_url', 'http://n8n:5678')
        try:
            response = requests.post(
                base_url.rstrip('/') + '/webhook/attestation',
                json={'summary_id': self.id}, timeout=90)
            data = response.json()
        except Exception as exc:
            raise UserError(
                "Le workflow n8n est injoignable ou n'a pas répondu : %s" % exc)
        kind = {'sent': 'success', 'not_eligible': 'warning'}.get(
            data.get('status'), 'danger')
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Attestation',
                'message': data.get('message') or 'Réponse inattendue du workflow.',
                'type': kind,
                'sticky': False,
            },
        }
