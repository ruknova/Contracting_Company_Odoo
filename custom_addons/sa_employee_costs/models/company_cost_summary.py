from odoo import fields, models, tools

from .employee_cost import COST_TYPES


class EmployeeCostBillSummary(models.Model):
    _name = "sa.employee.cost.bill.summary"
    _description = "Company Employee Cost by Vendor Bill"
    _auto = False
    _rec_name = "bill_id"
    _order = "date desc, id desc"

    company_id = fields.Many2one("res.company", readonly=True)
    currency_id = fields.Many2one("res.currency", readonly=True)
    bill_id = fields.Many2one("account.move", string="Vendor Bill / Credit", readonly=True)
    vendor_id = fields.Many2one("res.partner", readonly=True)
    date = fields.Date("Accounting Date", readonly=True)
    cost_type = fields.Selection(
        COST_TYPES + [("mixed", "Mixed bills – unallocated balance")],
        string="Cost Type", readonly=True,
    )
    billed_cost = fields.Monetary(
        "Billed Cost", readonly=True,
        help="Signed total of tagged item lines on posted bills and credits, in company currency.",
    )
    outstanding = fields.Monetary(
        "Outstanding Balance", readonly=True,
        help="Current unpaid bill balance including applicable taxes, less open credits. "
             "A bill containing multiple categories or unrelated charges appears under Mixed bills for its outstanding balance.",
    )

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE VIEW sa_employee_cost_bill_summary AS
            WITH cost_bills AS (
                SELECT DISTINCT move.id
                  FROM account_move move
                  JOIN account_move_line line ON line.move_id = move.id
                 WHERE move.state = 'posted'
                   AND move.move_type IN ('in_invoice', 'in_refund')
                   AND line.display_type = 'product'
                   AND line.employee_cost_type IS NOT NULL
            ), categories AS (
                SELECT line.move_id, line.employee_cost_type AS cost_type,
                       MIN(line.id) AS first_line_id, SUM(line.balance) AS amount
                  FROM account_move_line line
                  JOIN cost_bills bill ON bill.id = line.move_id
                 WHERE line.display_type = 'product'
                   AND (line.balance <> 0 OR line.employee_cost_type IS NOT NULL)
                 GROUP BY line.move_id, line.employee_cost_type
            ), payable AS (
                SELECT line.move_id, MIN(line.id) AS payable_id, -SUM(line.amount_residual) AS outstanding
                  FROM account_move_line line
                  JOIN cost_bills bill ON bill.id = line.move_id
                 WHERE line.display_type = 'payment_term'
                 GROUP BY line.move_id
            ), bill_totals AS (
                SELECT cat.move_id, COUNT(*) AS category_count, payable.payable_id,
                       COALESCE(payable.outstanding, 0) AS outstanding
                  FROM categories cat
                  LEFT JOIN payable ON payable.move_id = cat.move_id
                 GROUP BY cat.move_id, payable.payable_id, payable.outstanding
            ), report_rows AS (
                SELECT cat.first_line_id AS id, cat.move_id, cat.cost_type, cat.amount AS billed_cost,
                       CASE WHEN bill.category_count = 1 THEN bill.outstanding ELSE 0 END AS outstanding
                  FROM categories cat JOIN bill_totals bill ON bill.move_id = cat.move_id
                 WHERE cat.cost_type IS NOT NULL
                UNION ALL
                SELECT bill.payable_id, bill.move_id, 'mixed', 0, bill.outstanding
                  FROM bill_totals bill
                 WHERE bill.category_count > 1 AND bill.outstanding <> 0
            )
            SELECT row_data.id, move.id AS bill_id, move.company_id, company.currency_id,
                   move.partner_id AS vendor_id, move.date, row_data.cost_type,
                   row_data.billed_cost, row_data.outstanding
              FROM report_rows row_data
              JOIN account_move move ON move.id = row_data.move_id
              JOIN res_company company ON company.id = move.company_id
        """)
