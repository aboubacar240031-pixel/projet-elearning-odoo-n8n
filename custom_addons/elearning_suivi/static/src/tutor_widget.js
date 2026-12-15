/** @odoo-module **/
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class TutorWidget extends Interaction {
    static selector = ".o_tutor";

    start() {
        this.courseId = parseInt(this.el.dataset.courseId);
        this.log = this.el.querySelector(".o_tutor_log");
        this.input = this.el.querySelector("textarea");
        this.button = this.el.querySelector(".o_tutor_send");
        this.addListener(this.button, "click", () => this.send());
        for (const example of this.el.querySelectorAll(".o_tutor_example")) {
            this.addListener(example, "click", () => {
                this.input.value = example.textContent.trim();
                this.input.focus();
            });
        }
        this.loadHistory();
    }

    addMessage(author, text) {
        const line = document.createElement("p");
        const name = document.createElement("strong");
        name.textContent = author + " : ";
        line.append(name, text);
        this.log.appendChild(line);
        this.log.scrollTop = this.log.scrollHeight;
        return line;
    }

    async loadHistory() {
        try {
            const items = await rpc("/elearning/tutor/history", { course_id: this.courseId });
            for (const item of items) {
                this.addMessage("Moi", item.question);
                this.addMessage("Tuteur", item.answer || "En attente de l'enseignant.");
            }
        } catch {
            // l'historique est un confort : le chat reste utilisable sans lui
        }
    }

    async send() {
        const question = this.input.value.trim();
        if (!question || this.button.disabled) {
            return;
        }
        this.button.disabled = true;
        this.input.value = "";
        this.addMessage("Moi", question);
        const waiting = this.addMessage("Tuteur", "réflexion en cours…");
        try {
            const result = await rpc("/elearning/tutor/ask", { course_id: this.courseId, question });
            waiting.lastChild.textContent = result.answer;
        } catch {
            waiting.lastChild.textContent = "Erreur, réessaie dans un instant.";
        } finally {
            this.button.disabled = false;
        }
    }
}

registry.category("public.interactions").add("elearning_suivi.tutor", TutorWidget);
