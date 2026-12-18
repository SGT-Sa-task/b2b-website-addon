/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/public/widget";

publicWidget.registry.B2BPromoCarousel = publicWidget.Widget.extend({
    selector: ".s_b2b_promo_carousel",
    events: {
        "click .b2b_promo_prev": "_onPrevClick",
        "click .b2b_promo_next": "_onNextClick",
    },

    async start() {
        await this._super(...arguments);
        try {
            const data = await rpc("/b2b/api/homepage/promotions", { limit: 10 });
            this._renderBanners(data.banners || []);
        } catch {
            this._renderBanners([]);
        }
    },

    _renderBanners(banners) {
        const track = this.el.querySelector(".b2b_promo_track");
        if (!track) {
            return;
        }
        track.replaceChildren();

        if (!banners.length) {
            const empty = document.createElement("div");
            empty.className = "small text-muted p-3";
            empty.textContent = "Hiện chưa có chương trình khuyến mãi nào đang diễn ra.";
            track.appendChild(empty);
            return;
        }

        for (const banner of banners) {
            const card = document.createElement("a");
            card.className = "b2b_promo_card";
            card.href = banner.url;

            const img = document.createElement("img");
            img.src = banner.image_url;
            img.alt = banner.name;
            img.loading = "lazy";
            card.appendChild(img);

            const caption = document.createElement("div");
            caption.className = "b2b_promo_caption";

            const title = document.createElement("div");
            title.className = "b2b_promo_title b2b_clamp_1";
            title.textContent = banner.name;
            caption.appendChild(title);

            if (banner.subtitle) {
                const sub = document.createElement("div");
                sub.className = "b2b_promo_sub b2b_clamp_1";
                sub.textContent = banner.subtitle;
                caption.appendChild(sub);
            }

            card.appendChild(caption);
            track.appendChild(card);
        }
    },

    _onPrevClick() {
        const track = this.el.querySelector(".b2b_promo_track");
        if (track) {
            track.scrollBy({ left: -360, behavior: "smooth" });
        }
    },

    _onNextClick() {
        const track = this.el.querySelector(".b2b_promo_track");
        if (track) {
            track.scrollBy({ left: 360, behavior: "smooth" });
        }
    },
});
