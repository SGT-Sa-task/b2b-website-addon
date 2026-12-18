/** @odoo-module **/

import { rpc } from "@web/core/network/rpc";
import publicWidget from "@web/public/widget";

publicWidget.registry.B2BHeroSearch = publicWidget.Widget.extend({
    selector: ".s_b2b_hero_search",

    async start() {
        await this._super(...arguments);
        try {
            const data = await rpc("/b2b/api/homepage/hero", {
                limit_categories: 9,
                limit_keywords: 6,
            });
            this._renderCategories(data.categories || []);
            this._renderKeywords(data.keywords || []);
        } catch {
            this._renderEmpty();
        }
    },

    _renderCategories(categories) {
        const listEl = this.el.querySelector(".b2b_hero_cat_list");
        if (!listEl) {
            return;
        }
        listEl.replaceChildren();
        if (!categories.length) {
            const li = document.createElement("li");
            li.className = "small text-muted p-2";
            li.textContent = "Chưa có ngành hàng nổi bật.";
            listEl.appendChild(li);
            return;
        }
        for (const cat of categories) {
            const li = document.createElement("li");
            const link = document.createElement("a");
            link.href = cat.url;

            const left = document.createElement("span");
            left.className = "b2b_cat_left";

            const icon = document.createElement("i");
            icon.className = `fa ${cat.icon_class || "fa-cube"}`;
            const label = document.createElement("span");
            label.className = "b2b_clamp_1";
            label.textContent = cat.name;

            left.append(icon, label);

            const chevron = document.createElement("i");
            chevron.className = "fa fa-angle-right text-muted";

            link.append(left, chevron);
            li.appendChild(link);
            listEl.appendChild(li);
        }
    },

    _renderKeywords(keywords) {
        const container = this.el.querySelector(".b2b_hero_keywords");
        if (!container) {
            return;
        }
        container.replaceChildren();
        for (const kw of keywords) {
            const link = document.createElement("a");
            link.href = kw.url;
            link.textContent = kw.name;
            container.appendChild(link);
        }
    },

    _renderEmpty() {
        const listEl = this.el.querySelector(".b2b_hero_cat_list");
        if (listEl) {
            listEl.replaceChildren();
        }
    },
});
