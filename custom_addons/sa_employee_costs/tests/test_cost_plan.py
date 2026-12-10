from odoo import Command, fields
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestEmployeeCostPlan(TransactionCase):
    def test_company_budget_and_optional_project_shares(self):
        company = self.env.company
        employee = self.env["hr.employee"].create({"name": "Plan employee", "company_id": company.id})
        plan = self.env["sa.employee.cost.plan"].create({
            "name": "Annual insurance", "cost_type": "insurance", "due_date": fields.Date.today(),
            "amount": 12000, "paid_amount": 2000, "employee_id": employee.id,
        })
        self.assertEqual(plan.remaining_amount, 10000)
        self.assertEqual(plan.unallocated_amount, 12000)
        projects = self.env["project.project"].create([
            {"name": "Project A", "company_id": company.id},
            {"name": "Project B", "company_id": company.id},
        ])
        plan.write({"allocation_ids": [
            Command.create({"employee_id": employee.id, "project_id": project.id, "amount": amount})
            for project, amount in zip(projects, [5000, 3000])
        ]})
        self.assertEqual(plan.unallocated_amount, 4000)
        self.assertEqual(plan.remaining_amount, 10000)
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            plan.allocation_ids[0].write({"amount": 13000})
        self.assertEqual(sum(plan.allocation_ids.mapped("amount")), 8000)
        plan.paid_amount = 12000
        self.assertEqual(plan.remaining_amount, 0)
