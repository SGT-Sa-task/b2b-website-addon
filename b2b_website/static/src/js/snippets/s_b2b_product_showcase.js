import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BProductShowcase extends Interaction {
    static selector = ".s_b2b_product_showcase";

    setup() {
        this.featuredProducts = [];
        this.products = [];
        this.totalCount = 0;
    }

    async willStart() {
        const limit = parseInt(this.el.dataset.limit || "12", 10) || 12;
        try {
            const data = await rpc("/b2b/api/homepage/products", { limit });
            this.featuredProducts = data.featured_products || [];
            this.products = data.products || [];
            this.totalCount = data.total_count || 0;
        } catch {
            this.featuredProducts = [];
            this.products = [];
            this.totalCount = 0;
        }
    }

    start() {
        this._renderFeaturedHero(this.featuredProducts);
        this._updateTotalLink(this.totalCount);
        this._renderProducts(this.products);
    }

    _updateTotalLink(totalCount) {
        const link = this.el.querySelector(".js_b2b_products_total");
        if (!link || !totalCount) {
            return;
        }
        link.replaceChildren();
        link.append(
            document.createTextNode(`Xem tất cả (${totalCount.toLocaleString("vi-VN")}) `)
        );
        const icon = document.createElement("i");
        icon.className = "fa fa-angle-right";
        link.appendChild(icon);
    }

    _renderFeaturedHero(items) {
        const wrap = this.el.querySelector(".b2b_featured_hero_grid");
        if (!wrap) {
            return;
        }
        wrap.replaceChildren();
        if (!items.length) {
            wrap.classList.add("d-none");
            return;
        }
        wrap.classList.remove("d-none");

        for (const prod of items.slice(0, 3)) {
            const card = document.createElement("a");
            card.className = "b2b_featured_hero_card";
            card.href = prod.url;

            const media = document.createElement("div");
            media.className = "b2b_featured_hero_media";
            const img = document.createElement("img");
            img.src = prod.image_url;
            img.alt = prod.name;
            img.loading = "lazy";
            media.appendChild(img);

            const content = document.createElement("div");
            content.className = "b2b_featured_hero_body";

            const title = document.createElement("h3");
            title.className = "b2b_featured_hero_title b2b_clamp_2";
            title.textContent = prod.name;

            const desc = document.createElement("p");
            desc.className = "b2b_featured_hero_desc b2b_clamp_2";
            desc.textContent =
                prod.hero_tagline ||
                prod.spec_summary ||
                "Giải pháp cung ứng B2B chuẩn công nghiệp.";

            const cta = document.createElement("span");
            cta.className = "b2b_featured_hero_cta";
            cta.textContent = "XEM CHI TIẾT";

            content.append(title, desc, cta);
            card.append(media, content);
            wrap.appendChild(card);
        }
    }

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
    }

    _buildCard(prod) {
        const card = document.createElement("a");
        card.className = "b2b_prod_card";
        card.href = prod.url;

        const media = document.createElement("div");
        media.className = "b2b_prod_media";

        const badges = document.createElement("div");
        badges.className = "b2b_prod_badges";
        if (prod.highlight_group === "new_arrival") {
            const bNew = document.createElement("span");
            bNew.className = "b2b_badge_new";
            bNew.textContent = "MỚI";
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

        const specItems = [...(prod.specs || []).slice(0, 2)];
        if (prod.moq) {
            specItems.push(`MOQ: ${prod.moq}`);
        }
        if (specItems.length) {
            const specList = document.createElement("ul");
            specList.className = "b2b_prod_specs";
            for (const spec of specItems) {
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
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.product_showcase", B2BProductShowcase);
