---
id: "<CFn> — <Short Epic Title>"
type: epic
status: backlog            # backlog | active | on-hold | done
owner: "@me"
created: YYYY-MM-DD
tags:
  - epic
  - cf/<n>
---

> **Template:** Epic. Never assigned to a single sprint — an Epic is a major business outcome realised across several **Features**.

# <CFn> — <Short Epic Title>

One- or two-sentence statement of the **strategic outcome** this Epic delivers. What problem does it solve for the researcher/project, and what does "done" look like at the broad level?

## Business Context
> **As a** <role / stakeholder>
> **I want to** <high-level capability>
> **So that** <strategic benefit / outcome>

## Key Results
Achievable, measurable signals that the Epic's outcome is being reached (OKRs):

- [ ] <Key Result 1>
- [ ] <Key Result 2>
- [ ] <Key Result 3>

## Features
The Features that decompose this Epic. Each Feature maps to a git branch and groups one or more User Stories.

| Feature | Branch | User Stories | Status |
|---|---|---|---|
| [[<FEAT-xxx>]] | `feat/<slug>` | [[<CFn-001>]], [[<CFn-002>]] | backlog |
| ... | ... | ... | ... |

## Scale / Rule of thumb
- **Too big** to finish in one sprint → broken down into Features below.
- An Epic is complete when **all its constituent Features are done and the value is realised**.

## Notes / Decisions
- <design constraints, cross-epic dependencies, decisions affecting multiple features>
