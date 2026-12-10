"""Run in the Odoo shell for the local contract_demo database."""
from odoo import Command
from odoo.tools.safe_eval import safe_eval


def set_engineering_queue(env):
    if env.cr.dbname != 'contract_demo':
        raise ValueError('Open the contract_demo database before running this script.')
    user = env['res.users'].search([('login', '=', 'engineering')]).ensure_one()
    ctx = dict(user.with_user(user).context_get(), lang='en_US')
    leads = env['crm.lead'].with_user(user).with_context(ctx)
    company = env['res.company'].search([('name', '=', 'Riyadh Contracting Demo')]).ensure_one()
    if company not in user.company_ids:
        raise ValueError('Engineering does not have access to the demo company.')
    leads = leads.with_company(company)
    # Read through Engineering's own access rules and identify the exact demo stage.
    site = leads.search([('type', '=', 'opportunity'), ('company_id', 'in', [False, company.id]),
                         ('name', 'ilike', 'Riyadh Office Fit-Out')])
    stages = site.stage_id.filtered(lambda s: s.name.strip().casefold() == 'engineering review')
    if len(stages) != 1:
        raise ValueError('Engineering cannot see a unique Engineering Review stage on the Riyadh opportunity. No settings saved.')
    stage = stages.ensure_one()
    root = env.ref('crm.crm_menu_root')
    menu = root
    if not menu.action:
        menu = env.ref('crm.menu_crm_opportunities', raise_if_not_found=False)
        if not menu or not menu.action:
            menu = env['ir.ui.menu'].with_context(lang='en_US').search([
                ('id', 'child_of', root.id), ('name', 'in', ['My Pipeline', 'Pipeline']),
                ('action', '!=', False)]).ensure_one()
    entry = menu.action
    actions = env['ir.actions.act_window']
    if entry._name == 'ir.actions.server':
        result = entry.with_user(user).with_context(ctx).with_company(company).run()
        if not isinstance(result, dict) or result.get('type') != 'ir.actions.act_window':
            raise ValueError('The CRM menu did not return a window action. No settings saved.')
        action = actions.browse(result.get('id')).exists()
        domain = result.get('domain', action.domain if action else [])
    elif entry._name == 'ir.actions.act_window':
        action, domain = entry, entry.domain
    else:
        raise ValueError('Unexpected CRM menu action: %s' % entry._name)
    if not action or action.res_model != 'crm.lead':
        raise ValueError('Could not identify the CRM landing action. No settings saved.')
    if isinstance(domain, str):
        domain = safe_eval(domain, {'uid': user.id, 'user': leads.env.user, 'context': dict(leads.env.context),
                                    'allowed_company_ids': [company.id]})
    queue = [('type', '=', 'opportunity'), ('stage_id', '=', stage.id)]
    matches = leads.search(list(domain or []) + queue + [('id', 'in', site.ids)])
    if not matches:
        raise ValueError('The CRM landing action excludes the Riyadh request. No settings saved. Action: %s, domain: %s' % (action.id, domain))
    filters = env['ir.filters'].with_user(user)
    name = 'Waiting for Engineering Review'
    scoped = filters.search([('model_id', '=', 'crm.lead'), ('action_id', '=', action.id),
                             ('user_ids', 'in', user.ids), ('embedded_action_id', '=', False)])
    personal = scoped.filtered(lambda f: f.user_ids.ids == user.ids)
    saved = personal.filtered(lambda f: f.name == name)
    if len(saved) > 1:
        raise ValueError('Multiple Engineering Review favorites found. No settings saved.')
    previous = (personal - saved).filtered('is_default')
    previous.write({'is_default': False})
    vals = {'name': name, 'model_id': 'crm.lead', 'action_id': action.id, 'domain': repr(queue),
            'context': '{}', 'is_default': True, 'user_ids': [Command.set(user.ids)]}
    if saved:
        saved.write(vals)
    else:
        saved = filters.create(vals)
    if not saved.is_default or saved.user_ids.ids != user.ids:
        raise ValueError('Engineering default could not be verified. No settings saved.')
    env.cr.commit()
    print('READY - Engineering CRM default saved.')
    for row in matches:
        print('Visible in Engineering Review:', row.name)


set_engineering_queue(env)
