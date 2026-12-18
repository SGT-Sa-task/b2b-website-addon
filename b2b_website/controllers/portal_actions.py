from odoo import http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools.translate import _


class B2BPortalActionsController(http.Controller):
    """JSON endpoints for Inquiry, Buy Offer, Reveal Phone & Follow actions."""

    @http.route(
        "/b2b/api/inquiry/submit",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def submit_inquiry(self, **payload):
        inquiry_type = payload.get("inquiry_type") or "consult"
        if inquiry_type not in ("product_rfq", "company_quote", "consult"):
            inquiry_type = "consult"

        contact_name = (payload.get("contact_name") or "").strip()
        email = (payload.get("email") or "").strip()
        phone = (payload.get("phone") or "").strip()
        company_name = (payload.get("company_name") or "").strip()
        message = (payload.get("message") or "").strip()

        if not contact_name:
            return {
                "ok": False,
                "message": _("Vui lòng nhập họ và tên người liên hệ."),
            }
        if not (email or phone):
            return {
                "ok": False,
                "message": _(
                    "Vui lòng cung cấp ít nhất Số điện thoại hoặc Email liên hệ."
                ),
            }

        vals = {
            "inquiry_type": inquiry_type,
            "contact_name": contact_name,
            "company_name": company_name,
            "email": email,
            "phone": phone,
            "message": message,
        }
        salutation = payload.get("salutation")
        if salutation in ("mr", "ms"):
            vals["salutation"] = salutation

        subject_topic = payload.get("subject_topic")
        valid_topics = (
            "wholesale_project",
            "distributor",
            "sample_catalog",
            "technical_consult",
            "other",
        )
        if subject_topic in valid_topics:
            vals["subject_topic"] = subject_topic

        unit_label = (payload.get("unit_label") or "").strip()
        if unit_label:
            vals["unit_label"] = unit_label

        qty_raw = payload.get("quantity")
        if qty_raw not in (None, ""):
            try:
                qty = float(qty_raw)
                if qty < 0:
                    return {
                        "ok": False,
                        "message": _("Số lượng yêu cầu không được nhỏ hơn 0."),
                    }
                vals["quantity"] = qty
            except (TypeError, ValueError):
                return {
                    "ok": False,
                    "message": _("Số lượng không hợp lệ."),
                }

        product_id = payload.get("product_tmpl_id")
        if product_id:
            try:
                prod = request.env["product.template"].sudo().browse(int(product_id))
                if prod.exists():
                    vals["product_tmpl_id"] = prod.id
                    if not vals.get("target_partner_id") and prod.b2b_company_id:
                        vals["target_partner_id"] = prod.b2b_company_id.id
            except (TypeError, ValueError):
                pass

        partner_id = payload.get("target_partner_id")
        if partner_id:
            try:
                partner = request.env["res.partner"].sudo().browse(int(partner_id))
                if partner.exists() and partner.is_b2b_company:
                    vals["target_partner_id"] = partner.id
            except (TypeError, ValueError):
                pass

        try:
            inquiry = request.env["b2b.inquiry"].sudo().create(vals)
        except ValidationError as exc:
            return {"ok": False, "message": str(exc)}

        return {
            "ok": True,
            "code": inquiry.name,
            "message": _(
                "Yêu cầu %(inquiry_code)s đã được tiếp nhận. Saigon Trade sẽ phản hồi sớm nhất.",
                inquiry_code=inquiry.name,
            ),
        }

    @http.route(
        "/b2b/api/buy-request/<int:req_id>/offer",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def submit_buy_offer(self, req_id, **payload):
        buy_req = request.env["b2b.buy.request"].sudo().browse(req_id).exists()
        if not buy_req or not buy_req.is_published:
            return {
                "ok": False,
                "message": _("Không tìm thấy yêu cầu mua hàng."),
            }
        if not buy_req._is_accepting_offers():
            return {
                "ok": False,
                "message": _("Yêu cầu mua hàng này đã đóng hoặc hết hạn nhận chào giá."),
            }

        supplier_company_name = (payload.get("supplier_company_name") or "").strip()
        contact_name = (payload.get("contact_name") or "").strip()
        contact_email = (payload.get("contact_email") or "").strip()
        contact_phone = (payload.get("contact_phone") or "").strip()
        proposal_message = (payload.get("proposal_message") or "").strip()

        if not (
            supplier_company_name
            and contact_name
            and contact_email
            and proposal_message
        ):
            return {
                "ok": False,
                "message": _(
                    "Vui lòng điền đầy đủ tên công ty, người liên hệ, email và nội dung chào giá."
                ),
            }

        offer = (
            request.env["b2b.buy.offer"]
            .sudo()
            .create(
                {
                    "buy_request_id": buy_req.id,
                    "supplier_company_name": supplier_company_name,
                    "contact_name": contact_name,
                    "contact_email": contact_email,
                    "contact_phone": contact_phone,
                    "quoted_price": (payload.get("quoted_price") or "").strip(),
                    "delivery_lead_time": (
                        payload.get("delivery_lead_time") or ""
                    ).strip(),
                    "proposal_message": proposal_message,
                }
            )
        )
        return {
            "ok": True,
            "code": offer.name,
            "offer_count": buy_req.offer_count,
            "message": _(
                "Chào giá %(offer_code)s đã gửi thành công tới bộ phận thu mua.",
                offer_code=offer.name,
            ),
        }

    @http.route(
        "/b2b/api/company/<int:partner_id>/phone",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_company_phone(self, partner_id, **kwargs):
        partner = request.env["res.partner"].sudo().browse(partner_id).exists()
        if (
            not partner
            or not partner.is_b2b_company
            or not partner.b2b_is_published
            or not partner.active
        ):
            return {"ok": False, "phone": ""}
        return {"ok": True, "phone": partner.phone or ""}

    @http.route(
        "/b2b/api/company/<int:partner_id>/follow",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def toggle_company_follow(self, partner_id, action="follow", **kwargs):
        partner = request.env["res.partner"].sudo().browse(partner_id).exists()
        if (
            not partner
            or not partner.is_b2b_company
            or not partner.b2b_is_published
            or not partner.active
        ):
            return {"ok": False, "follower_count": 0}
        delta = -1 if action == "unfollow" else 1
        new_count = max(0, (partner.b2b_follower_count or 0) + delta)
        partner.write({"b2b_follower_count": new_count})
        return {"ok": True, "follower_count": new_count}
