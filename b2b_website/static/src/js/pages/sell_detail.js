/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/public/widget";

publicWidget.registry.B2BSellDetail = publicWidget.Widget.extend({
    selector: ".b2b_sell_detail_wrap",
    events: {
        "click .js_b2b_thumb_btn": "_onSelectThumb",
        "click .js_b2b_share_btn": "_onShareProduct",
        "click .js_b2b_follow_btn": "_onToggleFollow",
        "click .js_b2b_reveal_phone_btn": "_onRevealPhone",
    },

    _onSelectThumb(ev) {
        const btn = ev.currentTarget;
        const src = btn.dataset.imgSrc;
        const mainImg = this.el.querySelector(".js_b2b_gallery_main_img");
        if (mainImg && src) {
            mainImg.src = src;
        }
        this.el.querySelectorAll(".js_b2b_thumb_btn").forEach((el) => {
            el.classList.toggle("active", el === btn);
        });
    },

    async _onShareProduct() {
        const url = window.location.href;
        if (navigator.share) {
            try {
                await navigator.share({ title: document.title, url });
                return;
            } catch {
                // Fallback to clipboard copy
            }
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(url);
            const btn = this.el.querySelector(".js_b2b_share_btn");
            if (btn) {
                btn.textContent = "Đã sao chép link";
            }
        }
    },

    async _onToggleFollow(ev) {
        const btn = ev.currentTarget;
        const partnerId = Number(btn.dataset.partnerId);
        if (!partnerId) {
            return;
        }
        const storageKey = `b2b_followed_${partnerId}`;
        const alreadyFollowed = Boolean(window.localStorage.getItem(storageKey));
        const action = alreadyFollowed ? "unfollow" : "follow";
        try {
            const res = await rpc(`/b2b/api/company/${partnerId}/follow`, { action });
            if (res && typeof res.follower_count === "number") {
                const countEl = btn.querySelector(".js_b2b_follower_count");
                if (countEl) {
                    countEl.textContent = String(res.follower_count);
                }
                if (action === "follow") {
                    window.localStorage.setItem(storageKey, "1");
                    btn.classList.add("active");
                } else {
                    window.localStorage.removeItem(storageKey);
                    btn.classList.remove("active");
                }
            }
        } catch {
            // Keep UI stable if offline
        }
    },

    async _onRevealPhone(ev) {
        const btn = ev.currentTarget;
        const partnerId = Number(btn.dataset.partnerId);
        const resultEl = this.el.querySelector(".js_b2b_phone_result");
        if (!partnerId || !resultEl) {
            return;
        }
        try {
            const res = await rpc(`/b2b/api/company/${partnerId}/phone`, {});
            if (res && res.phone) {
                resultEl.textContent = `SĐT liên hệ: ${res.phone}`;
            } else {
                resultEl.textContent = "Vui lòng gửi form báo giá để kết nối.";
            }
        } catch {
            resultEl.textContent = "Không thể tải số điện thoại lúc này.";
        }
    },
});
