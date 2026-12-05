# Integrating Module 3 with Modules 1, 2, and 4

This guide proposes service contracts for team discussion; it does not change
or assume the internal implementation of Modules 1, 2, or 4. Coordinate field
ownership, authentication, API routing, and the eventual PostgreSQL design
with the team before connecting real business data. PostgreSQL integration is
pending agreement.

## Module 3 interface

The dashboard/API currently provides:

- `POST /api/module3/decision` — accepts lead identifiers, 13 model features,
  estimated cost, and expected revenue; returns conversion probability,
  profitability, decision score, priority, next-best action, and SHAP
  explanation.
- `POST /api/module3/explain` — returns positive and negative SHAP
  contributions for the `converted = 1` output.
- `GET /api/module3/sample-leads` — returns CSV-backed synthetic demo leads.
- `GET /api/module3/metrics` — returns the supplied synthetic holdout metrics.

Use the exact request schema and field ranges in
[API_DOCUMENTATION.md](./API_DOCUMENTATION.md). `sample-leads` and its data
must remain a development/demo fallback; it is not a substitute for a real
inter-module data contract.

## Suggested hand-offs

### Module 1 → Module 3: lead intake

Module 1 could send a lead for assessment after collecting or validating
required information. It should provide stable `lead_id` and `client_id`
identifiers, the 13 numeric factors, and estimated project cost and revenue.
Missing or out-of-range values should be resolved upstream or surfaced as
validation errors; Module 3 rejects missing/invalid request fields rather than
silently inventing values.

### Module 2 → Module 3: enrichment

If Module 2 owns research, scoring, or other enrichment, agree which component
owns each model input and how refreshed values reach the decision endpoint.
Map its output explicitly to Module 3's named factors and their 0–100 ranges
where applicable. Avoid double-counting the same underlying evidence in
multiple factors. Model input thresholds and mappings require validation with
the team using appropriate business data.

### Module 3 → Module 4: decision support

Module 4 could consume the decision response to display or route priority,
profitability, next-best action, and explainability details. Keep the
recommendation distinct from a human decision: this Module 3 dashboard
separately records `approve`, `modify`, or `reject` in browser local storage.
That local-only manager choice is not currently exposed as an API or persisted
to a shared database. If Module 4 needs it, agree on a durable, authenticated
manager-decision contract and audit trail before implementation.

## Integration checklist

- Agree which module is authoritative for lead/client identifiers and each
  input factor.
- Agree sync vs. async call flow, retries/timeouts, auth, and API versioning.
- Decide where the shared API gateway and deployment configuration live.
- Do not share browser-local manager decisions as if they were centrally
  persisted.
- Make the data source and model version visible when storing/consuming outputs.
- Do not make automatic approval/rejection decisions from the AI recommendation.
- Replace synthetic demo inputs for business operation only after team review
  and real-world evaluation.
- Resolve PostgreSQL ownership, schema, and migration policy before adding the
  database connection.
