import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BBuyDetail extends Interaction {
    static selector = ".b2b_buy_detail_wrap";
    dynamicContent = {
        ".js_b2b_thumb_btn": {
            "t-on-click": this.onSelectThumb,
        },
        ".js_b2b_share_btn": {
            "t-on-click": this.onShare,
        },
        ".js_b2b_buy_offer_form": {
            "t-on-submit": this.onSubmitOffer,
        },
    };

    onSelectThumb(ev) {
        const btn = ev.currentTarget;
        const src = btn.dataset.imgSrc;
        const mainImg = this.el.querySelector(".js_b2b_gallery_main_img");
        if (mainImg && src) {
            mainImg.src = src;
        }
        this.el.querySelectorAll(".js_b2b_thumb_btn").forEach((el) => {
            el.classList.toggle("active", el === btn);
        });
    }

    async onShare() {
        const url = window.location.href;
        if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(url);
            const btn = this.el.querySelector(".js_b2b_share_btn");
            if (btn) {
                btn.textContent = "Đã sao chép link";
            }
        }
    }

    async onSubmitOffer(ev) {
        ev.preventDefault();
        const form = ev.currentTarget;
        const reqId = Number(form.dataset.buyRequestId);
        const feedback = form.querySelector(".js_b2b_form_feedback");
        const submitBtn = form.querySelector("button[type='submit']");
        const fd = new FormData(form);
        const payload = {
            supplier_company_name: fd.get("supplier_company_name") || "",
            contact_name: fd.get("contact_name") || "",
            contact_email: fd.get("contact_email") || "",
            contact_phone: fd.get("contact_phone") || "",
            quoted_price: fd.get("quoted_price") || "",
            delivery_lead_time: fd.get("delivery_lead_time") || "",
            proposal_message: fd.get("proposal_message") || "",
        };

        if (submitBtn) {
            submitBtn.disabled = true;
        }
        try {
            const res = await this.waitFor(
                rpc(`/b2b/api/buy-request/${reqId}/offer`, payload)
            );
            this.protectSyncAfterAsync(() => {
                if (feedback) {
                    feedback.className = `js_b2b_form_feedback mt-3 alert ${
                        res && res.ok ? "alert-success" : "alert-danger"
                    }`;
                    feedback.textContent =
                        (res && res.message) || "Không thể gửi chào giá lúc này.";
                }
                if (res && res.ok) {
                    form.reset();
                }
            })();
        } catch {
            this.protectSyncAfterAsync(() => {
                if (feedback) {
                    feedback.className = "js_b2b_form_feedback mt-3 alert alert-danger";
                    feedback.textContent = "Có lỗi kết nối khi gửi chào giá.";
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
    .add("b2b_website.buy_detail", B2BBuyDetail);
