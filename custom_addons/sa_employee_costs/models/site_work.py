from odoo import Command, _, api, fields, models
from odoo.exceptions import ValidationError


class ProjectCrew(models.Model):
    _name = "sa.site.crew"
    _description = "Engineering Project Crew"
    _rec_name = "project_id"
    _check_company_auto = True

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    project_id = fields.Many2one("project.project", required=True, check_company=True, ondelete="restrict")
    supervisor_id = fields.Many2one("res.users", required=True, ondelete="restrict",
                                    domain=[("share", "=", False)])
    employee_ids = fields.Many2many("hr.employee", string="Planned Employees", check_company=True)
    public_employee_ids = fields.Many2many(
        "hr.employee.public", string="Planned Employees", compute="_compute_public_employees",
        inverse="_inverse_public_employees", compute_sudo=False,
    )
    _project_unique = models.Constraint("UNIQUE(company_id, project_id)", "This project already has a crew.")

    def _visible_roster(self):
        self.ensure_one()
        # The relation stores HR employee IDs. Only public profiles visible to the caller reach the form.
        member_ids = self.sudo().with_context(active_test=False).employee_ids.ids
        return self.env["hr.employee.public"].search([
            ("id", "in", member_ids), ("company_id", "=", self.company_id.id),
        ])

    @api.depends("employee_ids", "company_id")
    @api.depends_context("uid", "company", "active_test")
    def _compute_public_employees(self):
        for crew in self:
            crew.public_employee_ids = crew._visible_roster()

    def _inverse_public_employees(self):
        for crew in self:
            selected = set(crew.public_employee_ids.ids)
            allowed = self.env["hr.employee.public"].search([
                ("id", "in", list(selected)), ("company_id", "=", crew.company_id.id),
            ])
            if selected != set(allowed.ids):
                raise ValidationError(_("Choose employees listed for this company in the public directory."))
            previous = set(crew._visible_roster().ids)
            changes = [Command.unlink(emp) for emp in sorted(previous - selected)]
            changes += [Command.link(emp) for emp in sorted(selected - previous)]
            if changes:
                # The caller saved this crew. Update only membership links for validated public IDs.
                crew.sudo().write({"employee_ids": changes})

    def write(self, vals):
        if any(key in vals for key in ("company_id", "project_id")):
            for crew in self:
                if any(vals[k] != crew[k].id for k in ("company_id", "project_id") if k in vals):
                    raise ValidationError(_("Create a separate crew for a different project or company."))
        return super().write(vals)


class SiteDay(models.Model):
    _name = "sa.site.day"
    _description = "Site Attendance"
    _rec_name = "crew_id"
    _order = "work_date desc, id desc"
    _check_company_auto = True

    crew_id = fields.Many2one("sa.site.crew", string="Project", required=True, ondelete="restrict")
    company_id = fields.Many2one(related="crew_id.company_id", store=True, index=True)
    work_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    line_ids = fields.One2many("sa.site.day.line", "day_id", string="Attendance", copy=False)
    _one_day = models.Constraint("UNIQUE(crew_id, work_date)", "Attendance already exists for this project and date.")

    @api.onchange("crew_id")
    def _onchange_crew(self):
        self.line_ids = [Command.clear()] + [
            Command.create({"employee_id": employee.id}) for employee in self.crew_id.public_employee_ids
        ]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records.action_refresh_crew()
        return records

    def action_refresh_crew(self):
        for day in self:
            missing = day.crew_id.public_employee_ids - day.line_ids.public_employee_id
            if missing:
                day.write({"line_ids": [Command.create({"employee_id": emp.id}) for emp in missing]})
        return True

    @api.constrains("work_date")
    def _check_date(self):
        for day in self:
            if day.work_date > fields.Date.context_today(day):
                raise ValidationError(_("Record actual attendance for today or an earlier date."))

    def write(self, vals):
        for day in self:
            if ("work_date" in vals and fields.Date.to_date(vals["work_date"]) != day.work_date
                    or "crew_id" in vals and vals["crew_id"] != day.crew_id.id):
                raise ValidationError(_("The project and date are fixed once daily attendance is saved."))
        return super().write(vals)


class SiteDayLine(models.Model):
    _name = "sa.site.day.line"
    _description = "Employee Site Attendance"
    _rec_name = "public_employee_id"

    day_id = fields.Many2one("sa.site.day", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="day_id.company_id", store=True)
    work_date = fields.Date(related="day_id.work_date", store=True, index=True)
    employee_id = fields.Many2one("hr.employee", required=True, ondelete="restrict", index=True)
    public_employee_id = fields.Many2one(
        "hr.employee.public", string="Employee", compute="_compute_public_employee",
    )
    worked = fields.Boolean("Worked", default=False)
    shift = fields.Selection([("full", "Full day"), ("am", "Morning half"), ("pm", "Afternoon half")],
                             required=True, default="full")

    _employee_once = models.Constraint("UNIQUE(day_id, employee_id)", "This employee is already on the sheet.")
    _unique_am = models.UniqueIndex(
        "(employee_id, work_date) WHERE worked AND shift IN ('full', 'am')",
        "This employee already worked the morning on that date.")
    _unique_pm = models.UniqueIndex(
        "(employee_id, work_date) WHERE worked AND shift IN ('full', 'pm')",
        "This employee already worked the afternoon on that date.")

    @api.depends("employee_id")
    def _compute_public_employee(self):
        for row in self:
            row.public_employee_id = row.employee_id.id

    @api.model
    def _attendance_values(self, vals):
        if "public_employee_id" not in vals:
            return vals
        vals = dict(vals)
        profile_id = vals.pop("public_employee_id")
        if "employee_id" in vals and vals["employee_id"] != profile_id:
            raise ValidationError(_("The selected employee and public profile must match."))
        vals["employee_id"] = profile_id
        return vals

    @api.constrains("day_id", "employee_id")
    def _check_roster(self):
        for row in self:
            if row.public_employee_id not in row.day_id.crew_id.public_employee_ids:
                raise ValidationError(_("Engineering must assign this employee to the project first."))

    def write(self, vals):
        vals = self._attendance_values(vals)
        if any(k in vals for k in ("day_id", "employee_id")):
            for row in self:
                if any(vals[k] != row[k].id for k in ("day_id", "employee_id") if k in vals):
                    raise ValidationError(_("Attendance rows cannot be moved to another employee or day."))
        result = super().write(vals)
        self.env["sa.employee.cost.plan"]._invalidate_workday_costs()
        return result

    @api.model_create_multi
    def create(self, vals_list):
        result = super().create([self._attendance_values(vals) for vals in vals_list])
        self.env["sa.employee.cost.plan"]._invalidate_workday_costs()
        return result
