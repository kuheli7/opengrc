# User guide

openGRC follows one audit from the first plan to the final report. This guide shows who does what, and in which order. To start the app and get a login, see the [README](../README.md).

## Who can do what

| Role | Can do |
|---|---|
| **Admin** | All the work in their organization, including project types. Can sign off a test as an override, which is marked in the history and the report. |
| **Project Manager** | Creates and edits projects, does audit work, signs off tests, reviews fixes and writes the report summary. |
| **Auditor** | Adds and edits objectives, risks, controls, tests, samples, evidence, flags, issues and actions. Can submit fixes but cannot review them or sign off tests. |
| **Viewer** | Can read audit records and download reports in their organization. Changes nothing. |
| **Business User** | Works in the department that is audited. Sees only their own actions and the issues they belong to, and submits the fix. |

Admins and Project Managers can also submit fixes. A Business User can submit only for actions they own.

## Settings

The demo already has a **Financial audit** type. Only an Admin can create or edit a project type. Open **Settings**, then choose **+ New Project Type**, or **Edit** next to the type you want to change.

You can change its name, labels, risk ratings, issue severities, testing rounds and custom fields. For CSV checks, you can also set the split limit, the split window and the grace period for leavers.

When you are done, choose **Create Project Type** or **Save Changes**. Changes only apply to new projects. Existing projects keep their own copy of the settings.

## The steps of an audit

1. **Project.** The Project Manager creates it from a project type. The type decides the words, rating scales, testing rounds and extra fields. The project keeps its own copy, so later changes to the type do not affect it.
2. **Objectives, risks and controls.** What the audit wants to find out, what could go wrong, and what should prevent it.
3. **Control tests.** The Auditor picks samples, adds evidence and records the result of each one, then marks the test **Passed** or **Failed**.
4. **CSV checks.** On the Flags page, upload lists of payments, vendors, employees or accounts. Six checks mark possible problems, such as an invoice paid twice. An auditor confirms or rejects each one.
5. **Issues.** The Auditor records problems and links them to the test.
6. **Sign-off.** The Project Manager signs off the finished test. A failed test first needs an issue, or a reason why there is none.
7. **Actions.** Assign each action to one person with a due date. A reviewer checks the submitted fix.
8. **Report.** The Project Manager writes the summary and downloads the report.

## Choose a project

Pick the project at the top of the menu, or choose **Select** on **Projects**. The steps below use the default labels. If the project calls issues "Findings", look for **Findings** in the menu. A Business User has no project picker.

## Dashboard

- The cards at the top cover all projects in your organization. **Recent Projects** shows the five newest.
- **Risk Overview** and **Pending Activities** are about the project you chose. Choose a pending activity, such as fixes to review, to open its page.
- A Business User sees only their own actions and the related issues.

## Projects, objectives, risks and controls

For the demo, log in as `kestrel_project_manager`. To change roles, open your name or initials, choose **Log out** and log in with the next account. Check the project name each time you switch back to the audit team.

1. Open **Projects** and choose **+ New Project**. Name it "Invoice audit" and choose **Financial audit** as the project type. Set **Check date** to 1 December 2026 for the demo leaver check. Choose **Create Project**. The new project is selected for you. You cannot change its type later.
2. Log in as `kestrel_auditor`. Open **Objectives** and choose **+ New objective**. Enter "Pay each invoice once" and choose **Create Objective**.
3. Open **Risks & Controls** and choose **+ New risk**. Enter "Duplicate payments", select the objective and a risk rating, then choose **Create Risk**.
4. Choose **+ New control**. Enter "Check invoice numbers before payment", tick the risk under **Linked risks** and choose **Create Control**.

**Open AI Generator** can draft risks with controls for one objective. Choose the objective and **Generate AI Draft**, then check and change the text. **Approve Draft** only confirms it. Nothing is added until you choose **Create Risks & Controls**.

## Control tests

1. Open **Control tests** and choose **+ New control test**. Pick the control, **Initial testing** and Priya Nair (the demo auditor) as the tester. Describe the steps and list the attributes to check, one per line. Leave the result at **Not concluded** and choose **Save**.
2. Choose **View samples**, then **+ Add sample** for each item you check. Enter a reference, mark it **Passed** or **Exception**, add notes and choose **Save**. For the demo, mark `INV-00151` as **Exception**. In `demo/output/data/payments.csv`, `P0151` and `P0152` show two payments for that invoice.

In the test form, **AI Draft Testing Steps** suggests the steps and attributes for the control you picked. Check them and choose **Accept AI Draft** to put them in the form, in place of any steps and attributes already there. Then choose **Save**.

## Evidence

1. For a separate file, open **Evidence**, write a title, choose the control test and pick a file of up to 5 MB. Choose **Upload**.
2. **Download** saves a copy. **Replace** puts a new file in its place. **Remove** deletes the evidence record after you confirm. The history still shows that it was there.
3. To link a file to one item, choose it under **Sample** when you upload. The list shows the sample for each file.
4. **Check with AI** appears when a file has a sample and its control test lists attributes. Choose it, then **Start check**. It reads text files only, such as CSV or TXT. Check each result and its quote, then choose **Save to sample** or **Reject**.

## Flags

1. Open **Flags** and choose the control test. Use the CSV files in `demo/output/data/`. Files you upload here are saved as evidence, so you can skip a separate upload for them.
2. Pick `payments.csv` and add `vendors.csv` to find unknown vendors. For the leaver check, pick both `employees.csv` and `accounts.csv`. It needs the project's **Check date**. You can run all six [CSV checks](csv-checks.md) together without AI. Each file can be up to 5 MB.
3. Choose **Run checks**. Review any skipped rows and the reasons shown. Set **Show** to **Open**. **Confirm** real problems, including the duplicate above. To dismiss a flag, choose **Reject**, enter a reason and choose **Save**.
4. Return to **Control tests** and choose **Edit** on the test. Set the result to **Passed** or **Failed**, write a conclusion and choose **Save**. For the demo, choose **Failed** and explain the duplicate payment.

## Issues

1. Open **Issues** and choose **+ New issue**. Select the failed control test so the issue counts for sign-off. **Write a draft with AI** can fill in a new issue from a failed test.
2. Fill in the title, severity and any required custom fields. For the demo, use "Invoice paid twice" and **High**. The condition, criteria, cause, effect and recommendation can wait. Choose **Save** to open the issue.
3. Under **Actions**, choose **+ Add**. Enter "Block duplicate invoice numbers", pick Neha Kapoor (the demo Business User), set a due date and choose **Save**.

**Similar issues** shows up to three matches from projects you can see. It compares titles and conditions. Choose a title to read the issue. If prompted, choose **Switch to that project**. Select "Invoice audit" again before continuing.

## Sign-offs

Log in as `kestrel_project_manager`. Open **Sign-offs** and choose **Sign Off** beside the test under **Pending Sign-offs**. A failed test needs a linked issue or a **Reason if no issue was raised** on the test.

An Admin can also sign off as an override. The assigned tester and anyone who changed the test result, conclusion or a sample result cannot sign off, even as an Admin. **Sign-off History** keeps cancelled approvals. See **Invalidation Details** for the reason.

## AI drafts

An AI draft is only a suggestion. Read every part and change what is wrong before you save it. The run is logged even if you discard the draft. In an issue or the report summary, **Clear draft** or **Go back to the old text** restores the form. For risks, controls and test steps, choose **Reject Draft**.

If the AI is not available, the page says why, and you write the text yourself.

## Actions

1. Log in as `kestrel_business_user`. Open **Actions**, find "Block duplicate invoice numbers" and choose **Submit the fix**. Write what you did. **Proof** is optional. For demo proof, enter "Test log for INV-00151. Second payment blocked as a duplicate." Choose **Submit the fix** again.
2. Log back in as `kestrel_project_manager`. In **Actions**, set **Show** to **Waiting for review**. Read the fix and proof. With proof, **Check with AI** can suggest a decision, explain why and highlight quotes.
3. Choose **Accept the fix** to mark the action **Done**, or **Send it back**, explain what is missing and choose **Send it back** again. This reopens the action for another submission. Only an Admin or Project Manager can review a fix. Nobody can review their own submission.
4. When all the actions are done, open **Issues**, choose the issue title and choose **Close**. You can choose **Open again** later.

Overdue dates on open actions appear in red. Active owners with an email address get a daily reminder for open actions that are overdue or due within 3 days. In Docker, read these in the [test inbox](http://localhost:8025).

## Report

The **Report** page shows how far the audit is. As an Admin or Project Manager, choose **Write it** under **Summary**, or **Edit** for an existing summary. **Write a draft with AI** can write the first version. Fill in **Overview**, **Main issues** and **Next steps**, then choose **Save**. To point to a record, write its reference, such as `[T1]`, `[I2]` or `[A3]`.

- **Download Word** gives the audit report, with the summary after the project details.
- **Download Excel** gives six sheets covering project details, the risk and control matrix, tests, samples, issues and actions.

## History

Open **History** to see up to 200 matching entries for the project, newest first. Use **Show** to pick a record type. Expand the change count to compare old and new values. Only evidence can be deleted. Its history keeps file names and records who removed it.

## Search

Open **Search**, type one or more words and choose **Search**. Every word must match. You get up to 20 results per record type across projects you can see. Evidence is searched by title. Choose a result to open its page.

## AI run log

Open **AI run log** for the latest 100 drafts and checks in your organization. Each row shows who ran it, when, the feature, result and review status. **OK (reused)** means an earlier reply was used. Local matches for similar issues do not appear here. A Business User cannot see the log.

## Good to know

- If someone changes a signed-off test, its samples, evidence or flags, the sign-off is cancelled and the test needs a new one. The old sign-off stays in the history, with the reason.
- "Not found" can also mean that the record belongs to another organization.
