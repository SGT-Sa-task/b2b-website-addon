import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

const ITEMS_PER_PAGE = 3;

export class B2BHighlightGroups extends Interaction {
    static selector = ".s_b2b_highlight_groups";

    setup() {
        this.groupsData = {};
    }

    async willStart() {
        try {
            const data = await rpc("/b2b/api/homepage/highlights", { per_group: 9 });
            this.groupsData = data.groups || {};
        } catch {
            this.groupsData = {};
        }
    }

    start() {
        for (const colEl of this.el.querySelectorAll(".b2b_highlight_col")) {
            const groupKey = colEl.dataset.group;
            this._renderGroupPage(colEl, groupKey, 0);
        }
    }

    _renderGroupPage(colEl, groupKey, pageIndex) {
        const items = this.groupsData[groupKey] || [];
        const itemsEl = colEl.querySelector(".b2b_hl_items");
        const dotsEl = colEl.querySelector(".b2b_hl_dots");
        if (!itemsEl || !dotsEl) {
            return;
        }
        itemsEl.replaceChildren();
        dotsEl.replaceChildren();

        if (!items.length) {
            const empty = document.createElement("div");
            empty.className = "small text-muted";
            empty.style.gridColumn = "1 / -1";
            empty.textContent = "Chưa có sản phẩm trong nhóm này.";
            itemsEl.appendChild(empty);
            return;
        }

        const totalPages = Math.ceil(items.length / ITEMS_PER_PAGE);
        const safePage = Math.max(0, Math.min(pageIndex, totalPages - 1));
        const slice = items.slice(
            safePage * ITEMS_PER_PAGE,
            (safePage + 1) * ITEMS_PER_PAGE
        );

        for (const prod of slice) {
            itemsEl.appendChild(this._buildMiniCard(prod, groupKey));
        }

        if (totalPages > 1) {
            for (let idx = 0; idx < totalPages; idx += 1) {
                const dot = document.createElement("button");
                dot.type = "button";
                dot.className = `b2b_hl_dot${idx === safePage ? " active" : ""}`;
                dot.setAttribute("aria-label", `Trang ${idx + 1}`);
                dot.addEventListener("click", () => {
                    this._renderGroupPage(colEl, groupKey, idx);
                });
                dotsEl.appendChild(dot);
            }
        }
    }

    _buildMiniCard(prod, groupKey) {
        const card = document.createElement("a");
        card.className = "b2b_hl_mini_card";
        card.href = prod.url;

        const imgWrap = document.createElement("div");
        imgWrap.className = "b2b_hl_mini_img_wrap";
        const img = document.createElement("img");
        img.src = prod.image_url;
        img.alt = prod.name;
        img.loading = "lazy";
        imgWrap.appendChild(img);

        if (groupKey === "best_offer" && prod.discount_percent > 0) {
            const badge = document.createElement("span");
            badge.className = "b2b_hl_discount";
            badge.textContent = `-${prod.discount_percent}%`;
            imgWrap.appendChild(badge);
        }
        card.appendChild(imgWrap);

        const name = document.createElement("div");
        name.className = "b2b_hl_mini_name b2b_clamp_2";
        name.textContent = prod.name;
        card.appendChild(name);

        if (groupKey === "new_arrival" && prod.supplier_name) {
            const meta = document.createElement("div");
            meta.className = "b2b_hl_mini_meta b2b_clamp_1";
            meta.textContent = prod.supplier_name;
            card.appendChild(meta);
        } else {
            const price = document.createElement("div");
            price.className = "b2b_hl_mini_price b2b_clamp_1";
            price.textContent = prod.price_display || "Liên hệ báo giá";
            card.appendChild(price);

            if (prod.moq) {
                const moqEl = document.createElement("div");
                moqEl.className = "b2b_hl_mini_meta b2b_clamp_1";
                moqEl.textContent = `MOQ: ${prod.moq}`;
                card.appendChild(moqEl);
            }
        }

        return card;
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.highlight_groups", B2BHighlightGroups);
