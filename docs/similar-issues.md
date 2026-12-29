# Similar past issues

This finds earlier issues that mean nearly the same as the one being looked at,
even when the words are different. It saves nothing to the audit records.

## How it works

A small embedding model (BAAI/bge-small-en-v1.5) runs on this machine. It turns
each issue's title and condition into a vector, stored in PostgreSQL with
pgvector. The closest three are returned. Groq is not used.

The model is downloaded when the Docker image is built. An issue is embedded
again only after its text changes.

## Endpoint

GET /api/issues/{id}/similar

It returns up to three issues with id, project_id, title, severity and status.
Only issues from the user's own organization that the user may see are returned.
Another organization's issue gives "not found".

## Test set

There are 15 past issues and 15 new ones worded differently, in
ai/tests/similar_issues. These are short, clear examples written by the team, so
real issues may score lower.

Pass mark: the right issue is in the top 3 for at least 80% of queries. Current
scores are in ai/SCORES.md.

Run it with: docker compose exec web python -m scorer.score similar_issues

## Without AI

Use the search page to look for past issues by their words.
