from datetime import date

from odoo import Command
from odoo.tests.common import TransactionCase, new_test_user


class TestWorkdayShares(TransactionCase):
    def test_roster_attendance_and_workday_allocation(self):
        company = self.env.company
        day = date(2025, 1, 6)
        employees = self.env["hr.employee"].create([
            {"name": name, "company_id": company.id} for name in ("Crew A", "Crew B")
        ])
        projects = self.env["project.project"].create([
            {"name": name, "company_id": company.id} for name in ("Site A", "Site B")
        ])
        crews = self.env["sa.site.crew"].create([
            {"project_id": project.id, "company_id": company.id, "supervisor_id": self.env.uid,
             "employee_ids": [Command.set(employees.ids)]} for project in projects
        ])
        plan = self.env["sa.employee.cost.plan"].create({
            "name": "January cover", "cost_type": "insurance", "due_date": day, "amount": 12000,
            "allocation_method": "workdays", "covered_ids": [Command.set(employees.ids)],
            "period_start": date(2025, 1, 1), "period_end": date(2025, 1, 31), "expected_days": 20,
        })
        sheets = self.env["sa.site.day"].create([
            {"crew_id": crew.id, "work_date": day} for crew in crews
        ])
        self.assertEqual(plan.unallocated_amount, 12000)
        for sheet, shift in zip(sheets, ("am", "pm")):
            self.assertEqual(set(sheet.line_ids.employee_id.ids), set(employees.ids))
            row = sheet.line_ids.filtered(lambda line: line.employee_id == employees[0])
            row.write({"worked": True, "shift": shift})
        self.assertEqual(sorted(plan.project_share_ids.mapped("amount")), [150, 150])
        self.assertEqual(plan.unallocated_amount, 11700)
        self.assertEqual(plan.remaining_amount, 12000)
        sheets[1].line_ids.write({"worked": False})
        self.assertEqual(plan.unallocated_amount, 11850)

    def test_picker_and_attendance_as_operational_users(self):
        company = self.env.company
        planner = new_test_user(
            self.env, login="crew_picker_planner",
            groups="base.group_user,project.group_project_user,sa_employee_costs.group_crew_engineering",
        )
        supervisor = new_test_user(
            self.env, login="crew_picker_supervisor",
            groups="base.group_user,project.group_project_user,sa_employee_costs.group_site_supervisor",
        )
        project = self.env["project.project"].create({
            "name": "Public directory crew", "company_id": company.id, "privacy_visibility": "employees",
        })
        employees = self.env["hr.employee"].create([
            {"name": name, "company_id": company.id} for name in ("Picker A", "Picker B", "Picker C")
        ])
        directory = self.env["hr.employee.public"].with_user(planner)
        listed = directory.search_read([("id", "in", employees.ids)], ["name", "department_id"])
        self.assertEqual({row["id"] for row in listed}, set(employees.ids))
        crew = self.env["sa.site.crew"].with_user(planner).create({
            "project_id": project.id, "supervisor_id": supervisor.id,
            "public_employee_ids": [Command.set(employees[:2].ids)],
        })
        self.assertEqual(set(crew.sudo().employee_ids.ids), set(employees[:2].ids))
        crew.write({"public_employee_ids": [Command.unlink(employees[0].id), Command.link(employees[2].id)]})
        self.assertEqual(set(crew.sudo().employee_ids.ids), set(employees[1:].ids))
        day_model = self.env["sa.site.day"].with_user(supervisor)
        draft = day_model.new({"crew_id": crew.id})
        draft._onchange_crew()
        self.assertEqual(set(draft.line_ids.public_employee_id.ids), set(employees[1:].ids))
        day = day_model.create({
            "crew_id": crew.id, "work_date": date(2025, 1, 6),
            "line_ids": [Command.create({"public_employee_id": employees[1].id, "worked": True})],
        })
        self.assertEqual(set(day.line_ids.public_employee_id.ids), set(employees[1:].ids))
        self.assertEqual(day.line_ids.filtered("worked").public_employee_id.id, employees[1].id)
