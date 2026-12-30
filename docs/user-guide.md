# User guide

openGRC follows one audit from the first plan to the final report. This guide shows who does what, and in which order. To start the app and get a login, see the [README](../README.md).

## Who can do what

| Role | Can do |
|---|---|
| **Admin** | All the work in their organization, including project types. Can sign off a test as an override, which is marked in the history and the report. |
| **Project Manager** | Creates projects, edits all audit records, signs off tests, accepts fixes, and writes the report summary. |
| **Auditor** | Adds and edits objectives, risks, controls, tests, evidence, issues and actions. Cannot sign off tests or accept fixes. |
| **Viewer** | Sees everything in their organization and downloads the report. Changes nothing. |
| **Business User** | Works in the department that is audited. Sees only their own actions and the issues they belong to, and submits the fix. |

If your role cannot do something, the button is not shown.

## Settings

Only an Admin can create or edit a project type. Open **Settings**, then choose **New Project Type**, or **Edit** next to the type you want to change.

You can change its name, labels, risk ratings, issue severities, testing rounds and custom fields. For CSV checks, you can also set the split limit, the split window and the grace period for leavers.

When you are done, choose **Create Project Type** or **Save Changes**. Changes only apply to new projects. Existing projects keep their own copy of the settings.

## The steps of an audit

1. **Project.** The Project Manager creates it from a project type. The type decides the words, rating scales, testing rounds and extra fields. The project keeps its own copy, so later changes to the type do not affect it.
2. **Objectives, risks and controls.** What the audit wants to find out, what could go wrong, and what should prevent it.
3. **Control tests.** The Auditor picks samples, adds evidence and records the result of each one, then gives the test a result: passed or failed.
4. **CSV checks.** On the Flags page, upload lists of payments, vendors, employees or accounts. Six checks mark possible problems, such as an invoice paid twice. An auditor confirms or rejects each one.
5. **Issues.** The Auditor writes an issue for each problem.
6. **Sign-off.** The Project Manager signs off the finished test. A failed test first needs an issue, or a reason why there is none.
7. **Actions.** Each issue gets actions, with one person and a due date for each.
8. **Report.** The Project Manager writes the summary and downloads the report.

## Choose a project

Pick the project at the top of the menu. Every page then shows that project, in its own words. If your organization calls issues "Findings", the menu and the pages say "Findings" too.

## Dashboard

- **The cards at the top** and **Recent Projects** count everything in your organization.
- **Risk Overview** and **Pending Activities** are about the project you chose. Pending Activities lists only what your role can do next, such as fixes to review or tests without a result. Choose one to open its page.

## Projects, objectives, risks and controls

1. Open **Projects** and choose **+ New Project**. Choose **Select** to work in a project.
2. Open **Objectives** and add what the audit wants to find out.
3. Open **Risks & Controls**. Add a risk under its objective, then add a control and tick the risks it prevents.

## Control tests

1. Open **Control tests**, add a test for a control and choose who does it.
2. Choose **View samples**, then **+ Add sample** for each item you check. Mark it as passed or as an exception.
3. Choose **Edit** on the test, set the result to passed or failed, and write a conclusion.

## Sign-offs

An Admin or a Project Manager opens **Sign-offs** and chooses **Sign Off** for a finished test. Nobody can sign off a test they worked on, not even an Admin. A sign-off by an Admin is marked as an override. If a signed-off test changes later, the sign-off is cancelled and stays in the list with the reason.

## Evidence

1. Open **Evidence**, write a title, choose the control test and pick a file of up to 5 MB.
2. **Download** opens the file. **Replace** puts a new file in its place. **Remove** deletes it, and the history still shows that it was there.

Adding, replacing or removing evidence cancels the sign-off of its test.

## Flags

1. Open **Flags** and choose the control test.
2. Upload `payments.csv`, or both `employees.csv` and `accounts.csv`. Add `vendors.csv` to find unknown vendors. Then choose **Run checks**.
3. **Confirm** each flag that is a real problem, or **Reject** it with a reason.

What each check looks for is in [CSV checks](csv-checks.md). This is ordinary code, not AI.

## Issues

1. Open **Issues** and choose **+ New issue**.
2. Fill in the title and the severity. The other parts can wait: what was found, what the rule says, the cause, the effect and the recommendation.
3. Link the control test it came from, if there is one. If that test failed, **Write a draft with AI** fills in the form for you.
4. Open the issue and choose **+ Add** to give someone an action.
5. When all its actions are done, choose **Close**. You can open it again later.

**Similar issues**, at the bottom of an issue, shows up to three issues with the closest meaning, so you can see what was done before.

## AI drafts

An AI draft is only a suggestion. Read every part, change what is wrong, then choose **Save**. Nothing is saved before that. **Clear draft** or **Go back to the old text** removes it.

If the AI is not available, the page says why, and you write the text yourself.

## Actions

1. The person who has the action chooses **Submit the fix**, writes what they did and adds the proof.
2. An Admin or a Project Manager accepts the fix, or sends it back with a reason. Nobody can accept a fix they submitted.

Before you decide, **Check with AI** can read the proof. It says if the proof looks like enough and why, and marks the words it used. It only suggests: you still accept the fix or send it back.

Late actions are shown in red. People with an email address get one email a day about their open actions that are late or due within 3 days.

## Report

The **Report** page shows how far the audit is. An Admin or a Project Manager writes the summary there. **Write a draft with AI** can write the first version. To point to a record, write its reference, such as [T1], [I2] or [A3].

- **Download Word** gives the audit report, with the summary first.
- **Download Excel** gives all the tables, one on each sheet.

## History

The **History** page shows who changed what and when, with the old and new values. Nothing disappears: only evidence can be deleted, and the history still shows who added it and who deleted it.

## Search

Open `/search` and type one or more words. It finds records in all your projects that contain every word. Choose a result to open its page.

## AI run log

Open `/ai-runs` to see the latest 100 times someone used the AI: who, when, which feature, if it worked, and what a person did with the draft. A Business User cannot see it.

## Good to know

- You cannot sign off a test you worked on, even as an Admin.
- If someone changes a signed-off test, its samples or its evidence, the sign-off is cancelled and the test needs a new one. The old sign-off stays in the history, with the reason.
- "Not found" can also mean that the record belongs to another organization.
