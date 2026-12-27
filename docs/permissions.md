# Role and Permission Matrix

This document describes the permissions enforced by Django.
The source of truth is `accounts/permissions.py`.

## 1. Roles

- **Admin:** Manages projects and audit activities.
- **Project Manager:** Manages projects and audit activities, signs off control tests, and reviews actions.
- **Auditor:** Performs audit activities but cannot manage projects or sign off tests.
- **Viewer:** Read-only access.
- **Business User:** Accesses only their assigned actions and related issues.

## 2. Permission Matrix

| Resource | Admin | Project Manager | Auditor | Viewer | Business User |
|---|---|---|---|---|---|
| Project Type | View, Create, Edit | View | View | View | None |
| Project | View, Create, Edit | View, Create, Edit | View | View | None |
| Objective | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | None |
| Risk | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | None |
| Control | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | None |
| Control Test | View, Create, Edit, Sign-off | View, Create, Edit, Sign-off | View, Create, Edit | View | None |
| Sign-off | View | View | View | View | None |
| Sample | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | None |
| Evidence | View, Create, Edit, Delete | View, Create, Edit, Delete | View, Create, Edit, Delete | View | None |
| Flag | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | None |
| Issue | View, Create, Edit | View, Create, Edit | View, Create, Edit | View | Own related issues |
| Action | View, Create, Edit, Submit, Review | View, Create, Edit, Submit, Review | View, Create, Edit, Submit | View | Own actions: View, Submit |
| User | View | View | View | View | None |
| History Entry | View | View | View | View | None |

## 3. Important Restrictions

1. Only Admin, Project Manager and Auditor can delete evidence.
2. Other audit records cannot be deleted, preserving audit history.
3. Only Admin and Project Manager can sign off control tests.
4. Only Admin and Project Manager can review actions.
5. Nobody, including an Admin, can sign off a test they performed or a test where they recorded a result or conclusion in the test or its samples.
6. Admin overrides must be recorded as `admin_override` and shown in history and reports.
7. Business Users can only access their own actions and issues connected to those actions.
8. Business Users can submit their own action fixes.
9. Permissions not explicitly granted are denied.
10. Django enforces permissions on the backend. Frontend button visibility is not a security boundary.
11. Access requires the user to belong to an organization.
12. Changing a signed-off test or anything inside it, including results, conclusions, samples, evidence or accepted AI suggestions, cancels its sign-off.
## 4. Source of Truth

The implementation is maintained in:

- `accounts/permissions.py`
- `accounts/services.py`

Any change to the permission rules must be reflected in this document.
