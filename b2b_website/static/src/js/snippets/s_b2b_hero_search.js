import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BHeroSearch extends Interaction {
    static selector = ".s_b2b_hero_search";
    dynamicContent = {
        ".js_b2b_toggle_adv_filter": {
            "t-on-click": this.onToggleAdvancedFilter,
        },
    };

    setup() {
        this.categories = [];
        this.keywords = [];
    }

    async willStart() {
        try {
            const data = await rpc("/b2b/api/homepage/hero", {
                limit_categories: 9,
                limit_keywords: 6,
            });
            this.categories = data.categories || [];
            this.keywords = data.keywords || [];
        } catch {
            this.categories = [];
            this.keywords = [];
        }
    }

    start() {
        this._renderCategories(this.categories);
        this._populateAdvCategories(this.categories);
        this._renderKeywords(this.keywords);
    }

    onToggleAdvancedFilter() {
        const panel = this.el.querySelector(".js_b2b_adv_panel");
        if (panel) {
            panel.classList.toggle("d-none");
        }
    }

    _populateAdvCategories(categories) {
        const select = this.el.querySelector(".js_b2b_adv_cat");
        if (!select) {
            return;
        }
        while (select.options.length > 1) {
            select.remove(1);
        }
        for (const cat of categories) {
            const opt = document.createElement("option");
            opt.value = String(cat.id);
            opt.textContent = cat.name;
            select.appendChild(opt);
        }
    }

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
    }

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
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.hero_search", B2BHeroSearch);
