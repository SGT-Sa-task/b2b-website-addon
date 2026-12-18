import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BPromoCarousel extends Interaction {
    static selector = ".s_b2b_promo_carousel";
    dynamicContent = {
        ".b2b_promo_prev": {
            "t-on-click": this.onPrevClick,
        },
        ".b2b_promo_next": {
            "t-on-click": this.onNextClick,
        },
    };

    setup() {
        this.banners = [];
    }

    async willStart() {
        try {
            const data = await rpc("/b2b/api/homepage/promotions", { limit: 10 });
            this.banners = data.banners || [];
        } catch {
            this.banners = [];
        }
    }

    start() {
        this._renderBanners(this.banners);
    }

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

            if (banner.badge_label) {
                const badge = document.createElement("span");
                badge.className = "b2b_promo_badge";
                badge.textContent = banner.badge_label;
                caption.appendChild(badge);
            }

            const title = document.createElement("div");
            title.className = "b2b_promo_title b2b_clamp_1";
            title.textContent = banner.name;
            caption.appendChild(title);

            if (banner.subtitle) {
                const sub = document.createElement("div");
                sub.className = "b2b_promo_sub b2b_clamp_2";
                sub.textContent = banner.subtitle;
                caption.appendChild(sub);
            }

            const actionText = document.createElement("div");
            actionText.className = "b2b_promo_action";
            actionText.textContent = "Xem chi tiết →";
            caption.appendChild(actionText);

            card.appendChild(caption);
            track.appendChild(card);
        }
    }

    onPrevClick() {
        const track = this.el.querySelector(".b2b_promo_track");
        if (track) {
            track.scrollBy({ left: -360, behavior: "smooth" });
        }
    }

    onNextClick() {
        const track = this.el.querySelector(".b2b_promo_track");
        if (track) {
            track.scrollBy({ left: 360, behavior: "smooth" });
        }
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.promo_carousel", B2BPromoCarousel);
