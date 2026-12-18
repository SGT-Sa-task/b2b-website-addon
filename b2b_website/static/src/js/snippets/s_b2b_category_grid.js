/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/public/widget";

publicWidget.registry.B2BCategoryGrid = publicWidget.Widget.extend({
    selector: ".s_b2b_category_grid",

    async start() {
        await this._super(...arguments);
        try {
            const data = await rpc("/b2b/api/homepage/categories", { limit: 15 });
            this._renderGrid(data.categories || []);
        } catch {
            this._renderGrid([]);
        }
    },

    _renderGrid(categories) {
        const gridEl = this.el.querySelector(".b2b_category_grid");
        if (!gridEl) {
            return;
        }
        gridEl.replaceChildren();

        for (const cat of categories) {
            const card = document.createElement("a");
            card.className = "b2b_cat_card";
            card.href = cat.url;

            const iconWrap = document.createElement("span");
            iconWrap.className = "b2b_cat_icon_wrap";
            if (cat.icon_image_url) {
                const img = document.createElement("img");
                img.src = cat.icon_image_url;
                img.alt = cat.name;
                img.loading = "lazy";
                iconWrap.appendChild(img);
            } else {
                const icon = document.createElement("i");
                icon.className = `fa ${cat.icon_class || "fa-cube"}`;
                iconWrap.appendChild(icon);
            }

            const nameEl = document.createElement("span");
            nameEl.className = "b2b_cat_name b2b_clamp_2";
            nameEl.textContent = cat.name;

            card.append(iconWrap, nameEl);
            gridEl.appendChild(card);
        }

        const moreCard = document.createElement("a");
        moreCard.className = "b2b_cat_card b2b_cat_card_more";
        moreCard.href = "/san-pham-can-ban";

        const moreIconWrap = document.createElement("span");
        moreIconWrap.className = "b2b_cat_icon_wrap";
        const arrow = document.createElement("i");
        arrow.className = "fa fa-angle-right";
        moreIconWrap.appendChild(arrow);

        const moreLabel = document.createElement("span");
        moreLabel.className = "b2b_cat_name";
        moreLabel.textContent = "Xem thêm danh mục";

        moreCard.append(moreIconWrap, moreLabel);
        gridEl.appendChild(moreCard);
    },
});
