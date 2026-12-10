{
    "name": "Saudi Employee Costs",
    "summary": "Track employer-funded insurance, Iqama fees and other costs by employee",
    "version": "20.0.1.3.2",
    "category": "Human Resources",
    "license": "LGPL-3",
    "depends": ["account", "hr", "project"],
    "data": [
        "security/employee_cost_access.xml",
        "security/site_work_access.xml",
        "views/employee_cost_views.xml",
        "views/company_cost_summary.xml",
        "views/cost_plan_views.xml",
        "views/site_work.xml",
    ],
    "application": True,
    "installable": True,
}
