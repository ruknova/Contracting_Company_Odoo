# Odoo Contracting Company Demo

Developer and functional handover for the contracting demo. This repository contains two custom Odoo addons and a CRM maintenance script. The full local demonstration also depends on standard Community/Enterprise applications and database configuration that is **not included in Git**.

Evidence was inspected on **10 December 2026**: the published source, the local Odoo 20.0 checkouts, and configuration in the authorized local database through read-only queries. No business transactions, application initialization, or maintenance scripts were executed for this documentation. Examples below are fictional. Do not place live employee, customer, payroll, banking, credential, signing-key or certificate details in this repository.

## What is implemented, and where

| Evidence class | Meaning in this README | Reproduction |
| --- | --- | --- |
| **Custom code** | Behavior in the linked files in this repository | Install the relevant addon on the compatible Odoo build |
| **Standard Odoo** | Behavior inspected in the external Odoo source; often dependent on configuration | Install/configure the required applications and verify the transaction |
| **Database configuration** | Stages, activities, Studio fields/actions, users and settings observed locally | Authorized matching database/filestore restore, or deliberate reconstruction |
| **Manual** | A person performs the handoff/action; no automatic transition is established | Agree responsibility and record evidence in the relevant Odoo record |
| **Unverified / requirement** | Evidence does not establish the proposed business rule or a completed operational test | Perform the stated acceptance check before promising the behavior |

The repository's code map is:

| Path | Responsibility |
| --- | --- |
| [Petty cash manifest](custom_addons/contract_project_petty_cash/__manifest__.py) | Version `20.0.1.0.1`; dependencies `project`, `account` |
| [Petty cash models](custom_addons/contract_project_petty_cash/models/petty_cash.py) | Project cash-journal mapping and bank-to-cash funding |
| [Petty cash views](custom_addons/contract_project_petty_cash/views/petty_cash.xml), [access](custom_addons/contract_project_petty_cash/security/ir.access.csv) | Project **Petty Cash** entry points and accounting authorization |
| [Employee costs manifest](custom_addons/sa_employee_costs/__manifest__.py) | Version `20.0.1.3.2`; dependencies `account`, `hr`, `project` |
| [Bill-line costs](custom_addons/sa_employee_costs/models/employee_cost.py), [company summary](custom_addons/sa_employee_costs/models/company_cost_summary.py) | Employee-tagged bill/credit costs and company bill totals |
| [Cost plans](custom_addons/sa_employee_costs/models/cost_plan.py), [site attendance](custom_addons/sa_employee_costs/models/site_work.py), [workday shares](custom_addons/sa_employee_costs/models/workday_cost.py) | Planned costs, crews, attendance and calculated project shares |
| [Employee-cost access](custom_addons/sa_employee_costs/security/employee_cost_access.xml), [site access](custom_addons/sa_employee_costs/security/site_work_access.xml) | Explicit grants and company/assignment restrictions |
| [CRM queue script](set_engineering_crm_queue.py) | Engineering's personal default CRM favorite; an explicit database-writing maintenance operation |

The manifests load security and views, not demo business records. Neither addon implements the sales/pricing process, a 30% waste rule, customer-payment routing, payroll, GOSI API access or ZATCA submission.

## Departments, roles and handoffs

The local **Employees → Departments** records include Sales Department, Pricing & Estimation, Engineering Department, Projects & Site Operations, Stock & Warehouse, Purchasing & Suppliers, Finance & Accounting, HR & Payroll, and Administration. A department record is not an Odoo permission grant. **Engineering Crew Planner** and **Site Attendance Supervisor** are custom Odoo roles. Management below is a business approval function; a dedicated Management department or mandatory approval chain is not established by the evidence.

Responsibilities below describe the intended operating handoff. Where a policy or permission has not been proven, the last column states the required check rather than inventing an approval.

| Department or role | Responsibility | Input received | Odoo action or record | Output produced | Next owner | Access or approval needed |
| --- | --- | --- | --- | --- | --- | --- |
| Sales / New Projects — Sales Department | Capture scope; coordinate customer decisions | Enquiry and drawings | **CRM → Sales → My Pipeline** opportunity; **Project Request** tab; move to **Pricing Requested.** | Opportunity plus Pricing To-Do activity | Pricing & Estimation | CRM access; stage rule creates an activity, not a Salesperson reassignment |
| Pricing / Estimation — department | Prepare quantities and cost estimate | Opportunity work items, labour/equipment assumptions and attachments | Studio estimate fields; move to **Engineering Review** | Revised estimate plus Engineering To-Do activity | Engineering | Database field visibility/user rights; commercial approval authority is **Unverified** |
| Engineering — department | Review technical feasibility, quantities and scope | Estimate and drawings | **CRM → Sales → My Pipeline**, **Waiting for Engineering Review** favorite | Review notes and accepted/revised technical pack | Pricing for revision, or Sales for quotation | CRM access plus database routing; no coded accept/reject approval state |
| Engineering Crew Planner — Odoo role | Assign project roster and supervisor | Released project and employee directory | **Employee Costs → Engineering Crews** | Project crew | Site supervisor | Custom crew role plus normal project/public employee-directory access |
| Projects / Execution — Projects & Site Operations department | Organize delivery and monitor work | Confirmed scope, project, site and release decision | **Project → Projects**, project tasks; site attendance | Progress, material needs and confirmed attendance | Stock, Purchasing, Finance, HR | Project rights; payment-based release policy is **Unverified** |
| Site Attendance Supervisor — Odoo role | Record actual full/half days | Assigned crew and worked date | **Employee Costs → Daily Site Attendance** | Worked-day inputs for project cost shares | Finance / HR cost planners | Assigned-crew restriction; no direct role assignments observed locally: provision/test before use |
| Stock / Warehouse — department | Receive, store and issue material | Approved operational request and receipts | **Inventory → Operations → Transfers → Internal**, **Validate** | Completed stock transfer to/from the project site | Execution and Finance | Inventory rights; site location alone does not generate project analytic cost |
| Purchasing — Purchasing & Suppliers department | Source supplies and hired equipment | Quantities/specification and supplier terms | **Purchase → Orders → Requests for Quotation**; **Confirm Order** | Purchase order, receipt requirement, eligible draft bill | Warehouse and Finance | Purchase rights; local double validation is `one_step`, so no second approval is configured |
| Finance & Accounting — department | Invoice, collect, post, pay, reconcile and review costs/VAT | Sales orders, supplier bills, payroll entries and bank evidence | Customer invoices, vendor bills, journal entries, **Pay**, bank reconciliation, custom cost reports | Posted accounts and verified settlement status | Sales/Execution, suppliers, HR, Management | Accounting roles; project funding explicitly requires `account.group_account_manager` |
| HR & Payroll — department | Maintain authorized employee/contract data, compute payroll and review employer costs | Employee agreements, attendance and payroll inputs | **Payroll → Payslips → Payslips**, **Compute**, **Validate**; **Employee Costs** | Validated payslips and, when configured, draft accounting entries/payment export | Finance | Payroll officer rights for validation; custom site attendance is not automatically payroll input |
| Management / Administration — business function | Resolve commercial exceptions, budgets and release policy | Estimate, quote, cash/cost reports and exceptions | Record decision in the relevant opportunity/order/project chatter | Documented decision and responsible owner | Relevant department | **Unverified:** no mandatory quote, budget or petty-cash manager-approval workflow is supplied |

Observed database assignments give Sales **User: Own Documents Only**, Pricing/Engineering **User: All Documents**, and Finance broad Accounting/Project/HR/Payroll/Inventory/Purchase administrator access. HR has **Officer: Manage all employees** and Payroll administrator access. These are existing demo assignments, not a separation-of-duties design or grants made by the custom manifests.

Verify actual memberships at **Settings → Users & Companies → Users → Access Rights**. One direct Engineering Crew Planner assignment was observed; none for Site Attendance Supervisor. Direct assignment counts do not prove every effective/inherited permission. Test each role with a separate non-administrator user.

## Follow one fictional job

Use **Demo Workshop Fit-Out** as a disposable demonstration: two fictional sites, Crew A/Crew B, and invented supplier/customer records. Do not reuse private records for acceptance tests. The following is a verified mechanism map and a proposed operating walkthrough, not a claim that the whole process has already passed an end-to-end test.

### 1. Opportunity, pricing and engineering review

| Trigger / responsible role | Odoo screen and document | Status change and action | Next owner / expected result |
| --- | --- | --- | --- |
| New enquiry / Sales | **CRM → Sales → My Pipeline**, opportunity; Studio **Project Request** tab | Enter scope and attach drawings; prepare Work Items, Labor Estimate and Equipment Estimate | Sales has one traceable opportunity; required-content enforcement is **Unverified** |
| Ready for estimation / Sales | Same opportunity | Manually set **Pricing Requested.** (the period is part of the actual label) | Database rule **Send estimate request to Pricing** creates a Pricing To-Do due in one day |
| Estimate prepared / Pricing | Opportunity estimate fields and chatter | Manually set **Engineering Review** | Database rule **Send estimate to Engineering for review** creates an Engineering To-Do due in one day |
| Review needs correction / Engineering | Opportunity, attached revision and activity/chatter | Manually return to **Pricing Requested.** and describe the correction | Pricing revises; re-entering the stage can trigger its activity rule again; verify duplicates before repeated use |
| Technical pack accepted / Engineering → Sales | Same opportunity and linked quotation | Record the decision manually; no custom approval state/button is implemented | Sales uses the agreed scope for a quotation; authority and required evidence are **Unverified** |

Both stage rules were found in **Settings → Technical → Automation → Automation Rules**. They create activities; they do **not** change the opportunity's **Salesperson**. Activity assignee, record visibility, sales ownership and default favorite are four separate concepts. Inspect the assignee and due date on the opportunity and the rule's action configuration.

The opportunity stage requirement fields are empty; these rules do not enforce complete estimates, freeze values or constitute approval. Verify activities through **CRM → Sales → My Activities**.

The Engineering user has the active personal default favorite **Waiting for Engineering Review**. Verify it in **CRM → Sales → My Pipeline → Favorites** while signed in as that role. Its domain selects opportunities at Engineering Review; it does not grant access to otherwise invisible records. The [queue script](set_engineering_crm_queue.py) maintains this favorite, not the stage rules.

Drawings and estimate tables are database/Studio content. Verify their fields, calculations and attachment widgets with **Studio** on the opportunity form and **Settings → Technical → Database Structure → Fields**. Git installation alone does not create them.

The inspected Studio calculations are database-only, not custom-addon code:

| Estimate area | Verified fields and calculation | Verification screen |
| --- | --- | --- |
| Work items | **Work Items** (`crm.lead.x_studio_one2many_1`, model `x_crm_lead_line_4d4b0`): **Quantity**, **Unit**, **Kind of Work**, **Work Type**, **Material / Specification**, **Client Drawing**, **Additional Drawings** | Opportunity → **Project Request**, then Studio |
| Labour | **Labor Subtotal (SAR)** = **Number of Workers** × **Days per Worker** × **Daily Cost per Worker (SAR)**; rows identify **Crew / Role** | Work item → **Labor Estimate** |
| Unit and direct cost | **Labor Cost per Unit (SAR)** = sum of labour subtotals / **Quantity**, or zero when quantity is not positive; **Estimated Direct Cost (SAR)** = Quantity × (**Material Cost per Unit (SAR)** + Labor Cost per Unit) | Work item computed fields in Studio / Technical Fields |
| Concrete quantity | For **Concrete slab**, m² × **Slab Thickness (mm)** / 1000, or direct Quantity when Unit is m³ → **Estimated Concrete Volume (m³)** | Work item quantity/unit and Studio computation |
| Paint quantity | For **Painting** in m² with positive inputs: **Estimated Paint (L)** = Quantity × **Number of Coats** / **Paint Coverage (m²/L per coat)** | Work item and Studio computation |
| Shared equipment rate | **Daily Rental Cost (SAR/day)** = **Annual Rental Cost (SAR)** / **Expected Working Days per Year**, or zero for nonpositive days | **CRM → Annual Equipment Rentals** |
| Equipment rows | **Estimated Equipment Cost (SAR)** = **Planned Days** × selected daily rate. **Rental Type = Shared annual rental** uses **Annual Rental Record**; **Project-specific rental** uses **Project Rental Rate (SAR/day)**; other types yield zero in the inspected compute | Opportunity → **Equipment Estimate**, Studio compute |
| Opportunity totals | **Total Estimated Labor Cost (SAR)** sums work-item labour; **Total Estimated Equipment Cost** sums equipment rows; **Total Estimated Direct Cost (SAR)** = sum of work-item direct costs + equipment total | Opportunity totals and Studio computed fields |

These are estimation amounts, not purchase orders, payroll or posted accounts. Do not add the labour total again to the direct total: it is already included in each work item's direct cost. Current Studio-model grants allow all internal users create/read/update and Settings administrators delete, with no domain on those grants. Department-specific estimation restrictions are **not established**; inspect Technical access definitions and test as a non-administrator.

**30% waste allowance — requirement, not a verified calculation.** No 30% multiplier was found in the inspected Studio computed fields or the custom addons. The base (material quantities, material value, or total estimate), eligible lines, units, rounding, applying role and reviewer remain **Unverified**. Have Pricing and Engineering agree these before implementation. For example, *only if the agreed base is a material quantity*, 100 units × 30% = 30 waste units and 130 total units. That example is not a verified demo formula and must not be applied automatically to labour, equipment or the entire quotation. Acceptance check: enter a known material quantity/rate, inspect computed estimate fields and quotation lines, and verify the agreed allowance exactly once.

### 2. Quotation, customer payment and project handover

| Trigger / responsible role | Odoo screen and document | Status change and action | Next owner / expected result |
| --- | --- | --- | --- |
| Reviewed estimate / Sales | **Sales → Orders → Quotations**, quotation linked to the opportunity | Prepare commercial lines; record any required management/customer acceptance manually | Customer / designated approver; mandatory internal quotation approval is **Unverified** |
| Accepted quotation / Sales | Quotation | **Confirm** changes it to a sales order | Project generation is standard and product-configuration-dependent; check the order's Project/Tasks links |
| Agreed advance / Finance | Sales order → **Create Invoice** | Select **Down payment (percentage)** or **Down payment (fixed amount)** → **Create Draft**; on invoice use **Confirm** | Posted customer invoice; an advance invoice is not evidence of money received |
| Customer payment received / Finance | **Accounting → Customers → Invoices** and bank journal | **Pay** records payment; independently verify bank transaction/reconciliation | Check invoice residual and payment status; do not equate button click with bank settlement |
| Final billing due / Finance | Sales order/invoices | Create/review final invoice and treatment of prior down payments; **Confirm**, then payment and bank matching | Settled receivable when the actual entries/reconciliation support it |
| Ready for execution / Sales + Engineering + Projects, with Finance payment evidence | Confirmed order, project and chatter | Manual handover of accepted scope, drawings, estimate and release decision | Execution receives a named owner and delivery pack; the exact commercial release gate is **Unverified** |

**Project creation is not a customer-payment trigger.** Standard `sale_project` invokes service project/task generation on sales-order **Confirm**, according to the service product's **Create on Order** configuration. The inspected database has one active service product configured as **Project & Task** and six as **Nothing**. For Project & Task, an empty **Project Template** is valid (the UI shows **Empty project**): a qualifying order line can create a project, analytic account and task on confirmation. It can also reuse an existing linked project/task. This is not a guarantee for every quotation: verify the chosen product, qualifying order line and resulting **Projects**/**Tasks** links on a disposable order. An explicit product Project field belongs to the separate **Task** mode; its absence in Project & Task mode is not a defect.

**Payment-to-Engineering automation is proposed work, not implemented routing.** Neither addon contains it. No active database automation was found on `account.move`, `account.payment` or `payment.transaction`. Payment does not automatically move an opportunity, create an Engineering activity or release execution in the inspected setup. Inspect **Automation Rules** for those models and trace a disposable invoice/payment to validate any future implementation, including partial payment, reversal and repeat-event handling. Until then, Finance communicates verified payment evidence and the designated owner performs the handoff manually.

The database-only sales-order action **Create Project Site** is also separate from payment and standard project generation. It requires a confirmed sales order, Sales-user or Settings-administrator membership, order write access, the active company, exactly one linked project in the same company, and a same-company warehouse. It creates/reuses an internal stock location and fills the project's **Project Site Location** (`x_studio_project_site_location`). Verify the order button in Studio, its server action at **Settings → Technical → Actions → Server Actions**, and the location on the project/Inventory location form. It does not create the project. The server action also contains demo-specific naming assumptions to review after restore. This action is not in either addon and needs the database configuration.

### 3. Materials, purchasing, equipment and petty cash

| Trigger / responsible role | Odoo screen and document | Status change and action | Next owner / expected result |
| --- | --- | --- | --- |
| Material needed / Execution → Warehouse | Project request/chatter and **Inventory → Operations → Transfers → Internal** | Prepare internal transfer to the intended site location; Warehouse uses **Validate** | Execution receives goods; inspect source/destination, quantities and transfer state |
| Shortage or hired equipment / Purchasing | Purchase RFQ → PO | **Confirm Order**; **Approve Order** only if a configured two-step policy puts it in `to approve` | Warehouse receives supplies; Finance receives billable evidence; local policy is currently one-step |
| Receipt / Warehouse | PO receipt / stock transfer | Check delivered quantities, then **Validate** | Billable quantities depend on product invoicing policy; don't infer a bill from confirmation alone |
| Eligible PO confirmation / database automation | **Automation Rules → Create draft vendor bill on PO confirmation** | Runs only when `invoice_status = 'to invoice'` and there are no linked bills | Draft vendor bill; otherwise Finance uses **Create Bills** when eligible |
| Supplier bill received / Finance | **Accounting → Vendors → Bills**, linked PO/bill lines | Review quantities, taxes, accounts and **Analytic Distribution**; use **Confirm** to post | Payable and expenses/valuation entries according to the accounts/product setup |
| Supplier payment / Finance | Posted bill → **Pay**, then bank journal reconciliation | Record payment and separately match actual bank evidence | Inspect payable residual and reconciled state; no custom payment gateway is supplied |
| Project needs cash float / Accounting Administrator | **Project → Petty Cash** or project's **Petty Cash** button | Set **From bank**, **Amount to transfer**; **Transfer to Project** creates posted bank/cash transactions | Dedicated project cash journal funded; Internal Transfer counterparts reconciled |
| Cash spent / authorized operator and Finance | Appropriate bill/expense or cash transaction and supporting receipt | **Manual / Unverified:** expense-entry and authorization procedure must be agreed | Actual expense and settlement must be accounted for separately from funding |

Project costing has several distinct sources:

- **Purchase/bill costs:** installed standard project-purchase functionality can populate **Analytic Distribution** from a project. Inspect each relevant PO/bill line and the project's analytic account; a line without a project distribution is not automatically a project cost. **Accounting → Configuration → Analytic Accounting → Analytic Plans** has a **Project Plan**, but no analytic applicability rules were found; mandatory project coding is not established.
- **Warehouse issues:** `project_stock_account` is installed, but all inspected operation types have analytic-cost generation disabled (`analytic_costs = false`). Therefore a transfer to a project site currently does **not** establish automatic project analytic cost. Check **Inventory → Configuration → Warehouse Management → Operations Types** and, in developer mode, the `analytic_costs` setting; confirm posted analytic entries for a disposable transfer before claiming this behavior. Agree the valuation/analytic treatment to avoid counting both stocked purchases and issues twice.
- **Hired equipment:** a purchase/service bill can carry the agreed project distribution. No installed rental application or custom rental lifecycle was found; dispatch, hire duration, returns and supplier charging checks are **Unverified** manual procedures.
- **Company-owned equipment:** asset accounting availability does not prove equipment booking, utilization or project allocation of depreciation. Fleet and Maintenance were not installed. Verify **Accounting → Accounting → Assets** and the actual project analytic treatment; agree an equipment register/dispatch owner before claiming a complete workflow.
- **Petty cash:** funding transfers assets between bank and cash. It creates neither an expense nor a project analytic allocation. Review the dedicated cash journal separately; record expenses and supporting documents through an agreed accounting procedure. The Expenses application was not installed. Timesheets and the project-expense integration were also not installed, so do not infer expense/timesheet-to-project automation.
- **Employee costs:** the custom **Costs by Project** report allocates planned employer costs using manual shares or attendance. It does not create analytic journal entries or payroll postings.

### 4. Payroll, bank settlement and Saudi reporting

These are separate operations with separate evidence:

| Trigger / responsible role | Odoo screen and document | Status change and expected result | Next owner / verification |
| --- | --- | --- | --- |
| Payroll inputs ready / HR Payroll | **Payroll → Payslips → Payslips** | **Compute** calculates payslip lines | Payroll officer reviews salary rules, input periods and warnings |
| Calculation accepted / Payroll officer | Payslip | **Validate** changes internal state to `validated` (displayed as **Done**); configured payroll accounting creates a **draft** accounting entry | Finance checks **Journal Entry**, accounts and distribution; this is not posted accounting yet |
| Entry reviewed / Finance | Linked **Journal Entry** | **Post** posts the accounting move | Verify balances and payroll liability; posting is not salary transfer |
| Payment file ready / Payroll + Finance | Payslip → **Pay** | Opens payment-report wizard; **Download** exports the report; **Mark as Paid** updates payroll status/date | Verify the actual bank transfer independently; export/status change is not bank acceptance |
| Salary transaction appears / Finance | Bank journal reconciliation | Match bank evidence to the appropriate payroll liability/payment entries | Verify accounting settlement separately from the payslip label |
| Period VAT review / Finance | **Accounting → Accounting → Closing → Tax Returns** (open the associated tax report), relevant invoices/bills | Review tax mappings and reconcile report totals to posted accounting | Filing approval/submission procedure is **Unverified**; it is separate from payments and e-invoice submission |

Saudi payroll, payroll accounting and reporting modules are installed. Standard payroll accounting can use salary-rule or employee contract/version analytic distributions. It does not automatically consume the custom crew attendance or **Costs by Project** output.

- **GOSI calculations:** Saudi payroll rules exist. Rates, employee eligibility, basis and actual payslip results remain an authorized payroll acceptance check; this README does not certify payroll compliance.
- **GOSI API integration:** separate `l10n_sa_hr_payroll_gosi` was not installed. Do not describe local salary-rule calculation as a live GOSI connection. Check **Apps** and **Payroll settings → GOSI Integration** if that integration is later installed.
- **WPS:** standard Saudi payroll provides **Saudi WPS** export and **WPS Value Date**. A company bank reference exists, but the Ministry establishment code is missing. Verify **Payroll → Configuration → Settings → Saudi Arabia Payroll**, the establishment code/account, and a disposable WPS export. Bank acceptance and live submission remain **Unverified**; never publish the file or banking values.
- **ZATCA:** `l10n_sa_edi` was not installed; no production submission is established. If implemented later, verify **Accounting settings → ZATCA API Modes** and the sales journal's **ZATCA** tab, authorized onboarding and an invoice's EDI response. Mode selection alone does not prove submission/acceptance. Keep all keys/certificates outside Git.
- **Project follow-up automation:** no active automation was found on `project.project` or `project.task`, and neither addon supplies it. Project monitoring is manual unless a specific standard feature/configuration is separately demonstrated. Define trigger, owner, due date and repeat/escalation behavior before implementation.

## Handoff diagrams

Labels distinguish configured automation from manual decisions and unverified requirements. These diagrams describe the inspected mechanisms, not additional permission grants.

### End-to-end workflow

```mermaid
flowchart TD
    S["Sales: opportunity and drawings"] --> P["Manual: Pricing Requested."]
    P --> PA["DB rule: Pricing To-Do"]
    PA --> E["Pricing: prepare estimate"]
    E --> W["30% waste rule: Unverified requirement"]
    W --> ER["Manual: Engineering Review"]
    ER --> EA["DB rule: Engineering To-Do"]
    EA --> D{"Technical revision needed?"}
    D -->|"Yes: manual notes and return"| P
    D -->|"No: manual acceptance"| Q["Sales: quotation"]
    Q --> A{"Customer accepts?"}
    A -->|"Revise"| E
    A -->|"Yes"| SO["Sales: Confirm order"]
    SO --> PR["Verify or prepare project; product setup dependent"]
    SO --> INV["Finance: advance or final invoice; Confirm"]
    INV --> PAY["Finance: Pay and verify bank settlement"]
    PR --> H["Manual handover; release policy Unverified"]
    PAY --> H
    H --> X["Projects: execution and site attendance"]
    X --> ST["Warehouse: Validate material transfers"]
    X --> PO["Purchasing: supplies and hired equipment"]
    PO --> B["Finance: supplier bill, Confirm, Pay, reconcile"]
    X --> PC["Accounting Administrator: fund project cash"]
    PC --> CE["Actual cash expense: separate manual procedure"]
    X --> HR["HR: payroll Compute and Validate"]
    HR --> JP["Finance: Post journal; transfer salaries; match bank"]
    ST --> R["Review project costs and accounting"]
    B --> R
    CE --> R
    JP --> R
    R --> VAT["Finance: Saudi VAT review"]
```

The two inputs to handover illustrate an agreed advance-payment scenario. They do not enforce a payment gate or imply that the project is first created after payment.

### Opportunity to project handover

```mermaid
%%{init: {"sequence": {"actorMargin": 25, "width": 100, "wrap": true}}}%%
sequenceDiagram
    actor Sales
    actor Pricing
    actor Engineering
    participant Odoo
    actor Customer
    actor Finance
    actor Projects
    Sales->>Odoo: Create opportunity and attach drawings
    Sales->>Odoo: Set Pricing Requested.
    Odoo-->>Pricing: DB rule creates To-Do due in one day
    Pricing->>Odoo: Update estimate and set Engineering Review
    Odoo-->>Engineering: DB rule creates To-Do due in one day
    loop Manual review until scope accepted
        Engineering->>Odoo: Record review notes
        opt Revision required
            Engineering->>Odoo: Return to Pricing Requested.
            Odoo-->>Pricing: Pricing activity
            Pricing->>Odoo: Revise and return to Engineering Review
        end
    end
    Engineering-->>Sales: Manual technical handoff
    Sales->>Customer: Quotation
    Customer-->>Sales: Acceptance or revision request
    Sales->>Odoo: Confirm accepted quotation
    Note over Odoo,Projects: Project generation depends on service product setup, verify this order
    Sales->>Projects: Verify or arrange linked project
    Finance->>Odoo: Create Draft advance invoice, then Confirm
    Customer-->>Finance: Payment and bank evidence
    Finance->>Odoo: Pay and separately reconcile bank evidence
    Note over Finance,Engineering: Payment-to-Engineering automation is not implemented
    Finance-->>Sales: Manual payment confirmation
    Sales-->>Engineering: Manual release coordination, policy Unverified
    Engineering-->>Projects: Accepted drawings, scope and execution handover
```

### Supplier bill, authorization and reconciliation

```mermaid
%%{init: {"sequence": {"actorMargin": 25, "width": 100, "wrap": true}}}%%
sequenceDiagram
    actor Purchasing
    actor Warehouse
    actor BusinessOwner
    actor Finance
    participant Odoo
    participant Bank
    Purchasing->>Odoo: Confirm Order
    Note over Purchasing,Odoo: Local purchase approval is one_step
    alt Billable at PO confirmation and no bill exists
        Odoo-->>Finance: DB rule creates draft vendor bill
    else Not eligible for the confirmation rule
        Warehouse->>Odoo: Validate receipt when required for billing
        Finance->>Odoo: Create Bills when eligible or enter supported bill
    end
    opt Business authorization required by agreed policy
        Finance->>BusinessOwner: Manual review request
        BusinessOwner-->>Finance: Decision recorded in chatter, policy Unverified
    end
    Finance->>Odoo: Review bill lines, tax and Analytic Distribution
    Finance->>Odoo: Confirm bill
    Odoo-->>Finance: Posted payable and configured accounting entries
    opt Tagged employer cost
        Odoo-->>Finance: Company Cost Summary reflects posted bill
    end
    Finance->>Odoo: Pay using configured journal
    Note over Finance,Bank: Actual bank execution is separate from recording payment
    Bank-->>Finance: Bank transaction evidence
    Finance->>Odoo: Match and reconcile appropriate entries
    Odoo-->>Finance: Verify residual, payment status and report balance
```

### Actors and use cases

Connections show intended actions, subject to the access rules and unverified policies above. Department membership alone never grants these actions.

```mermaid
flowchart LR
    Sales["Sales department"]
    Pricing["Pricing department"]
    Engineering["Engineering department"]
    Planner["Engineering Crew Planner role"]
    Projects["Projects department"]
    Supervisor["Site Attendance Supervisor role"]
    Stock["Warehouse department"]
    Purchase["Purchasing department"]
    Finance["Finance / Accounting Administrator"]
    HR["HR / Payroll officer"]
    Management["Management business function"]
    subgraph OdooSystem["Odoo Contracting System"]
        UC1(["Capture opportunity and quotation"])
        UC2(["Prepare Studio estimate; waste rule Unverified"])
        UC3(["Review drawings and Engineering queue"])
        UC4(["Assign project crew"])
        UC5(["Maintain projects"])
        UC13(["Record assigned attendance"])
        UC6(["Receive and issue stock"])
        UC7(["Confirm PO; manage supplier documents"])
        UC8(["Post invoices, pay and reconcile"])
        UC9(["Fund project cash"])
        UC10(["Review cost plans and project shares"])
        UC11(["Compute and validate payroll"])
        UC12(["Record manual decisions; policy Unverified"])
    end
    Sales --> UC1
    Pricing --> UC2
    Engineering --> UC3
    Planner --> UC4
    Projects --> UC5
    Supervisor --> UC13
    Stock --> UC6
    Purchase --> UC7
    Finance --> UC8
    Finance --> UC9
    Finance --> UC10
    HR --> UC10
    HR --> UC11
    Management --> UC12
```

## Custom addon: Contract Project Petty Cash

Path: [custom_addons/contract_project_petty_cash/](custom_addons/contract_project_petty_cash/). This is a funding utility, not an expense or approval application.

| Model / entry point | Behavior |
| --- | --- |
| `contract.project.cash.box` | Unique project-to-cash-journal mapping; both project and journal are unique |
| `project.project` extension | **Petty Cash** button opens a saved funding request |
| `contract.project.cash.wizard` | **From bank**, **Project cash journal**, **Amount to transfer**, **Bank balance**, **Project cash balance**, **Transfer to Project** |
| **Project → Petty Cash** | Select an active project and fund its dedicated cash journal |

The [model](custom_addons/contract_project_petty_cash/models/petty_cash.py) explicitly checks `account.group_account_manager` on open and submit, normal project/journal read access, the current company, an active non-template project, and valid active company-currency bank/cash journals. The cash liquidity account must not be shared by another journal. A positive rounded transfer must fit the bank's **posted ledger liquidity balance**; that is not an independently verified bank statement balance. The company **Internal Transfer** account must be active/reconcilable and distinct from liquidity/suspense accounts.

The module creates/reuses the dedicated cash journal, creates equal/opposite `account.bank.statement.line` transactions, checks that their generated moves are posted, replaces the suspense counterparts with Internal Transfer, and reconciles those counterparts. It serializes requests by company and prevents the same request being funded twice. A new request intentionally permits another transfer. The [access file](custom_addons/contract_project_petty_cash/security/ir.access.csv) grants wizard access to Accounting Administrators; the private mapping is manipulated through controlled code, not a general cashier permission.

**Practical check on a disposable database:** an authorized accountant funds a fictional project's cash journal by 100 within the posted bank balance. Expect one bound journal, bank down 100/cash up 100, equal/opposite posted transactions and reconciled Internal Transfer counterparts. Reopen the project and verify the journal is retained. Verify rejection for an unauthorized user and an amount exceeding available posted balance. Then separately inspect expense recording and bank-statement matching; neither is performed by this funding action. There are no automated tests in this addon.

## Custom addon: Saudi Employee Costs

Path: [custom_addons/sa_employee_costs/](custom_addons/sa_employee_costs/). This addon reports employer-funded Insurance, Iqama and Other expense costs and plans their project allocation. It is not a payroll engine.

| Model / menu | Purpose and accounting meaning |
| --- | --- |
| `account.move.line` extension; **Vendor Bills** | Adds **Cost Employee** and **Employee Cost Type** to vendor bill/credit product lines. Employee is optional for company-wide tagged costs; an employee requires a cost type |
| `sa.employee.cost`; **Employee Costs → Cost Register** | Signed employee-tagged bill/credit line costs from draft and posted bills. **Posted Bills** is an optional filter, not automatically applied |
| `sa.employee.cost.bill.summary`; **Company Cost Summary** | Posted tagged bill/credit costs; **Billed Cost** is the tagged line amount, **Outstanding Balance** is current payable residual including applicable taxes |
| `sa.employee.cost.plan`; **Company Cost Plan** | **Planned Amount**, manually entered **Paid in Plan**, **Still to Pay**, **Company Overhead** |
| `sa.employee.cost.allocation` | Positive manual employee/project shares, bounded by the plan; company/employee consistency checks |
| `sa.site.crew`; **Engineering Crews** | One crew per company/project; supervisor and **Planned Employees** selected through the public employee directory |
| `sa.site.day`, `sa.site.day.line`; **Daily Site Attendance** | One sheet per crew/date, **Worked**, **Shift**: **Full day**, **Morning half**, **Afternoon half**; overlapping shifts are prevented |
| `sa.cost.project.share`; **Costs by Project** | SQL report combining manual allocations and calculated workday shares; no journal entries are posted |

See the [bill views](custom_addons/sa_employee_costs/views/employee_cost_views.xml), [company summary views](custom_addons/sa_employee_costs/views/company_cost_summary.xml), [plan views](custom_addons/sa_employee_costs/views/cost_plan_views.xml) and [site views](custom_addons/sa_employee_costs/views/site_work.xml) for exact UI labels.

Mixed-category bills or bills with unrelated charges show their outstanding balance once under **Mixed bills – unallocated balance**. This avoids presenting the whole payable as independently outstanding in every cost category; it does not allocate a payment to each category.

**Paid in Plan does not post a payment** and does not synchronize with bill settlement. Plans have no approval state. With **Allocation Method = Confirmed workdays**, choose **Covered Employees**, **Coverage From**, **Coverage Through**, and **Working Days per Employee**. Clear the single employee/manual allocation lines when switching to this method. The model default is Manual; the **Company Cost Plan** UI action defaults new plans to Confirmed workdays.

The [workday calculation](custom_addons/sa_employee_costs/models/workday_cost.py) uses:

```text
employee budget = planned amount / number of covered employees
raw project share = employee budget * employee's confirmed days on that project
                    / max(expected working days, employee's confirmed days across projects)
full day = 1; morning or afternoon half = 0.5
```

Only matching company/coverage dates contribute. Cumulative currency rounding determines reported amounts; the remaining amount is **Company Overhead**. Attendance takes effect when recorded; there is no separate attendance submit/approve state. **Add Newly Assigned Employees** adds missing roster members. Existing sheet project/date are fixed and future attendance is rejected.

Permissions are defined in [employee-cost access](custom_addons/sa_employee_costs/security/employee_cost_access.xml) and [site access](custom_addons/sa_employee_costs/security/site_work_access.xml):

- HR user (`hr.group_hr_user`), Billing (`account.group_account_invoice`) and Accounting user (`account.group_account_user`) can read employee-cost reports/project shares and manage plans/manual allocations.
- Company Cost Summary access is granted to Billing/Accounting, not by this addon to HR alone.
- **Engineering Crew Planner** can create/read/update/delete crews; standard project and public employee-directory access are still required.
- **Site Attendance Supervisor** can read assigned crews and create/read/update their attendance; no delete permission is granted by that role.
- Operational/planning/company-summary records are restricted to the current company; the employee register uses active allowed companies. These Odoo 20 files use `ir.access` with `operation`/`domain`, not an older-version access CSV format.

**Practical check:** create a 12,000 plan covering two fictional employees over 20 expected days. Record one employee for Morning half on Site A and Afternoon half on Site B within coverage. Expect 150 per site, Company Overhead 11,700 and Still to Pay 12,000. Untick the second half: its 150 share disappears. Changing Paid in Plan changes Still to Pay, not bank/payment entries. Test visibility as separate planner and supervisor users.

Existing [manual-plan tests](custom_addons/sa_employee_costs/tests/test_cost_plan.py) and [site-work tests](custom_addons/sa_employee_costs/tests/test_site_work.py) cover these calculations, allocation limits and operational directory selection. They were inspected, **not executed** for this documentation update.

## CRM queue maintenance script

[set_engineering_crm_queue.py](set_engineering_crm_queue.py) runs immediately when executed/imported in an Odoo shell and explicitly commits changes. It was inspected without execution.

Prerequisites: an Odoo shell `env` on exactly `contract_demo`; the expected Engineering login; the exact demo company/opportunity selectors already embedded in the script; correct company and CRM access; a uniquely identifiable visible **Engineering Review** stage; and a CRM landing action whose domain includes that opportunity. A fresh developer database named `contract_demo_dev` intentionally does not satisfy its database-name guard.

It creates/updates **Waiting for Engineering Review**, scoped to the Engineering user's CRM landing action, and makes it the default. It clears other exclusively personal defaults for that action; shared favorites are not treated as that user's personal defaults. It checks visibility through the user's access context. It does not create stages, move leads, change Salesperson/team, approve estimates, respond to payment or create projects.

Run it only when an authorized restored/configured demo needs that personal favorite set or repaired. Do not include it in automatic startup or a fresh installation. Before running it, compare its literal selectors to the authorized demo and review existing favorites at **CRM → Sales → My Pipeline → Favorites**. Execution is a separate deliberate database change, not a verification step in this README.

## Requirements and acceptance register

| ID | Requirement | Owner | Implementation status | Evidence | Acceptance check |
| --- | --- | --- | --- | --- | --- |
| F01 | Capture drawings, work items and estimates | Sales / Pricing | Database Studio configuration | Opportunity **Project Request**; Studio fields | Create fictional opportunity; save/reopen each table and authorized attachment |
| F02 | Route Pricing and Engineering work | Sales / Pricing / Engineering | Database activity rules; manual stage moves | **Automation Rules**; [favorite script](set_engineering_crm_queue.py) | Move through Pricing Requested. and Engineering Review; verify role activity, due date and unchanged Salesperson |
| F03 | Apply stated 30% waste | Pricing / Engineering | **Unverified requirement** | No multiplier in inspected fields/custom code | Agree base/units/owner; prove one known-value calculation without double counting |
| F04 | Approve quote and handle revisions | Sales / Management | Manual; mandatory approval authority **Unverified** | Quotation/chatter; no custom approval code | Define authorized approver and evidence; test rejection/revision/acceptance |
| F05 | Invoice, collect and release execution | Finance / Sales / Projects | Standard invoicing; manual release; payment routing absent | Invoice/bank screens; **Automation Rules** | Trace advance and final payment through residual/reconciliation; verify explicit manual handover |
| F06 | Generate project/site | Sales / Projects | Standard product-dependent project behavior; DB-only Create Project Site | Product **Create on Order**; order action/Studio | Confirm test order; establish exactly one linked project; create/reuse same-company site location |
| F07 | Purchase, receive and create bills | Purchasing / Stock / Finance | Standard apps + conditional database bill rule | PO, receipt, bill; **Automation Rules** | Test billable and not-yet-billable PO confirmations; no duplicate draft bill |
| F08 | Allocate stock/equipment costs to project | Stock / Finance | **Partial / Unverified**; stock analytic generation disabled | Operation types; bill Analytic Distribution | Agree cost source; trace issue/hire/depreciation to project without double counting |
| F09 | Fund project cash safely | Accounting Administrator | Custom code | [Petty cash model](custom_addons/contract_project_petty_cash/models/petty_cash.py) | Run the small funding and unauthorized/overdraft checks above |
| F10 | Record and authorize cash expenses | Finance / Management | **Unverified manual procedure** | Funding addon does not recognize expenses; Expenses app absent | Define receipt, approver, account/distribution and settlement evidence |
| F11 | Report employer bills and plan project shares | HR / Finance | Custom code | [Bill costs](custom_addons/sa_employee_costs/models/employee_cost.py), [workday shares](custom_addons/sa_employee_costs/models/workday_cost.py) | Verify draft vs posted reports; perform the 12,000/150/150 example |
| F12 | Record assigned crews and attendance | Engineering / Site Supervisor | Code present; supervisor provisioning incomplete | [Site access](custom_addons/sa_employee_costs/security/site_work_access.xml); Users | Provision test supervisor; reject other crews, overlapping shifts and future dates |
| F13 | Validate payroll, post accounts, pay and match bank | HR Payroll / Finance | Standard installed modules; end-to-end result **Unverified** | Payslip / Journal Entry / payment wizard / bank screens | Check each separate state, journal posting, export, actual transfer and matching |
| F14 | GOSI calculation and integration | HR Payroll | Salary rules available; separate API module absent | Apps / salary rules / GOSI settings | Validate authorized sample calculation; separately scope API onboarding and response |
| F15 | WPS readiness | HR Payroll / Finance | Incomplete configuration; bank acceptance **Unverified** | Saudi payroll settings / WPS wizard | Supply authorized missing company data; validate export and bank response outside Git |
| F16 | Saudi VAT review and ZATCA submission | Finance | VAT reporting installed; ZATCA module absent | Tax Report / Apps / future ZATCA screens | Reconcile posted tax data; treat EDI onboarding/submission as separate implementation |
| F17 | Automatic project follow-up | Projects / Management | **Unverified requirement; no inspected implementation** | No relevant active Automation Rules or custom handlers | Define event, owner, due date, retries and escalation; demonstrate once implemented |
| A01 | Enforce functional/department access | Administrator / process owners | Custom grants + database memberships; role coverage incomplete | [Security files](custom_addons/sa_employee_costs/security/); Users | Test separate roles/current company; don't rely on administrator success |
| T01 | Compatible application dependencies | Technical lead | Source requirements verified | Both manifests; Odoo release/config source | Odoo 20 build, compatible dependencies, correct addons_path, successful registry/menu check |
| T02 | Reproduce configured demonstration | Technical lead | Requires authorized DB + filestore or reconstruction | Studio, Automation Rules, journals and user setup | Verify restored attachments, fields, queues, permissions and transactions privately |

## Windows setup and startup verification

### Verified baseline

This is an **Odoo 20.0 Enterprise-enabled source installation**, combining Community and Enterprise checkouts. Both custom manifests target `20.0`; do not assume compatibility with Odoo 18 or 19. Local `community/odoo/release.py` declares Odoo 20.0 FINAL, Python **3.12–3.14** and PostgreSQL **16 or later**. The inspected environment uses Python **3.12.10** and PostgreSQL **18.1**.

External source revisions inspected (not included in this repository):

- Community `20.0`: `c926a147c6efe57c6e7739f553e6a86415bb4dd8`.
- Enterprise `20.0`: `e5b193d2bbdaae2cee3e3cc91b536313941de0d3`.

The local configuration has Enterprise first in `addons_path`, followed by `community/addons`, then `custom_addons`. It binds to `127.0.0.1:8075` and disables database listing. Community source provides the runtime and its `requirements.txt`; authorized Enterprise source/access is needed to reproduce the installed Enterprise features. Neither checkout, virtual environment, database, filestore nor local password-bearing configuration is published here.

External standard-source evidence, inspected in those separate checkouts (these paths are not repository links):

| Behavior | External source location |
| --- | --- |
| Runtime minimums / CLI options | `community/odoo/release.py`; `community/odoo/tools/config.py`; `community/odoo/cli/server.py` |
| Sales confirmation creates configured projects/tasks | `community/addons/sale_project/models/sale_order.py::_action_confirm`; `models/sale_order_line.py::_timesheet_service_generation` in the same addon |
| Confirm, Pay and Post accounting buttons | `community/addons/account/views/account_move_views.xml` |
| PO approval and bill creation | `community/addons/purchase/models/purchase_order.py`; `views/purchase_views.xml` in the same addon |
| Project purchase/stock analytic costing | `community/addons/project_purchase/models/purchase_order_line.py`; `community/addons/project_stock_account/models/stock_move.py` and `stock_picking_type.py` |
| Payroll validation creates draft accounting entry | `enterprise/hr_payroll_account/models/hr_payslip.py::_create_account_move` |
| Payroll Pay/export/Mark as Paid | `enterprise/hr_payroll/wizard/hr_payroll_payment_report_wizard.py` and its XML view |
| Saudi payroll/WPS capability | `enterprise/l10n_sa_hr_payroll`; separate GOSI connector `enterprise/l10n_sa_hr_payroll_gosi` |
| ZATCA capability, not locally installed | `community/addons/l10n_sa_edi` |

### Prepare a separate developer installation

Use a new development folder and database, not an existing live/demo database. The following is an example layout; substitute your own private values and paths:

```text
<DEV_ROOT>/
  community/          # compatible Odoo Community source, separately obtained
  enterprise/         # authorized matching Enterprise source
  custom_addons/      # from this repository
  .venv/              # developer virtual environment
  contract_demo.conf  # local only; never commit credentials
  data/               # local database attachments/runtime data; never commit
```

Prerequisites: Git, the selected supported Python version, PostgreSQL 16+ running locally, a dedicated non-superuser database role with appropriate development-database creation/ownership rights, and authorized matching Odoo sources. Install the dependencies from that Community checkout's `requirements.txt`; additional compiler/system-library requirements depend on which wheels are available on the chosen Windows/Python build. Dependency installation is a checkpoint, not a claim that a clean Windows machine was provisioned during this review.

In the new folder, prepare a local-only configuration. The placeholder values below must be replaced; they are not runnable credentials. Choose a strong database-manager master password distinct from the database user's password.

```ini
[options]
admin_passwd = <LOCAL_DATABASE_MANAGER_MASTER_PASSWORD>
db_host = 127.0.0.1
db_port = 5432
db_user = <LOCAL_POSTGRES_ROLE>
db_password = <LOCAL_POSTGRES_PASSWORD>
db_name = contract_demo_dev
dbfilter = ^contract_demo_dev$
list_db = False
addons_path = <DEV_ROOT>/enterprise,<DEV_ROOT>/community/addons,<DEV_ROOT>/custom_addons
data_dir = <DEV_ROOT>/data
http_interface = 127.0.0.1
http_port = 8075
```

Then, from `<DEV_ROOT>` in PowerShell:

```powershell
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r .\community\requirements.txt

# Initialize only the new, disposable developer database.
& .\.venv\Scripts\python.exe .\community\odoo-bin -c .\contract_demo.conf -d contract_demo_dev -i contract_project_petty_cash,sa_employee_costs --stop-after-init

# Normal launch after successful initialization.
& .\.venv\Scripts\python.exe .\community\odoo-bin -c .\contract_demo.conf -d contract_demo_dev
```

The option names and entrypoint were checked against local `community/odoo/tools/config.py` and `community/odoo-bin`; these initialization/launch commands were **not executed** for the README. On an existing authorized installation, use its intended database and configuration; do not rerun the initialization command casually. Custom addon installation can alternatively be performed through **Apps** after updating the Apps list with developer access.

If pip must compile `psycopg2`, check the C compiler/Windows build tools, Python/PostgreSQL client headers, `pg_config` and compatible `libpq`; see the [Psycopg installation documentation](https://www.psycopg.org/docs/install.html). Preserve the checkout dependency pins.

Startup acceptance: the process stays running without a traceback, logs confirm successful module/registry loading, and `http://127.0.0.1:8075/web/login?db=contract_demo_dev` serves the intended database. Sign in through the authorized initial account setup, inspect **Apps** for both addons and verify **Employee Costs** and **Project → Petty Cash** with the appropriate groups. If another service uses 8075, deliberately choose a free port in your own config and use that port in the check.

### Fresh installation versus restored demonstration

A fresh install provides custom models, views, security and manifest dependencies (`project`, `account`, `hr`). It does not automatically reproduce Sales/CRM/Purchase/Inventory/Payroll applications, local departments/users/groups, stage activities, Studio request/estimate fields, **Create Project Site**, conditional PO billing, journals/accounts/taxes, service products, project links, opening balances or sample transactions.

Reproducing the local demonstration requires either deliberate configuration or an authorized database restore with its matching filestore and compatible Community/Enterprise/custom module code. Drawings and other attachments are database/filestore content; a database-only restore can leave attachment references without files. Validate company context, user access, Studio views, scheduled/automated actions and attachments in an isolated authorized environment. Do not upload the restore, filestore, payroll records, keys or local configuration to GitHub. The empty local `review_1_3_0` folder is not an installation dependency.

## Developer walkthrough and expected checkpoints

1. **Start the compatible development build.** Expect a working login page on the selected port and both custom addons installed; a fresh database will not yet resemble the configured demo.
2. **Inspect configuration provenance.** In a restored authorized demo, verify Departments, Users, Studio Project Request fields, the three named Automation Rules and Engineering's favorite. Expect database-only features to be absent after an addon-only install.
3. **Trace the fictional opportunity.** Move to Pricing Requested., then Engineering Review; inspect role activities and unchanged Salesperson. Return for one revision and check activity behavior. Expect a manual technical/commercial decision, not a hidden approval engine.
4. **Confirm a test quotation.** Verify product Create on Order behavior and the actual linked project; check Create Project Site prerequisites. Expect no payment-triggered Engineering transition.
5. **Trace invoice and settlement separately.** Create/Confirm an advance invoice, record Pay and inspect actual bank matching/residual. Expect manual Finance-to-delivery communication until release automation is implemented.
6. **Follow one purchase and material issue.** Check receipt/bill eligibility, draft-bill automation conditions, accounts and Analytic Distribution. Expect no automatic stock analytic cost under the inspected operation-type configuration.
7. **Run the custom acceptance examples.** Expect the 100 bank-to-cash transfer accounting and the 12,000 plan's 150/150 project shares. Verify permissions as operational users; do not interpret plan allocation as posted accounting.
8. **Trace payroll/reporting on authorized fictional inputs.** Expect separate Compute, Validate, draft journal review/Post, export/Mark as Paid, actual salary payment and bank matching. Treat WPS readiness, GOSI integration and ZATCA submission as separate outstanding checks.

## Known gaps and troubleshooting

Outstanding business decisions/tests: the 30% waste base and applying/reviewing owner; quotation approval authority; payment-to-Engineering and execution-release rules; order-specific project-generation acceptance; cash-expense authorization and accounting; stock/hire/owned-equipment project costing; supervisor provisioning; end-to-end payroll and WPS acceptance; GOSI API onboarding; ZATCA submission; and automatic project follow-up. The requirements register gives the owner and exact acceptance check. Code inspection and configuration presence do not substitute for those transaction tests.

| Symptom | Check and expected resolution |
| --- | --- |
| Missing addon / unsupported security model | Check Odoo 20 source revision, manifest dependencies and addons_path order. These `ir.access` definitions are version-specific; do not rewrite them just to fit an older build |
| Login page unavailable or wrong database | Check process traceback, PostgreSQL connectivity, private credentials, port 8075 (or chosen override), `db_name`/`dbfilter`, and selected database; database listing is disabled |
| Estimate fields, stages, buttons or drawings missing | Compare authorized Studio/Automation Rules/database restore and matching filestore. They are not recreated by the two custom addons |
| Engineering queue empty or wrong landing view | Check CRM access/company, exact stage, opportunity type, activity assignee and personal favorite. Review script prerequisites before deliberately running it; it will commit database changes |
| Quotation creates no expected project | Inspect chosen service product Create on Order/project/template and actual order Project/Tasks links. Do not use customer payment as a substitute project-creation trigger |
| Create Project Site fails | Check confirmed order, exactly one linked project, company consistency and warehouse; inspect the database server action |
| No draft bill on PO confirmation | Check `invoice_status`, existing bill links and receipt/billing policy. The automation is conditional; inspect Create Bills eligibility |
| Project material costs absent | Check operation-type `analytic_costs`, transfer project and line Analytic Distribution. Site location and a completed transfer are insufficient proof of analytic costing |
| Petty Cash hidden or transfer rejected | Check Accounting Administrator group, current company, active project/journals, dedicated liquidity account, Internal Transfer setup and posted bank balance |
| Cost Register and Company Cost Summary differ | Register includes draft and posted employee-tagged lines; summary includes posted tagged bills and actual residuals. Inspect credits, mixed categories and the Posted Bills filter |
| Project shares empty/unexpected | Check coverage/company, covered employees, expected days, Worked/Shift and allocation method. Paid in Plan changes no payment; attendance shares post no journal entry |
| Supervisor cannot see/record attendance | Provision the custom role, assign the crew's supervisor and verify normal project/public-directory access; test without administrator privileges |
| Payslip Done/Paid but accounts or bank unsettled | Inspect draft Journal Entry/Post, payment-report action, real bank execution and reconciliation separately |
| WPS/GOSI/ZATCA assumed ready | Check missing company configuration and installed integration modules; require authorized export/API/EDI evidence, not an installed localization or menu alone |
