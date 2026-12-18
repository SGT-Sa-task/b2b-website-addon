import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BInquiryForm extends Interaction {
    static selector = ".js_b2b_inquiry_form";
    dynamicContent = {
        _root: {
            "t-on-submit": this.onSubmitInquiry,
        },
    };

    async onSubmitInquiry(ev) {
        ev.preventDefault();
        const form = this.el;
        const feedback = form.querySelector(".js_b2b_form_feedback");
        const submitBtn = form.querySelector("button[type='submit']");
        const fd = new FormData(form);

        const payload = {
            inquiry_type: form.dataset.inquiryType || "consult",
            salutation: fd.get("salutation") || "",
            contact_name: fd.get("contact_name") || "",
            company_name: fd.get("company_name") || "",
            email: fd.get("email") || "",
            phone: fd.get("phone") || "",
            subject_topic: fd.get("subject_topic") || "",
            quantity: fd.get("quantity") || "",
            unit_label: fd.get("unit_label") || "",
            message: fd.get("message") || "",
        };
        if (form.dataset.productId) {
            payload.product_tmpl_id = Number(form.dataset.productId);
        }
        if (form.dataset.partnerId) {
            payload.target_partner_id = Number(form.dataset.partnerId);
        }

        if (submitBtn) {
            submitBtn.disabled = true;
        }
        try {
            const res = await this.waitFor(rpc("/b2b/api/inquiry/submit", payload));
            this.protectSyncAfterAsync(() => {
                if (feedback) {
                    feedback.className = `js_b2b_form_feedback mt-2 alert ${
                        res && res.ok ? "alert-success" : "alert-danger"
                    }`;
                    feedback.textContent =
                        (res && res.message) || "Không thể gửi yêu cầu lúc này.";
                }
                if (res && res.ok) {
                    form.reset();
                }
            })();
        } catch {
            this.protectSyncAfterAsync(() => {
                if (feedback) {
                    feedback.className = "js_b2b_form_feedback mt-2 alert alert-danger";
                    feedback.textContent = "Có lỗi kết nối khi gửi yêu cầu.";
                }
            })();
        } finally {
            if (submitBtn) {
                submitBtn.disabled = false;
            }
        }
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.inquiry_form", B2BInquiryForm);
