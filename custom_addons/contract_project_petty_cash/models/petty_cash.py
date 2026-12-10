from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class ProjectCashBox(models.Model):
    _name = 'contract.project.cash.box'
    _description = 'Dedicated project cash journal'
    _rec_name = 'project_id'

    project_id = fields.Many2one('project.project', required=True, ondelete='restrict')
    journal_id = fields.Many2one('account.journal', required=True, ondelete='restrict')
    _unique_project = models.Constraint('UNIQUE(project_id)', 'The project already has a cash journal.')
    _unique_journal = models.Constraint('UNIQUE(journal_id)', 'This cash journal already belongs to a project.')


class Project(models.Model):
    _inherit = 'project.project'

    def action_contract_petty_cash(self):
        self.ensure_one()
        self.check_access('read')
        if not self.env.user.has_group('account.group_account_manager'):
            raise AccessError(_('Accounting Administrator access is required to assign petty cash.'))
        if self.company_id != self.env.company:
            raise UserError(_('Set the project company and switch to that company before funding it.'))
        if self.is_template or not self.active:
            raise UserError(_('Choose an active project.'))
        # Bind the dialog to a saved request so a repeated click refers to the same transfer.
        journal_model = self.env['account.journal']
        box = self.env['contract.project.cash.box'].sudo().search([('project_id', '=', self.id)], limit=1)
        cash = journal_model.browse(box.journal_id.id)
        if not cash:
            cash = journal_model.search([
                ('company_id', '=', self.company_id.id), ('type', '=', 'cash'),
                ('name', '=', '%s – Petty Cash' % self.name),
            ], limit=1)
        banks = journal_model.search([('company_id', '=', self.company_id.id), ('type', '=', 'bank')], limit=2)
        wizard = self.env['contract.project.cash.wizard'].create({
            'project_id': self.id, 'cash_id': cash.id,
            'bank_id': banks.id if len(banks) == 1 else False,
        })
        return {
            'name': _('Project Petty Cash'), 'type': 'ir.actions.act_window',
            'res_model': wizard._name, 'res_id': wizard.id, 'view_mode': 'form', 'target': 'new',
        }


class ProjectCashWizard(models.TransientModel):
    _name = 'contract.project.cash.wizard'
    _description = 'Assign project petty cash'

    project_id = fields.Many2one('project.project', required=True, readonly=True)
    company_id = fields.Many2one(related='project_id.company_id')
    currency_id = fields.Many2one(related='company_id.currency_id')
    bank_id = fields.Many2one('account.journal', string='From bank')
    cash_id = fields.Many2one('account.journal', string='Project cash journal')
    amount = fields.Monetary(string='Amount to transfer')
    bank_balance = fields.Monetary(compute='_compute_balances', string='Bank balance')
    cash_balance = fields.Monetary(compute='_compute_balances', string='Project cash balance')
    is_assigned = fields.Boolean(compute='_compute_assigned')
    posted = fields.Boolean(readonly=True)

    @api.depends('project_id')
    def _compute_assigned(self):
        for wiz in self:
            wiz.is_assigned = bool(self.env['contract.project.cash.box'].sudo().search_count([
                ('project_id', '=', wiz.project_id.id),
            ])) if wiz.project_id else False

    def _balance(self, journal):
        if not journal.default_account_id:
            return 0.0
        rows = self.env['account.move.line']._read_group([
            ('company_id', '=', journal.company_id.id),
            ('parent_state', '=', 'posted'),
            ('account_id', '=', journal.default_account_id.id),
        ], [], ['balance:sum'])
        return (rows[0][0] or 0.0) if rows else 0.0

    @api.depends('bank_id', 'cash_id')
    def _compute_balances(self):
        for wiz in self:
            wiz.bank_balance = wiz._balance(wiz.bank_id)
            wiz.cash_balance = wiz._balance(wiz.cash_id)

    def _check_journal(self, journal, kind):
        journal.check_access('read')
        if not journal.active or journal.company_id != self.company_id or journal.type != kind:
            raise UserError(_('Select an active journal of the correct type in the project company.'))
        if journal.currency_id and journal.currency_id != self.currency_id:
            raise UserError(_('Use journals in the company currency.'))
        if not journal.default_account_id:
            raise UserError(_('Set a default liquidity account on the journal first.'))

    def _cash_journal(self):
        boxes = self.env['contract.project.cash.box'].sudo()
        box = boxes.search([('project_id', '=', self.project_id.id)], limit=1)
        journals = self.env['account.journal']
        cash = self.cash_id
        if box:
            if cash and cash.id != box.journal_id.id:
                raise UserError(_('This project already has a dedicated cash journal. Reopen Petty Cash.'))
            cash = journals.browse(box.journal_id.id)
        elif not cash:
            cash = journals.create({
                'type': 'cash', 'company_id': self.company_id.id,
                'name': '%s – Petty Cash' % self.project_id.name,
            })
        self._check_journal(cash, 'cash')
        if journals.with_context(active_test=False).search_count([
            ('id', '!=', cash.id), ('company_id', '=', self.company_id.id),
            ('default_account_id', '=', cash.default_account_id.id),
        ]):
            raise UserError(_('The project cash journal needs its own liquidity account.'))
        if not box:
            if boxes.search_count([('journal_id', '=', cash.id)]):
                raise UserError(_('That cash journal belongs to another project.'))
            # The mapping is private. Only bind it after checking accounting and project access.
            boxes.create({'project_id': self.project_id.id, 'journal_id': cash.id})
        return cash

    def action_fund(self):
        self.ensure_one()
        self.check_access('write')
        if not self.env.user.has_group('account.group_account_manager'):
            raise AccessError(_('Accounting Administrator access is required.'))
        self.project_id.check_access('read')
        company = self.company_id
        if company != self.env.company or self.project_id.is_template or not self.project_id.active:
            raise UserError(_('Select an active project in the current company.'))
        # Serialize funding in this company. Under repeatable read, Odoo retries a
        # conflicting transaction with a fresh snapshot of the balance and request.
        self.env.cr.execute('UPDATE res_company SET write_date = write_date WHERE id = %s', [company.id])
        self.invalidate_recordset(['posted'])
        if self.posted:
            return {'type': 'ir.actions.act_window_close'}
        if not self.bank_id:
            raise UserError(_('Choose the company bank journal.'))
        self._check_journal(self.bank_id, 'bank')
        amount = self.currency_id.round(self.amount)
        if amount <= 0:
            raise UserError(_('Enter a positive amount.'))
        if self.currency_id.compare_amounts(amount, self._balance(self.bank_id)) > 0:
            raise UserError(_('The amount exceeds the posted bank balance.'))
        transfer = company.transfer_account_id
        if not transfer or not transfer.active or not transfer.reconcile:
            raise UserError(_('Configure a reconcilable Internal Transfer account in Accounting settings.'))
        cash = self._cash_journal()
        for journal in (self.bank_id, cash):
            if transfer in (journal.default_account_id, journal.suspense_account_id):
                raise UserError(_('The internal transfer account must be separate from liquidity and suspense.'))
        label = _('Petty cash funding – %(project)s (PC/%(number)s)',
                  project=self.project_id.name, number=self.id)
        statements = self.env['account.bank.statement.line']
        counterparts = self.env['account.move.line']
        for journal, signed_amount in ((self.bank_id, -amount), (cash, amount)):
            transaction = statements.create({
                'journal_id': journal.id, 'date': fields.Date.context_today(self),
                'payment_ref': label, 'amount': signed_amount,
            })
            liquidity, suspense, other = transaction.with_context(
                skip_account_move_synchronization=True)._seek_for_lines()
            if len(liquidity) != 1 or len(suspense) != 1 or other or transaction.move_id.state != 'posted':
                raise UserError(_('Odoo could not prepare a standard posted transfer. The transfer was cancelled.'))
            suspense.account_id = transfer
            counterparts |= suspense
        counterparts.reconcile()
        super(ProjectCashWizard, self).write({'posted': True})
        return {'type': 'ir.actions.act_window_close'}

    def write(self, vals):
        if 'posted' in vals or 'project_id' in vals or any(self.mapped('posted')):
            raise UserError(_('Open a new funding request for the project.'))
        return super().write(vals)
