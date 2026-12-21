# Basmati vs Government MSP --- Design Notes

**Client:** Ankit Bansal, Bansal and Sons Commission Agents\
**Prepared by:** Bathina Venkata Sailaja, Team 8\
**Document version:** 0.3\
**Updated:** 21 December 2026\
**Status:** Revised draft --- deduction-base column and source-row
reconciliation remain blocked pending inspection of the 12 monthly
transaction files.

> **Approval and build control:** The client has approved the design
> direction for the first slice subject to the outstanding confirmation
> below. Do not begin work beyond the first data slice until Ankit
> Bansal confirms the next step in writing. Do not apply the 2.5%
> deduction until the exact source column is identified and confirmed.

## 1. Requirement status summary

  -----------------------------------------------------------------------
  Client requirement                  Design treatment / status
  ----------------------------------- -----------------------------------
  Wheat bag = 50 kg                   Confirmed. One wheat bag is treated
                                      as 50 kg.

  HD-3086 and PBW-826 = Common wheat  Confirmed. Both are reported as
                                      `Common wheat`; original variety
                                      values are retained.

  `yes` deductions = 2.5%             Confirmed. Apply 2.5% only to the
                                      confirmed sale-amount column when
                                      the normalised deduction flag is
                                      `yes`. The exact column name is not
                                      yet known.

  Missing agency payment due date     Use the sale date as the reference
                                      date and flag the row
                                      `lifting delay`. Do not invent a
                                      duration if no relevant event date
                                      exists.

  Row-by-row accounting               Every source row must be registered
                                      and assigned exactly one final
                                      status. Actual counts and
                                      reconciliation difference remain
                                      pending inspection of the 12
                                      monthly files.

  Checks and risks                    Defined in Sections 8 and 9.

  Official MSP notification details   No MSP figures are currently
                                      included or used. Any future figure
                                      requires a verified official
                                      notification title, date, number
                                      and government URL.

  Khanna mandi public market data     Exact source and price basis are
                                      not yet decided. Until approved,
                                      display a blank/null price with the
                                      pending-source note in Section 4.1.
  -----------------------------------------------------------------------

### Client rules confirmed

-   **Wheat bag:** 50 kg per bag.
-   **Wheat grouping:** HD-3086 and PBW-826 are grouped as
    `Common wheat`, retaining their original variety values.
-   **Deduction:** a `yes` flag attracts a 2.5% deduction on the
    confirmed sale-amount column; `no` attracts zero.
-   **Lifting delay:** if the agency payment due date is missing, use
    the sale date as the reference date and flag the row
    `lifting delay`.
-   **MSP:** no MSP figure is used without its verified official
    notification details.

## 2. Purpose and scope

Compare the financial outcome of selling Basmati in the open market
using verified Khanna mandi market-price data with the applicable
government MSP option, using the client's 12 monthly transaction/book
files.

Comparisons must use comparable periods, quantities, units, crop
categories and eligible procurement categories. Basmati must not be
treated as the same product as another paddy category. Procurement
eligibility must be confirmed before presenting MSP as an available
option.

## 3. Data flow

1.  Preserve each of the 12 monthly source files unchanged and assign a
    source-file identifier.
2.  Load every source row into a staging table, retaining the source
    filename and original row number.
3.  Record physical/data row counts before processing, excluding header
    rows and documenting any other excluded lines.
4.  Standardise column names, dates, numeric formats and units in a
    documented transformation step.
5.  Apply only agreed corrections. Retain original value, corrected
    value and correction reason.
6.  Register and classify every source row using the statuses in Section
    6.
7.  Load validated transactions and verified public reference data into
    output tables.
8.  Calculate comparable revenue, costs and net returns using consistent
    units and periods.
9.  Run the checks in Section 8 and record unresolved items in the
    decision log in Section 10.

## 4. Public market and MSP data sources

### 4.1 Khanna mandi market prices

**Source status: not yet decided.** The exact public Khanna mandi
website/data endpoint and price basis have not yet been identified and
agreed.

**Interim display rule:** Until the source is confirmed, the Khanna
market-price field must remain blank/null, not zero, and the report must
display:

`Khanna market price source pending confirmation — no verified price loaded`

The comparison status must be
`Incomplete — pending source confirmation`. Do not calculate or display
a Khanna-based revenue or net-return result until a verified source and
price observation are approved.

Before using Khanna prices, confirm the public website/data endpoint,
URL, available fields, update frequency, relevant variety/grade, unit
and selected price type. Do not silently treat minimum, maximum and
modal prices as interchangeable.

**Owner:** Bathina Venkata Sailaja to identify and document a candidate
source and its fields; Ankit Bansal to approve the source and price
basis before import.

### 4.2 Government MSP

**No MSP figures are currently included or used.** An MSP rate may be
added only after verifying the applicable official Government of India
notification.

For every future MSP figure, record:

-   official notification title/name;
-   notification date;
-   notification number;
-   crop/category and agricultural year;
-   rate and unit; and
-   official government URL or document reference.

Until those details and the applicable crop/category/year are verified,
the MSP register remains empty and no unreferenced MSP figure is shown,
calculated or compared.

## 5. Client-specified processing rules

1.  **Wheat bag weight:** use 50 kg per bag. Convert quantities to a
    common unit before comparing or aggregating.
2.  **Wheat grouping:** map `HD-3086` and `PBW-826` to the reporting
    group `Common wheat`. Preserve the original variety value.
3.  **Deduction:** normalise the deduction flag for case and surrounding
    whitespace. If the flag is `yes`, calculate 2.5% of the confirmed
    sale-amount column. If it is `no`, calculate zero. Retain the source
    flag and calculated deduction amount.
    -   **Exact deduction-base column: NOT YET IDENTIFIED.**
    -   The design notes supplied for this revision do not contain the
        12 monthly transaction files or their schemas. Therefore, naming
        a column here would be a guess.
    -   **Build gate:** do not apply the deduction or proceed with the
        first-slice calculation until the source files have been
        inspected, the exact column name has been written into this
        section, and Ankit has confirmed that it represents the intended
        sale amount.
4.  **Lifting delay:** where an agency payment due date is absent, use
    the sale date as the reference date and flag the row
    `lifting delay`. If a relevant lifting/payment event date exists,
    calculate elapsed days from the sale-date reference. If no event
    date exists, retain the flag but do not invent a duration.
5.  **MSP references:** use only verified official notifications with
    the required details recorded in Section 4.2.

## 6. Row-by-row accounting and reconciliation

Every data row in every one of the 12 monthly source files must appear
in `source_row_register` and receive exactly one final status.

  ---------------------------------------------------------------------------------
  Status                            Meaning                 Required evidence
  --------------------------------- ----------------------- -----------------------
  `loaded`                          Row loaded without      Source file, source row
                                    correction.             number and destination
                                                            transaction ID.

  `loaded with stated correction`   Row loaded after an     Original value,
                                    explicit, traceable     corrected value,
                                    correction.             correction rule/reason
                                                            and destination
                                                            transaction ID.

  `set aside`                       Row not loaded into the Written reason, source
                                    analytical transaction  file, source row number
                                    table.                  and reviewer/resolution
                                                            status.
  ---------------------------------------------------------------------------------

### Reconciliation procedure

-   Record the row count for each source file before processing.
-   Create exactly one register entry and one final status for every
    source row.
-   Link every loaded transaction to its source file and source row.
-   Report `loaded`, `loaded with stated correction` and `set aside`
    counts by file/month and in total.
-   Maintain a separate list of set-aside rows with written reasons.
-   Investigate every mismatch. A file is not reconciled until its
    difference is zero.
-   Never silently drop or delete a source row.

**Reconciliation formula:**

`Reconciliation difference = source row count − (loaded + loaded with stated correction + set aside)`

The reconciliation difference must equal **0** for each file and for the
overall total before reconciliation is declared complete.

### Current reconciliation status

  Measure                                                        Current value
  ------------------------------- --------------------------------------------
  Monthly source files expected                                             12
  Source rows counted               Pending inspection of the 12 monthly files
  Loaded                                                               Pending
  Loaded with stated correction                                        Pending
  Set aside                                                            Pending
  Accounted-for total                                                  Pending
  Reconciliation difference                              Pending --- must be 0

**Important:** The counts above are deliberately not fabricated. The
design-notes file supplied for this revision is not the set of 12
monthly transaction files, so it cannot establish the actual column
names or row counts.

**Owners:** Bathina Venkata Sailaja --- inspect the 12 files, populate
the row register and produce per-file and total counts. Visesh ---
provide team/repository support. Ankit Bansal --- review business-rule
exceptions and set-aside reasons requiring client decisions.

## 7. Tables and how they are built

  ------------------------------------------------------------------------------
  Table                        How it is built         Key fields
  ---------------------------- ----------------------- -------------------------
  `source_row_register`        One entry for every row `source_file`,
                               in every monthly file,  `source_row_number`,
                               created during          `load_status`, `reason`,
                               ingestion before        `correction_applied`,
                               cleaning.               `loaded_transaction_id`

  `annual_transactions`        Union of the 12 monthly `transaction_id`,
                               files after             `source_file`,
                               standardisation and     `source_row_number`,
                               approved corrections,   transaction/sale date,
                               retaining source-row    crop/variety, quantity,
                               lineage.                unit, income, expense,
                                                       deduction flag, confirmed
                                                       sale-amount field, agency
                                                       due date, lifting/payment
                                                       event date where present

  `khanna_market_prices`       Verified public Khanna  date, mandi,
                               mandi observations with crop/variety, grade,
                               source and original     price type, price, unit,
                               units retained.         source URL/reference,
                                                       retrieval date

  `msp_rates`                  Official MSP values     agricultural year,
                               entered only after      crop/category, MSP rate,
                               matching the            unit, notification title,
                               agricultural year and   notification date,
                               eligible crop/category  notification number,
                               to the official         official source URL
                               notification.           

  `profitability_comparison`   Derived from validated  option, crop/category,
                               transactions and        quantity, gross revenue,
                               matched public          deductions, allocated
                               reference prices/rates  costs, net return,
                               using consistent units  period, unit, reference
                               and periods.            source
  ------------------------------------------------------------------------------

Exact source-column mappings and final data types must be completed
after inspecting the 12 monthly files.

## 8. Measures

-   **Gross revenue** = quantity sold × realised selling price, after
    converting quantity and price to compatible units.
-   **Deduction amount** = confirmed sale amount × 2.5% when the
    deduction flag is `yes`; otherwise zero.
-   **Total cost** = sum of applicable production and selling expenses
    included in the agreed scope.
-   **Net return** = gross revenue − deduction amount − total cost.
-   **Profit per quintal** = net return ÷ quantity in quintals, where
    quantity is positive.
-   **Profit per acre** = net return ÷ cultivated acres, only where
    reliable land-area data is available.

For wheat, one bag is 50 kg; 20 bags equal 1,000 kg (one metric tonne).
The deduction measure must remain disabled until the exact sale-amount
column is identified and confirmed.

## 9. Data checks

1.  All 12 expected monthly files are present and readable.
2.  Required columns and data types are checked against each file's
    actual schema.
3.  Source row counts are recorded before transformation.
4.  Every source row has exactly one row-register entry and one final
    status.
5.  Monthly and annual row-accounting totals reconcile with a zero
    difference.
6.  Duplicate candidates are identified using source-appropriate keys
    and reviewed; no row is removed without a recorded reason.
7.  Missing dates, quantities, prices, expense values and due dates are
    reported.
8.  Dates are valid and date-order anomalies are flagged.
9.  Wheat bag quantities use 50 kg per bag and unit conversions are
    tested.
10. `HD-3086` and `PBW-826` map to `Common wheat`, while original
    variety values remain available.
11. `yes` deduction rows calculate at 2.5% of the confirmed sale-amount
    column; `no` rows calculate at zero. Sample calculations are
    independently checked.
12. Rows missing an agency payment due date are flagged `lifting delay`
    and use the sale date as the reference date.
13. Khanna prices match the relevant date, mandi, crop/variety, grade,
    price type and unit.
14. Every MSP figure is supported by the official notification name,
    date, number, agricultural year, eligible category and unit.
15. Revenue, deductions, costs and net-return calculations are checked
    using hand-calculated sample rows.
16. Aggregated income and expense totals are reconciled to source books
    where possible.
17. All set-aside rows have written reasons; all corrections have
    before/after values and a reason.

## 10. Risks and mitigations

  -----------------------------------------------------------------------
  Risk                    Potential impact        Mitigation / treatment
  ----------------------- ----------------------- -----------------------
  MSP figure is not tied  Incorrect or            Do not use the figure
  to the correct official unauditable comparison  until notification
  notification                                    details and
                                                  applicability are
                                                  verified.

  Basmati is compared     Misleading comparison   Validate procurement
  with an ineligible or                           eligibility and show
  non-equivalent MSP                              category differences.
  category                                        

  Khanna price type or    Revenue estimate may be Record price type,
  grade is mismatched     overstated or           grade, date and unit;
                          understated             obtain client agreement
                                                  on the price basis.

  Missing or inconsistent Incorrect mapping or    Inspect all 12 schemas
  source columns          incomplete measures     and document mappings
                                                  before loading.

  Rows are dropped or     Incomplete or           Use the source row
  duplicated during       overstated totals       register and
  consolidation                                   zero-difference
                                                  reconciliation.

  Incorrect bag weight or Incorrect quantities    Apply 50 kg per wheat
  unit conversion         and financial results   bag and test
                                                  conversions.

  Deduction applied to    Incorrect net return    Identify and confirm
  the wrong base amount                           the exact sale-amount
                                                  column before
                                                  calculating 2.5%.

  Missing agency due date Lifting-delay           Use sale date as
                          assessment may be       reference and flag
                          incomplete              `lifting delay`; do not
                                                  invent missing event
                                                  dates or durations.

  Duplicate or ambiguous  Double counting or      Flag candidates for
  transactions            wrongful exclusion      review and retain a
                                                  written disposition.

  Missing land-area data  Profit-per-acre or      Calculate only where
  or incomplete expense   net-return measure may  inputs are available;
  coverage                be unreliable           disclose exclusions and
                                                  scope.

  Public data is stale or Weak or missing market  Record retrieval date
  unavailable             comparison              and source coverage;
                                                  flag unmatched
                                                  observations.
  -----------------------------------------------------------------------

## 11. Decision log --- open items and owners

  -----------------------------------------------------------------------------
  Open item         Current treatment  Owner                 Next action
  ----------------- ------------------ --------------------- ------------------
  Exact sale-amount Not yet            Bathina Venkata       Sailaja to inspect
  column for        identified; no     Sailaja; Ankit Bansal the 12 monthly
  deduction         column name or     to confirm business   source files and
                    deduction          meaning.              write the exact
                    calculation is                           column name here.
                    assumed.                                 Ankit to confirm
                                                             it represents the
                                                             intended sale
                                                             amount.

  Khanna source and Source not yet     Bathina Venkata       Identify candidate
  price basis       decided. Keep      Sailaja; Ankit Bansal public source, URL
                    price blank/null,  to approve.           and fields; obtain
                    never zero, and                          Ankit's approval
                    show the                                 before importing
                    pending-source                           prices.
                    note.                                    

  Row counts and    Actual counts are  Bathina Venkata       Produce per-file
  reconciliation    pending; no claim  Sailaja; Visesh for   and total loaded,
                    of completed       team/repository       corrected and
                    reconciliation is  support.              set-aside counts
                    made.                                    and a zero
                                                             reconciliation
                                                             difference.

  Duplicate review  Flag candidates;   Bathina Venkata       Propose a
                    do not             Sailaja; Ankit Bansal source-based
                    automatically      for disputed business duplicate key and
                    delete.            cases.                record the
                                                             disposition of
                                                             each candidate.

  Cost categories   Include only       Ankit Bansal for      Ankit to confirm
                    agreed production  business scope;       categories;
                    and selling        Bathina Venkata       Sailaja to map
                    expenses available Sailaja for mapping.  them to source
                    in the books.                            columns.

  Lifting-delay     If due date is     Bathina Venkata       Confirm which
  event-date        missing, use sale  Sailaja; Ankit Bansal available source
  meaning           date as reference  to confirm business   event date
                    and flag           meaning.              represents
                    `lifting delay`;                         completion of
                    do not invent                            lifting/payment.
                    duration without                         
                    an event date.                           

  MSP applicability No MSP figure is   Bathina Venkata       Verify
                    used until the     Sailaja; Ankit Bansal notification
                    matching official  to confirm relevant   title, date,
                    notification is    crop/category/year.   number,
                    verified.                                agricultural year,
                                                             eligible category,
                                                             rate, unit and
                                                             official URL
                                                             before use.
  -----------------------------------------------------------------------------

### Client instructions (not assumptions)

  -----------------------------------------------------------------------
  Item                    Agreed rule             Basis
  ----------------------- ----------------------- -----------------------
  Wheat bag weight        50 kg                   Client instruction, 19
                                                  December 2026

  Wheat variety grouping  HD-3086 and PBW-826 →   Client instruction, 19
                          `Common wheat`          December 2026

  `yes` deduction         2.5% of the confirmed   Client instruction, 19
                          sale-amount column      December 2026

  Missing agency payment  Use sale date as        Client instruction, 19
  due date                reference and flag      December 2026
                          `lifting delay`         
  -----------------------------------------------------------------------

## 12. First data slice and approval gate

After the outstanding deduction-base column is identified and confirmed,
the first-slice work may proceed only within the client's written
approval. The first slice should use one representative monthly file end
to end: preserve raw input, register every source row, apply approved
transformations, validate, produce relevant output tables and show a
preliminary calculation traceable to source rows.

Do not expand beyond the approved first slice until Ankit gives written
confirmation of the next step. Do not apply the 2.5% deduction before
the exact sale-amount column is recorded and confirmed.

## 13. Approval record

-   **Design approval for first-slice direction:** Ankit's approval
    message received on 21 December 2026, subject to the follow-up
    requirements stated in his subsequent message.
-   **Outstanding condition:** exact sale-amount column must be named in
    this document before any build.
-   **Next-step approval:** Pending Ankit's written confirmation.
