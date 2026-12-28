# RMT Master Definition

## Authority

This document is the authoritative source for the identity, purpose, architectural principles, direction, and Core-versus-domain boundaries of the RMT Platform.

Conflicting historical descriptions of RMT are obsolete as definitions. They may remain as historical records, but they must not override this document.

## RMT Identity and Purpose

**RMT is a platform for running and managing different applications from one
place, whatever they run on.** Applications are modules; the platform knows
each one's identity, runs it, checks its health and holds its configuration.
This restores the founding architecture
([RMT Platform Core v0.2](../projects/homelab-control-center/docs/architecture/RMT-Platform-Core-v0.2.md),
2026-07-28), by owner decision on 2026-12-27.

- **Docker is one way to run an application, never the basis of the platform.**
  Ordinary operating-system services, virtual machines and cloud hosts are
  equal alternatives. RMT must be useful on a computer without Docker.
- **Governance serves the applications; it is not the purpose of the platform.**
  Starting, stopping or changing an application goes through one controlled
  path, so that it is allowed, recorded and checked:
  **Understand → Decide → Govern → Authorize → Execute → Verify → Learn**
- **RMT stands for Run, Monitor, Track** (owner decision 2026-12-28).
  "Risk-Mitigated Transactions", added on 2026-09-11, is no longer its
  definition. Where older documents use it, it
  describes the governance part only.

## RMT Core

The RMT Core is domain-agnostic. Its responsibilities are the general control, intelligence, governance, authorization, execution, verification, learning, audit, and platform-management concerns required to operate governed capabilities.

The Core must remain reusable across domains. Domain concepts, domain rules, domain workflows, and domain-specific products must not be embedded into the Core merely because a particular domain is an early or important use case.

## Core and Domain Boundaries

Banking Risk Management, language learning (Parlez), Budget Control, AI Agent Governance, IT/Cloud Operations, and future domains are applications or capabilities built on top of RMT. They are not reasons to make the RMT Core domain-specific.

These capabilities may be implemented as products, domain modules, integrations, adapters, or applications that consume the RMT Core’s common layer and contracts.

## Controlled Self-Management and Evolution

RMT is designed for controlled self-management and controlled evolution.

Self-evolution means controlled change through:

**Governance → Risk Assessment → Authorization → Execution → Verification → Audit**

It does not mean uncontrolled self-modification. Changes to RMT, its operation, or its capabilities must remain subject to explicit control, evidence, authorization, and verification.

## Finite Core Target State

The RMT Core must have a finite Target State. The Core must not become an indefinitely expanding architecture.

Remaining Core development must be derived from the Target State and expressed as finite milestones. Each milestone must have an explicit Definition of Done and must be validated against the intended Core responsibility.

New ideas must be classified before they are treated as Core work:

- required for Target State;
- above-Core/domain capability;
- future backlog; or
- unnecessary.

Only ideas required for the finite Target State belong in remaining Core development. Ideas in the other categories must not expand the Core by default.

## Target Direction

RMT Core development continues until the finite Target State is reached and the platform passes platform validation. At that point, the Core enters **Platform Freeze**.

After Platform Freeze, future growth occurs through products, domain modules,
integrations, adapters, and applications built on top of RMT. Following the sole
final domain-compatibility amendment accepted on 2026-09-15, the owner closed the
amendment procedure permanently: no future Core amendment, freeze deviation, Core
milestone, or C08 is admissible. A capability or domain that cannot comply with
the frozen contracts does not belong to RMT and must be kept outside RMT, deferred,
or rejected.

## Governing Rule

This document governs RMT identity, purpose, architectural principles, direction, and Core-versus-domain boundaries. It is the reference against which RMT proposals, implementation decisions, milestone classification, and future descriptions must be evaluated.
