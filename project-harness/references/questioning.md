# Requirements clarification: staged grilling

## Goal

Turn an ambiguous project request into confirmed product and engineering decisions without forcing the user to answer every implementation detail up front.

## Stage 1: ask only high-impact questions

Ask in small batches, preferably one coherent batch at a time:

1. What problem is being solved, for whom, and what is the primary user flow?
2. What is the MVP, and what is explicitly out of scope?
3. What platforms, environments, integrations, data sources, and delivery constraints apply?
4. What must be true for acceptance? Include observable behavior, quality, performance, security, and compatibility requirements.
5. What are the deadlines, budget/resource limits, and risk priorities?
6. Which decisions are already fixed, and which can the implementer choose?

Do not ask questions whose answers cannot affect the current plan. If a question concerns a remote feature, schedule it as an investigation task unless it blocks architecture or safety.

## Decision classes

Record each unresolved point as one of:

- **Confirm first**: product behavior, public API, persistence, security/privacy, irreversible migration, cost, or architecture.
- **Assumption allowed**: reversible internal naming, local test layout, non-public implementation detail. Record the assumption and its impact.
- **Investigation task**: uncertainty that needs a prototype, benchmark, dependency check, or external environment.
- **Deferred**: relevant later, but not needed for the current slice.

## Stop condition

Stop questioning and summarize when:

- the project purpose and primary flow are clear;
- the MVP and non-goals are explicit;
- constraints and acceptance are testable enough to plan;
- high-impact choices have an owner and decision status;
- remaining unknowns are assumptions, investigations, or deferred items.

Ask for confirmation of the summary before writing durable plans when the user has not already confirmed it.

## Change control

Repeat a focused grilling pass when a new request changes scope, public behavior, data shape, architecture, or acceptance. Do not restart the entire discovery interview for a local bug fix.
