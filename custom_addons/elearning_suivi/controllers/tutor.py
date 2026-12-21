import requests

from odoo import http
from odoo.http import request


class TutorController(http.Controller):

    def _member_channel(self, course_id):
        """Le cours, seulement si l'utilisateur connecté y est inscrit."""
        try:
            course_id = int(course_id)
        except (TypeError, ValueError):
            return None
        channel = request.env["slide.channel"].browse(course_id).exists()
        if channel and channel.sudo().is_member:
            return channel.sudo()
        return None

    @http.route("/elearning/tutor/ask", type="jsonrpc", auth="user", website=True)
    def ask(self, course_id, question):
        channel = self._member_channel(course_id)
        question = (question or "").strip()[:500]
        if not channel or not question:
            return {"status": "error", "answer": "Question refusée : inscris-toi au cours."}
        partner = request.env.user.partner_id
        base_url = request.env["ir.config_parameter"].sudo().get_param(
            "elearning.n8n_base_url", "http://n8n:5678")
        payload = {"course_id": channel.id, "student_id": partner.id, "question": question}
        try:
            response = requests.post(base_url + "/webhook/tuteur-ia", json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            return {"status": data["status"], "answer": data["answer"]}
        except (requests.RequestException, ValueError, KeyError, TypeError):
            # OU-8 : la question n'est jamais perdue
            record = request.env["elearning.tutor_question"].sudo().create(
                dict(payload, state="escalated"))
            record.activity_schedule(
                "mail.mail_activity_data_todo",
                summary="Question du tuteur à traiter",
                user_id=channel.user_id.id or request.env.ref("base.user_admin").id)
            return {"status": "escalated",
                    "answer": "Le tuteur est indisponible. Ta question a été transmise à l'enseignant."}

    @http.route("/elearning/tutor/history", type="jsonrpc", auth="user", website=True)
    def history(self, course_id):
        channel = self._member_channel(course_id)
        if not channel:
            return []
        records = request.env["elearning.tutor_question"].sudo().search(
            [("course_id", "=", channel.id),
             ("student_id", "=", request.env.user.partner_id.id)],
            order="date desc", limit=30)
        return [{"question": r.question, "answer": r.answer or ""} for r in reversed(records)]
