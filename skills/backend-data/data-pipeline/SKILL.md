---
name: data-pipeline
description: Build reproducible data pipelines with strict schema validation, explicit incomplete/skip policies instead of silent imputation, and idempotent runs. Use for ETL, ingestion, feature generation, or dataset preparation.
---

# Data Pipeline Hygiene

Silent data corruption is harder to detect than a crash. Pipelines must validate aggressively, make missing-data decisions explicit, and produce identical outputs on rerun.

## Workflow

1. **Validate Input & Output Schemas**
   - Enforce expected column/field names, types, nullability, units, encoding (UTF-8), and primary-key uniqueness at ingestion and before writing outputs.
   - Fail fast on structural schema drift instead of coercing bad values silently.
2. **Define an Explicit Incomplete / Skip Policy**
   - Decide upfront what happens to missing, malformed, or out-of-range records: **fail**, **quarantine/dead-letter**, or **explicitly skip with counter + reason**.
   - Never silently impute missing values (`0`, `""`, mean/median, forward-fill) inside a generic ingestion step; if imputation is required for modeling, apply it explicitly inside a versioned transform fitted on train only.
3. **Guarantee Idempotent, Atomic Runs**
   - Re-running the pipeline for the same input/partition must yield the exact same state without duplicate rows.
   - Write outputs to a temporary path/staging table and atomically rename/swap or upsert by deterministic key on success.
4. **Preserve Reproducibility & Audit Counts**
   - Log input source/version, rows read, rows written, rows skipped/quarantined (broken down by reason), and output checksum/path.
   - Pin sorting, timezone normalization (UTC), and random seeds so runs are reproducible across machines.

## Hard Gates

- **No silent imputation or coercion:** Dropping rows or filling defaults without explicit policy and logged counts is a blocker.
- **No partial corrupt outputs:** A failed mid-run write must not leave half-written target files looking valid.
- **No unversioned mutation in place:** Keep raw source data immutable; write derived artifacts to separate versioned paths/tables.

## Checklist

- [ ] Input and output schemas validated with clear failure messages.
- [ ] Missing/malformed record policy (fail, quarantine, or explicit skip) implemented and logged.
- [ ] Running the same job twice produces identical, duplicate-free outputs.
- [ ] Atomic write/commit pattern prevents partial output corruption.
- [ ] Row-count reconciliation (`read == written + skipped + quarantined`) verified in tests.
