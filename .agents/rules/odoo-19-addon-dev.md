---
trigger: model_decision
glob: "*.py, *.xml"
description: "Trách code lỗi cho các addon và test"
---

# Odoo 19 Addon Development

Khi code addon thì phải dảm bảo code tương thích với phiên bản Odoo 19.

## Core Odoo 19 Schema Rule: `res.partner`

- Từ phiên bản Odoo 19, trường `mobile` đã bị loại bỏ khỏi model `res.partner` và hợp nhất vào trường `phone`.
- Từ Odoo 18.0 trở đi, thẻ `<tree>` đã chính thức bị loại bỏ hoàn toàn và đổi tên thành thẻ `<list>`.
- Khi dịch thuật

```python
# Không nên, bị báo lỗi
from odoo import _

# Nên
from odoo.tools.translate import _
```

## Website Snippet Options trong Odoo 19

- Template QWeb `website.snippet_options` (cùng các thẻ `<we-select>`, `<we-button>`) **đã bị loại bỏ** trong Odoo 19.
- Không kế thừa `inherit_id="website.snippet_options"` (sẽ gây lỗi `ValueError: External ID not found in the system: website.snippet_options`).
- Thay vào đó, tạo **OWL Option Component** (`BaseOptionComponent` + `Plugin` đăng ký vào `registry.category("website-plugins")`) và template OWL dùng `<BuilderRow>`, `<BuilderSelect>`, `<BuilderSelectItem classAction="...">`, rồi khai báo cả JS & XML vào bundle `"website.website_builder_assets"` trong `__manifest__.py`.
