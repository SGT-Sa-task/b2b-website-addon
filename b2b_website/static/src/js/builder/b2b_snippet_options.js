/** @odoo-module **/

import { BaseOptionComponent } from "@html_builder/core/utils";
import { Plugin } from "@html_editor/plugin";
import { registry } from "@web/core/registry";

export class B2BHeroSearchOption extends BaseOptionComponent {
    static template = "b2b_website.B2BHeroSearchOption";
    static selector = ".s_b2b_hero_search";
    static title = "B2B Hero & Search";
}

export class B2BProductShowcaseOption extends BaseOptionComponent {
    static template = "b2b_website.B2BProductShowcaseOption";
    static selector = ".s_b2b_product_showcase";
    static title = "B2B Product Showcase";
}

export class B2BSnippetOptionsPlugin extends Plugin {
    static id = "b2bSnippetOptions";
    resources = {
        builder_options: [B2BHeroSearchOption, B2BProductShowcaseOption],
    };
}

registry
    .category("website-plugins")
    .add(B2BSnippetOptionsPlugin.id, B2BSnippetOptionsPlugin);
