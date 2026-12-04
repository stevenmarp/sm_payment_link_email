from odoo import fields, models
from odoo.tools import clean_context


class SaleOrder(models.Model):
    _inherit = "sale.order"

    sm_include_payment_link = fields.Boolean(string="Include Payment Link in Email", copy=False)

    def _sm_email_payment_link(self):
        self.ensure_one()
        self.check_access("read")
        if not self.sm_include_payment_link or self.state == "cancel":
            return False
        values = self._get_default_payment_link_values()
        if self.currency_id.compare_amounts(values.get("amount") or 0.0, 0) <= 0:
            return False
        wizard = self.env["payment.link.wizard"].with_context(clean_context(self.env.context)).new(dict(values, res_model=self._name, res_id=self.id))
        return wizard.link

    def _find_mail_template(self):
        self.ensure_one()
        if self.sm_include_payment_link and not self.env.context.get("proforma"):
            return self.env.ref("sm_payment_link_email.email_template_sale_payment")
        return super()._find_mail_template()


class AccountMove(models.Model):
    _inherit = "account.move"

    sm_include_payment_link = fields.Boolean(string="Include Payment Link in Email", copy=False)

    def _sm_email_payment_link(self):
        self.ensure_one()
        self.check_access("read")
        if not self.sm_include_payment_link or self.move_type != "out_invoice" or self.state != "posted":
            return False
        values = self._get_default_payment_link_values()
        if self.currency_id.compare_amounts(values.get("amount") or 0.0, 0) <= 0:
            return False
        wizard = self.env["payment.link.wizard"].with_context(clean_context(self.env.context)).new(dict(values, res_model=self._name, res_id=self.id))
        return wizard.link

    def _get_mail_template(self):
        if len(self) == 1 and self.move_type == "out_invoice" and self.sm_include_payment_link and self.state == "posted" and self.currency_id.compare_amounts(self.amount_residual, 0) > 0:
            return self.env.ref("sm_payment_link_email.email_template_invoice_payment")
        return super()._get_mail_template()
