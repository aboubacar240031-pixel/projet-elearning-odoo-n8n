from odoo import http
from odoo.http import request


class AttendancePortal(http.Controller):

    @http.route('/my/suivi', type='http', auth='user', website=True)
    def my_suivi(self, **kw):
        partner = request.env.user.partner_id
        summaries = request.env['elearning.progress_summary'].sudo().search(
            [('student_id', '=', partner.id)])
        return request.render(
            'elearning_suivi.portal_my_suivi', {'summaries': summaries})