from odoo import _, api, fields, models, tools
from odoo.exceptions import ValidationError

from .employee_cost import COST_TYPES


class CostPlan(models.Model):
    _inherit = "sa.employee.cost.plan"

    allocation_method = fields.Selection([("manual", "Manual"), ("workdays", "Confirmed workdays")],
                                         required=True, default="manual")
    covered_ids = fields.Many2many("hr.employee", "sa_cost_plan_covered_rel", "plan_id", "employee_id",
                                   string="Covered Employees", check_company=True)
    period_start = fields.Date("Coverage From")
    period_end = fields.Date("Coverage Through")
    expected_days = fields.Float("Working Days per Employee",
                                 help="Scheduled working days for one employee across this coverage period.")
    project_share_ids = fields.One2many("sa.cost.project.share", "plan_id", string="Calculated Project Shares")

    @api.constrains("allocation_method", "allocation_ids", "employee_id", "covered_ids",
                    "period_start", "period_end", "expected_days")
    def _check_workday_setup(self):
        for plan in self.filtered(lambda p: p.allocation_method == "workdays"):
            if plan.allocation_ids or plan.employee_id:
                raise ValidationError(_("Clear manual allocations and the single employee before switching methods."))
            if not plan.covered_ids or not plan.period_start or not plan.period_end or plan.period_start > plan.period_end:
                raise ValidationError(_("Choose covered employees and a valid coverage period."))
            if not 0 < plan.expected_days <= (plan.period_end - plan.period_start).days + 1:
                raise ValidationError(_("Working days must be positive and fit within the coverage period."))

    @api.depends("amount", "allocation_ids.amount", "allocation_method", "covered_ids",
                 "period_start", "period_end", "expected_days")
    def _compute_unallocated_amount(self):
        super()._compute_unallocated_amount()
        for plan in self.filtered(lambda p: p.allocation_method == "workdays"):
            plan.unallocated_amount = plan.amount - sum(plan.project_share_ids.mapped("amount"))

    def _invalidate_workday_costs(self):
        self.env["sa.cost.project.share"].invalidate_model()
        self.invalidate_model(["project_share_ids", "unallocated_amount"])

    def write(self, vals):
        result = super().write(vals)
        self._invalidate_workday_costs()
        return result


class CostAllocation(models.Model):
    _inherit = "sa.employee.cost.allocation"

    @api.constrains("plan_id")
    def _check_manual_plan(self):
        if any(plan.allocation_method == "workdays" for plan in self.plan_id):
            raise ValidationError(_("This plan calculates its allocations from attendance."))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.env["sa.employee.cost.plan"]._invalidate_workday_costs()
        return records

    def write(self, vals):
        result = super().write(vals)
        self.env["sa.employee.cost.plan"]._invalidate_workday_costs()
        return result

    def unlink(self):
        result = super().unlink()
        self.env["sa.employee.cost.plan"]._invalidate_workday_costs()
        return result


class ProjectShare(models.Model):
    _name = "sa.cost.project.share"
    _description = "Employee Cost Share by Project"
    _auto = False
    _rec_name = "project_id"
    _depends = {
        "sa.site.day.line": ["day_id", "employee_id", "work_date", "worked", "shift"],
        "sa.site.day": ["crew_id"], "sa.site.crew": ["company_id", "project_id"],
        "sa.employee.cost.plan": ["company_id", "currency_id", "amount", "period_start", "period_end",
                                  "expected_days", "allocation_method", "covered_ids", "due_date", "cost_type"],
        "sa.employee.cost.allocation": ["plan_id", "project_id", "employee_id", "amount"],
        "res.currency": ["rounding"],
    }

    plan_id = fields.Many2one("sa.employee.cost.plan", readonly=True)
    company_id = fields.Many2one("res.company", readonly=True)
    currency_id = fields.Many2one("res.currency", readonly=True)
    project_id = fields.Many2one("project.project", readonly=True)
    employee_id = fields.Many2one("hr.employee", readonly=True)
    due_date = fields.Date(readonly=True)
    cost_type = fields.Selection(COST_TYPES, readonly=True)
    worked_days = fields.Float(readonly=True)
    amount = fields.Monetary("Allocated Cost", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE VIEW sa_cost_project_share AS
            WITH covered AS (
                SELECT plan_id, employee_id, count(*) OVER (PARTITION BY plan_id) AS headcount
                FROM sa_cost_plan_covered_rel
            ), by_project AS (
                SELECT p.id AS plan_id, member.employee_id, crew.project_id, min(l.id) AS first_line,
                       sum(CASE WHEN l.shift = 'full' THEN 1 ELSE 0.5 END) AS days,
                       p.amount::numeric / member.headcount AS employee_budget, p.expected_days::numeric AS expected_days
                FROM sa_employee_cost_plan p
                JOIN covered member ON member.plan_id = p.id
                JOIN sa_site_day_line l ON l.employee_id = member.employee_id AND l.worked
                     AND l.work_date BETWEEN p.period_start AND p.period_end
                JOIN sa_site_day d ON d.id = l.day_id
                JOIN sa_site_crew crew ON crew.id = d.crew_id AND crew.company_id = p.company_id
                WHERE p.allocation_method = 'workdays'
                GROUP BY p.id, member.employee_id, member.headcount, crew.project_id
            ), shares AS (
                SELECT *, employee_budget * days / greatest(expected_days,
                    sum(days) OVER (PARTITION BY plan_id, employee_id)) AS raw_share
                FROM by_project
            ), totals AS (
                SELECT s.*, sum(raw_share) OVER (PARTITION BY plan_id ORDER BY employee_id, project_id) AS running
                FROM shares s
            )
            SELECT p.id::bigint * 4294967296 + t.first_line AS id, p.id AS plan_id, p.company_id,
                   p.currency_id, t.project_id, t.employee_id, p.due_date, p.cost_type, t.days AS worked_days,
                   (round(t.running / c.rounding::numeric) - round((t.running - t.raw_share) / c.rounding::numeric))
                       * c.rounding::numeric AS amount
            FROM totals t JOIN sa_employee_cost_plan p ON p.id = t.plan_id
            JOIN res_currency c ON c.id = p.currency_id
            UNION ALL
            SELECT a.id::bigint, p.id, p.company_id, p.currency_id, a.project_id,
                   a.employee_id, p.due_date, p.cost_type, NULL::numeric, a.amount
            FROM sa_employee_cost_allocation a JOIN sa_employee_cost_plan p ON p.id = a.plan_id
            WHERE p.allocation_method = 'manual'
        """)
