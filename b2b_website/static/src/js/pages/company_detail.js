/** @odoo-module **/

import publicWidget from "@web/public/widget";

publicWidget.registry.B2BCompanyDetail = publicWidget.Widget.extend({
    selector: ".b2b_company_detail_wrap",
    events: {
        "click .js_b2b_company_tab": "_onSwitchTab",
    },

    _onSwitchTab(ev) {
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
    },
});
