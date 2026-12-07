---
name: api-contract
description: Design and verify backend APIs with explicit request/response schemas, accurate HTTP status codes, safe migrations, idempotency, and structured error handling. Use when adding or modifying service endpoints.
---

# Backend API Contract

APIs are long-lived contracts. Changes must be explicit, predictable, backward-aware, and testable across language stacks (Python, C#/.NET, TypeScript, Go).

## Workflow

1. **Define Explicit Schemas First**
   - Specify request params, headers, payload types, nullability, bounds, and response shapes explicitly (OpenAPI, Pydantic, Zod, DTOs, Protobuf).
   - Reject unknown/invalid payloads early at the API boundary—never let malformed data leak into domain logic.
2. **Use Accurate Status Codes & Error Envelopes**
   - Return semantically accurate codes (`200`/`201`/`204`, `400`/`422` validation, `401`/`403` auth, `404` missing, `409` conflict, `429` rate limit, `5xx` server fault).
   - Return one consistent, machine-readable error format (`code`, `message`, optional field `details`, `request_id`) without leaking stack traces or internal SQL/paths.
3. **Design for Idempotency & Concurrency**
   - Keep `GET`/`HEAD` read-only and side-effect free; keep `PUT`/`DELETE` idempotent.
   - For state-creating `POST` operations prone to client retries (payments, jobs, webhook ingestion), support idempotency keys or unique constraints with clear `409`/replay semantics.
4. **Plan Safe Schema & DB Migrations**
   - Prefer additive, backward-compatible changes (expand -> migrate -> contract) before dropping or renaming fields/columns.
   - Verify migrations are repeatable and test upgrade (and rollback or forward-fix strategy) against a clean database.

## Hard Gates

- **No silent contract breaks:** Never rename/remove response fields, tighten validation, or change status codes without versioning or an explicit migration note.
- **No `200 OK` wrapping failures:** Never return HTTP `200` with `{"error": ...}` for failed operations.
- **No unvalidated auth or ownership:** Verify authentication and resource-level authorization on every non-public endpoint.

## Checklist

- [ ] Request and response schemas explicitly defined and validated at boundary.
- [ ] Status codes and structured error envelope tested for invalid/missing/unauthorized cases.
- [ ] Retry/idempotency behavior defined for mutating endpoints.
- [ ] Database/contract migrations tested and backward-compatibility impact documented.
- [ ] Integration tests cover both happy path and failure contracts.
