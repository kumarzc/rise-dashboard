# Kaitiaki — Project overview

| Field | Value |
|-------|--------|
| **Name** | Project Kaitiaki |
| **Key / prefix** | `Kaitiaki` / JIRA `KAI` |
| **Domain** | Media / privacy operations (marketing opt-out) |
| **Client type** | Internal — Privacy Office of a NZ media group (fictionalised as Trident Media in the source mini-case) |
| **Software type** | Internal agentic workflow + operator console (not a consumer app) |
| **Methodology** | Scrum, 2-week sprints, AI CoE squad |
| **Team size** | 10 named, 9.2 FTE |
| **Start / end** | 8 June 2026 – 4 December 2026 |
| **As of** | 6 September 2026 (Sprint 7 of 13) |
| **Budget** | NZD 500,000 authorised · YTD 244,800 · EAC 499,200 |
| **Tech stack** | React, Node.js 20, PostgreSQL 16, n8n Enterprise (self-hosted), in-VPC classifier, AWS ap-southeast-2 (Auckland), HashiCorp Vault, Microsoft Graph |
| **RAG** | Amber |

## Problem

Trident’s products (nzNews, nzRadio, nzVideo; 3 million SSO users) collect marketing opt-in at registration. Under the Privacy Act 2020, a requester emails `privacyoffice@trident.co.nz` to opt out. The office has 30 days to make sure **no** business unit still mails them. Today that is a five-phase spreadsheet-and-chase across 15 BU champions. Cycle time is weeks.

## Solution

An intake model qualifies the mailbox and extracts identity X; an orchestrator fans work to n8n (and RPA) agents per BU; each agent returns `DELETED`, `CROSSED`, or `NA`; the Privacy Office reviews a draft reply (human-in-the-loop) and sends. Phase 3 chasing is designed out.

## Outcome stance (interim)

On budget. Calendar at risk for M3 Beta (9 Oct) because of a wrong-BU Salesforce write and a CRM freeze. Quality Amber: classifier false positives and one Highest-severity UAT defect. Full write-up: [Kaitiaki_outcome_summary.md](Kaitiaki_outcome_summary.md).
