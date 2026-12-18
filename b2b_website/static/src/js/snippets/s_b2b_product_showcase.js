/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/public/widget";

publicWidget.registry.B2BProductShowcase = publicWidget.Widget.extend({
    selector: ".s_b2b_product_showcase",

    async start() {
        await this._super(...arguments);
        const limit = parseInt(this.el.dataset.limit || "12", 10) || 12;
        try {
            const data = await rpc("/b2b/api/homepage/products", { limit });
            this._renderProducts(data.products || []);
        } catch {
            this._renderProducts([]);
        }
    },

    _renderProducts(products) {
        const gridEl = this.el.querySelector(".b2b_product_grid");
        if (!gridEl) {
            return;
        }
        gridEl.replaceChildren();

        if (!products.length) {
            const empty = document.createElement("div");
            empty.className = "small text-muted p-3";
            empty.textContent = "Chưa có sản phẩm nào được xuất bản.";
            gridEl.appendChild(empty);
            return;
        }

        for (const prod of products) {
            gridEl.appendChild(this._buildCard(prod));
        }
    },

    _buildCard(prod) {
        const card = document.createElement("a");
        card.className = "b2b_prod_card";
        card.href = prod.url;

        // Media wrapper
        const media = document.createElement("div");
        media.className = "b2b_prod_media";

        const badges = document.createElement("div");
        badges.className = "b2b_prod_badges";
        if (prod.highlight_group === "new_arrival") {
            const bNew = document.createElement("span");
            bNew.className = "b2b_badge_new";
            bNew.textContent = "Mới ★";
            badges.appendChild(bNew);
        }
        if (prod.has_video) {
            const bVid = document.createElement("span");
            bVid.className = "b2b_badge_video";
            bVid.textContent = "Video ▶";
            badges.appendChild(bVid);
        }
        if (badges.childElementCount) {
            media.appendChild(badges);
        }

        const img = document.createElement("img");
        img.src = prod.image_url;
        img.alt = prod.name;
        img.loading = "lazy";
        media.appendChild(img);
        card.appendChild(media);

        // Card body
        const body = document.createElement("div");
        body.className = "b2b_prod_body";

        if (prod.brand_logo_url || prod.supplier_name) {
            const brand = document.createElement("div");
            brand.className = "b2b_prod_brand";
            if (prod.brand_logo_url) {
                const logo = document.createElement("img");
                logo.src = prod.brand_logo_url;
                logo.alt = prod.supplier_name || prod.name;
                logo.loading = "lazy";
                brand.appendChild(logo);
            } else {
                const sup = document.createElement("span");
                sup.className = "b2b_prod_supplier_text b2b_clamp_1";
                sup.textContent = prod.supplier_name;
                brand.appendChild(sup);
            }
            body.appendChild(brand);
        }

        const title = document.createElement("div");
        title.className = "b2b_prod_title b2b_clamp_2";
        title.textContent = prod.name;
        body.appendChild(title);

        if (prod.default_code) {
            const code = document.createElement("div");
            code.className = "b2b_prod_code b2b_clamp_1";
            code.textContent = prod.default_code;
            body.appendChild(code);
        }

        if (prod.specs && prod.specs.length) {
            const specList = document.createElement("ul");
            specList.className = "b2b_prod_specs";
            for (const spec of prod.specs.slice(0, 3)) {
                const li = document.createElement("li");
                const tagIcon = document.createElement("i");
                tagIcon.className = "fa fa-tag";
                const text = document.createElement("span");
                text.className = "b2b_clamp_1";
                text.textContent = spec;
                li.append(tagIcon, text);
                specList.appendChild(li);
            }
            body.appendChild(specList);
        }

        const summary = document.createElement("div");
        summary.className = "b2b_prod_summary_text";
        summary.textContent =
            prod.spec_summary ||
            (prod.moq ? `MOQ: ${prod.moq}` : "Sản phẩm đạt chuẩn giao thương B2B.");
        body.appendChild(summary);

        const ctaWrap = document.createElement("div");
        ctaWrap.className = "b2b_prod_cta_wrap";
        const ctaBtn = document.createElement("span");
        ctaBtn.className = "b2b_btn_primary";
        ctaBtn.textContent = "Tìm hiểu thêm";
        ctaWrap.appendChild(ctaBtn);
        body.appendChild(ctaWrap);

        card.appendChild(body);
        return card;
    },
});
