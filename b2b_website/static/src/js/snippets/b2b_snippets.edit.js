import { registry } from "@web/core/registry";

import { B2BCategoryGrid } from "./s_b2b_category_grid";
import { B2BHeroSearch } from "./s_b2b_hero_search";
import { B2BHighlightGroups } from "./s_b2b_highlight_groups";
import { B2BProductShowcase } from "./s_b2b_product_showcase";
import { B2BPromoCarousel } from "./s_b2b_promo_carousel";

const editRegistry = registry.category("public.interactions.edit");

editRegistry.add("b2b_website.hero_search", { Interaction: B2BHeroSearch });
editRegistry.add("b2b_website.category_grid", { Interaction: B2BCategoryGrid });
editRegistry.add("b2b_website.product_showcase", { Interaction: B2BProductShowcase });
editRegistry.add("b2b_website.highlight_groups", { Interaction: B2BHighlightGroups });
editRegistry.add("b2b_website.promo_carousel", { Interaction: B2BPromoCarousel });
