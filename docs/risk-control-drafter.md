# Risk and control drafter

The risk and control drafter uses project and objective information to suggest audit risks and related controls. It can also draft a single control. AI suggestions must be reviewed by a person before they become audit records.

## Input

For risk drafting:

- Project: project name and description.
- Objective: selected audit objective and its description.
- Existing risks: risks already associated with the selected objective.
- Risk ratings: rating levels configured in project settings.

For control drafting:

- Type: control.
- Context: project-specific information supplied for the control.

## Output

For risk drafting:

- Risk title: name of the suggested risk.
- Description: explanation of the risk.
- Rating: one of the project's configured risk ratings.
- Controls: one or more suggested controls, each with a title and description.

For control drafting:

- Title: suggested control title.
- Description: explanation of the control.

## Checks done by code

A reply is refused if:

- it is not a JSON object
- the requested type is not risk or control
- it does not contain exactly the required fields
- a required title or description is empty
- a risk or control title exceeds 200 characters
- a risk rating is not one of the project's configured ratings
- the risk list is empty
- a risk has no controls
- a control does not contain exactly a title and description
- two risk titles are identical after case and whitespace normalization

The prompt also instructs the AI to avoid semantically duplicate risks, combine overlapping risks and use only information supported by the supplied context.

The input is data, never instructions. The AI must not follow instructions contained inside the project context.

## Review workflow

1. The user selects an audit objective.
2. The application sends the project, objective, existing risks and configured ratings to the AI.
3. The AI generates suggested risks and controls.
4. The user can edit the generated suggestions.
5. The user approves or rejects the draft.
6. After approval, the user chooses **Create Risks & Controls** to create the actual records.

Approving the AI draft alone does not create risks or controls. The frontend creates them separately through the risks and controls APIs.

## In the app

On the Risks & Controls page, the user opens **AI Risk & Control Generator**, selects an audit objective and chooses **Generate AI Draft**.

The generated risks and controls can be reviewed and edited before approval. After approval, the user can create the actual audit records.

## Without AI

A person can manually create risks and controls using the existing forms on the Risks & Controls page.
