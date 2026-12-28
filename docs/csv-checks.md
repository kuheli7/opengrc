# CSV checks

Six rule-based checks find possible problems in uploaded CSV files. They use no AI.
A flag is a possible problem, and an auditor decides whether it is real.

## Files and columns

Dates use YYYY-MM-DD. Amounts are plain numbers, such as 12500.50.

| File | Columns |
| --- | --- |
| payments.csv | payment_id, vendor_id, invoice_number, invoice_date, amount, entered_by, approved_by, approved_date, payment_date |
| vendors.csv | vendor_id, vendor_name |
| employees.csv | employee_id, employee_name, exit_date |
| accounts.csv | account_id, employee_id, system_name, status (active or disabled) |

approved_by, approved_date, payment_date and exit_date may be empty.

## Bad files and rows

A file with a missing column is rejected. A bad row is left out of the checks and
listed with its line number and reason.

## The checks

| Check | A row is flagged when |
| --- | --- |
| Duplicate payments | Paid rows share the vendor, invoice number (any letter case) and amount |
| Unknown vendors | The vendor_id is not in vendors.csv |
| Same-person entry and approval | entered_by equals approved_by |
| Paid before approved | A paid row has no approval date, or was approved after payment |
| Split purchases | Different invoices from one vendor, each below the limit, total above it, at most 7 days apart |
| Leavers with active access | The account is active and the check date is after exit_date plus the grace period |

## Settings

- Split limit: comes from the project type.
- Split window: 7 days by default.
- Check date: set once per project. Only the leavers check uses it.
- Grace period: 0 days by default.

## Using the checks

On the Flags page, pick a control test and upload payments.csv (vendors.csv is
needed for unknown vendors), or both employees.csv and accounts.csv. The files are
saved as evidence. An auditor confirms each flag, or rejects it with a reason.
Running the checks again does not repeat flags.

## Current limits

Each file can be up to 5 MB.