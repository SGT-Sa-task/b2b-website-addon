import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

export class B2BCompanyDetail extends Interaction {
    static selector = ".b2b_company_detail_wrap";
    dynamicContent = {
        ".js_b2b_company_tab": {
            "t-on-click": this.onSwitchTab,
        },
    };

    onSwitchTab(ev) {
        const targetTab = ev.currentTarget.dataset.tab;
        if (!targetTab) {
            return;
        }
        this.el.querySelectorAll(".js_b2b_company_tab").forEach((btn) => {
            if (btn.classList.contains("b2b_tab_btn")) {
                btn.classList.toggle("active", btn.dataset.tab === targetTab);
            }
        });
        this.el.querySelectorAll(".js_b2b_tab_panel").forEach((panel) => {
            panel.classList.toggle(
                "d-none",
                panel.dataset.tabPanel !== targetTab
            );
        });
    }
}

registry
    .category("public.interactions")
    .add("b2b_website.company_detail", B2BCompanyDetail);
