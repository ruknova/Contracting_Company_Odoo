from odoo import _, api, fields, models, tools
from odoo.exceptions import ValidationError


COST_TYPES = [
    ("insurance", "Insurance"),
    ("iqama", "Iqama"),
    ("other", "Other expense"),
]


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    cost_employee_id = fields.Many2one(
        "hr.employee", string="Cost Employee", check_company=True,
        ondelete="restrict", index="btree_not_null", copy=True,
        help="Choose an employee for an individual cost. Leave empty for a company-wide bill line.",
    )
    employee_cost_type = fields.Selection(COST_TYPES, string="Employee Cost Type", copy=True)

    @api.constrains("cost_employee_id", "employee_cost_type", "display_type", "move_id")
    def _check_employee_cost(self):
        for line in self:
            if not (line.cost_employee_id or line.employee_cost_type):
                continue
            if line.cost_employee_id and not line.employee_cost_type:
                raise ValidationError(_("Choose a cost type for this employee on the bill line."))
            if line.move_id.move_type not in ("in_invoice", "in_refund") or line.display_type != "product":
                raise ValidationError(_("Employee costs belong on vendor bill or vendor credit note item lines."))


class EmployeeCost(models.Model):
    _name = "sa.employee.cost"
    _description = "Employee Cost from Vendor Bill"
    _auto = False
    _rec_name = "employee_id"
    _order = "date desc, id desc"

    employee_id = fields.Many2one("hr.employee", readonly=True)
    cost_type = fields.Selection(COST_TYPES, readonly=True)
    description = fields.Char(readonly=True)
    company_id = fields.Many2one("res.company", readonly=True)
    vendor_id = fields.Many2one("res.partner", readonly=True)
    bill_id = fields.Many2one(
        "account.move", readonly=True,
        groups="account.group_account_invoice,account.group_account_user",
    )
    date = fields.Date("Accounting Date", readonly=True)
    state = fields.Selection([("draft", "Draft"), ("posted", "Posted")], string="Bill Status", readonly=True)
    currency_id = fields.Many2one("res.currency", readonly=True)
    amount = fields.Monetary("Line Amount", currency_field="currency_id", readonly=True,
                             help="Signed bill item balance in company currency. Vendor credits reduce the total.")

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE VIEW sa_employee_cost AS
                SELECT line.id, line.cost_employee_id AS employee_id,
                       line.employee_cost_type AS cost_type, line.name AS description,
                       move.company_id, move.partner_id AS vendor_id, move.id AS bill_id,
                       move.date, move.state, line.company_currency_id AS currency_id,
                       line.balance AS amount
                  FROM account_move_line line
                  JOIN account_move move ON move.id = line.move_id
                 WHERE move.move_type IN ('in_invoice', 'in_refund')
                   AND move.state IN ('draft', 'posted')
                   AND line.display_type = 'product'
                   AND line.cost_employee_id IS NOT NULL
                   AND line.employee_cost_type IS NOT NULL
        """)
