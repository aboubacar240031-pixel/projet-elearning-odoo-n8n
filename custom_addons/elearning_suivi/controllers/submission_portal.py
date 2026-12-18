import base64
from odoo import fields, http
from odoo.exceptions import UserError
from odoo.http import request

ALLOWED_EXTENSIONS = (".pdf", ".zip", ".doc", ".docx")


class SubmissionPortalController(http.Controller):
    def _get_student_partner(self):
        user = request.env.user
        if not user or user._is_public():
            return None
        return user.partner_id

    def _get_enrolled_courses(self, partner):
        Channel = request.env["slide.channel"].sudo()
        if "channel_partner_ids" in Channel._fields:
            return Channel.search([("channel_partner_ids", "in", partner.id)])
        return Channel.search([])

    @http.route("/my/projects", type="http", auth="user", website=True)
    def portal_my_projects(self, message=None, error=None, **kwargs):
        partner = self._get_student_partner()
        courses = self._get_enrolled_courses(partner) if partner else request.env["slide.channel"]

        projects = request.env["elearning.project"].sudo().search(
            [("is_published", "=", True), ("course_id", "in", courses.ids)],
            order="deadline asc, id desc",
        )

        submissions_by_project = {}
        if partner and projects:
            subs = request.env["elearning.submission"].search(
                [("student_id", "=", partner.id), ("project_id", "in", projects.ids)]
            )
            submissions_by_project = {sub.project_id.id: sub for sub in subs}

        is_admin = request.env.user.has_group("elearning_suivi.group_admin")
        now = fields.Datetime.now()

        values = {
            "projects": projects,
            "submissions_by_project": submissions_by_project,
            "is_admin": is_admin,
            "now": now,
            "message": message,
            "error": error,
        }
        return request.render("elearning_suivi.portal_my_projects_template", values)

    @http.route(
        "/my/projects/<int:project_id>/submit",
        type="http",
        auth="user",
        website=True,
        methods=["POST"],
    )
    def portal_submit_project(self, project_id, **post):
        partner = self._get_student_partner()
        if not partner:
            return request.redirect("/web/login")

        project = request.env["elearning.project"].sudo().browse(project_id).exists()
        if not project or not project.is_published:
            return request.redirect("/my/projects?error=Projet+introuvable+ou+non+publi%C3%A9.")

        courses = self._get_enrolled_courses(partner)
        if project.course_id and project.course_id.id not in courses.ids:
            return request.redirect("/my/projects?error=Vous+n%27%C3%AAtes+pas+inscrit+%C3%A0+ce+cours.")

        is_admin = request.env.user.has_group("elearning_suivi.group_admin")
        if project.deadline and fields.Datetime.now() > project.deadline and not is_admin:
            return request.redirect(
                "/my/projects?error=La+date+limite+est+d%C3%A9pass%C3%A9e+(seul+l%27administrateur+peut+forcer)."
            )

        upload = post.get("submission_file")
        if not upload or not getattr(upload, "filename", None):
            return request.redirect("/my/projects?error=Veuillez+joindre+un+fichier+(PDF,+ZIP,+DOC+ou+DOCX).")

        filename = upload.filename.strip()
        if not filename.lower().endswith(ALLOWED_EXTENSIONS):
            return request.redirect(
                "/my/projects?error=Format+non+autoris%C3%A9.+Utilisez+PDF,+ZIP,+DOC+ou+DOCX."
            )

        content = upload.read()
        if not content:
            return request.redirect("/my/projects?error=Le+fichier+envoy%C3%A9+est+vide.")

        Submission = request.env["elearning.submission"]
        existing = Submission.search(
            [("project_id", "=", project.id), ("student_id", "=", partner.id)],
            limit=1,
        )

        if existing:
            if existing.state in ("validated", "refused") and not is_admin:
                return request.redirect(
                    "/my/projects?error=Ce+rendu+est+cl%C3%B4tur%C3%A9+et+ne+peut+plus+%C3%AAtre+modifi%C3%A9."
                )
            try:
                existing.write(
                    {
                        "file": base64.b64encode(content),
                        "file_name": filename,
                        "submitted_date": fields.Datetime.now(),
                        "state": "submitted",
                    }
                )
            except UserError as exc:
                return request.redirect(f"/my/projects?error={exc.name}")
        else:
            try:
                Submission.create(
                    {
                        "project_id": project.id,
                        "student_id": partner.id,
                        "file": base64.b64encode(content),
                        "file_name": filename,
                        "submitted_date": fields.Datetime.now(),
                        "state": "submitted",
                    }
                )
            except UserError as exc:
                return request.redirect(f"/my/projects?error={exc.name}")

        return request.redirect("/my/projects?message=Rendu+d%C3%A9pos%C3%A9+avec+succ%C3%A8s.")
