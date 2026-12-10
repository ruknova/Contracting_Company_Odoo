from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from .employee_cost import COST_TYPES


class EmployeeCostPlan(models.Model):
    _name = "sa.employee.cost.plan"
    _description = "Planned Employee Cost"
    _order = "due_date, id"
    _check_company_auto = True

    name = fields.Char("Description", required=True)
    company_id = fields.Many2one(
        "res.company", default=lambda self: self.env.company, required=True, readonly=True,
        index=True, ondelete="restrict",
    )
    currency_id = fields.Many2one(related="company_id.currency_id", store=True)
    employee_id = fields.Many2one("hr.employee", check_company=True, ondelete="restrict",
                                  help="Leave blank for a cost covering several employees.")
    cost_type = fields.Selection(COST_TYPES, required=True)
    due_date = fields.Date(required=True, index=True)
    amount = fields.Monetary("Planned Amount", required=True)
    paid_amount = fields.Monetary("Paid in Plan", default=0, required=True,
                                  help="Manually tracked for planning. This field does not post a payment.")
    remaining_amount = fields.Monetary("Still to Pay", compute="_compute_remaining_amount", store=True)
    allocation_ids = fields.One2many("sa.employee.cost.allocation", "plan_id", string="Project Allocations")
    unallocated_amount = fields.Monetary("Company Overhead", compute="_compute_unallocated_amount",
                                         help="Part of the planned amount that is not assigned to any project.")

    _positive_amount = models.Constraint("CHECK(amount > 0)", "The planned amount must be positive.")
    _valid_paid = models.Constraint("CHECK(paid_amount BETWEEN 0 AND amount)",
                                    "Paid in Plan must be between zero and the planned amount.")

    @api.depends("amount", "paid_amount")
    def _compute_remaining_amount(self):
        for plan in self:
            plan.remaining_amount = plan.amount - plan.paid_amount

    @api.depends("amount", "allocation_ids.amount")
    def _compute_unallocated_amount(self):
        for plan in self:
            plan.unallocated_amount = plan.amount - sum(plan.allocation_ids.mapped("amount"))

    @api.constrains("amount", "employee_id", "company_id", "allocation_ids")
    def _check_allocations(self):
        for plan in self:
            allocations = plan.allocation_ids
            if plan.currency_id.compare_amounts(sum(allocations.mapped("amount")), plan.amount) > 0:
                raise ValidationError(_("Project allocations exceed the planned amount."))
            if plan.employee_id and any(row.employee_id != plan.employee_id for row in allocations):
                raise ValidationError(_("Use the employee on this plan for every allocation, or leave the plan employee blank."))
            for row in allocations:
                if (row.employee_id.company_id != plan.company_id
                        or (row.project_id.company_id and row.project_id.company_id != plan.company_id)):
                    raise ValidationError(_("The employee and project must belong to the plan company or use a shared project."))

    def write(self, vals):
        if "company_id" in vals and any(plan.company_id.id != vals["company_id"] for plan in self):
            raise ValidationError(_("The company of an existing plan cannot be changed."))
        return super().write(vals)


class EmployeeCostAllocation(models.Model):
    _name = "sa.employee.cost.allocation"
    _description = "Employee Cost Allocated to Project"
    _rec_name = "project_id"
    _check_company_auto = True

    plan_id = fields.Many2one("sa.employee.cost.plan", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="plan_id.company_id", store=True, index=True)
    currency_id = fields.Many2one(related="company_id.currency_id", store=True)
    due_date = fields.Date(related="plan_id.due_date", store=True)
    cost_type = fields.Selection(related="plan_id.cost_type", store=True)
    employee_id = fields.Many2one("hr.employee", required=True, check_company=True, ondelete="restrict")
    project_id = fields.Many2one("project.project", required=True, check_company=True, ondelete="restrict")
    amount = fields.Monetary("Allocated Cost", required=True)

    _positive_amount = models.Constraint("CHECK(amount > 0)", "The allocated amount must be positive.")

    @api.constrains("amount", "plan_id", "project_id", "employee_id")
    def _check_plan_limit(self):
        plans = self.mapped("plan_id")
        # Touch the parent so concurrent allocation edits for one budget serialize.
        for plan in plans.sorted("id"):
            self.env.cr.execute("UPDATE sa_employee_cost_plan SET write_date = write_date WHERE id = %s", [plan.id])
        plans.invalidate_recordset(["allocation_ids"])
        plans._check_allocations()
