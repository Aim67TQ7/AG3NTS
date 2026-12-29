# AG3NTS

[![checks](https://github.com/Aim67TQ7/AG3NTS/actions/workflows/ci.yml/badge.svg)](https://github.com/Aim67TQ7/AG3NTS/actions/workflows/ci.yml)

A studio for building business-process agents that a manufacturer can actually trust: each agent has one job, hands work to the next through a durable record, and cannot act on a live system until a person has approved it.

It is built around a problem I kept running into in manufacturing back offices. Order confirmations, supplier invoices and purchasing mail arrive as PDFs in shared mailboxes. Automating that work is easy to demo and hard to run, because the failure that matters is quiet: an agent posts a wrong price to the ERP and nobody sees it until month-end.

AG3NTS treats that as a design constraint instead of a prompt-engineering problem.

> All company names, mailboxes, hosts and project references in this repository are fictional placeholders. The application was developed against a real deployment; the public source has been scrubbed of customer data and infrastructure details.

## Design decisions

**One agent, one responsibility.** Every agent declares exactly one of nine capabilities: `DOC`, `READ`, `MAP`, `RULE`, `CLASS`, `ROUTE`, `COMMS`, `WRITE` or `REASON`. An agent that parses a document cannot also write to the ERP. Small agents are easier to test, and a failure points at one place.

**Six functions per agent.** Each definition fills in Trigger, Input, Execute, Output, Error and Verify. Error handling and verification are part of the contract, so they cannot be skipped. See [`catalog/agent-options.json`](catalog/agent-options.json).

**Agents exchange records, not messages.** A handoff is a durable, schema-validated record with a status. If a step fails, the record is still there, the run can be replayed, and a reviewer can see exactly what the next agent would have received. See [`guides/flux-record-bindings.md`](guides/flux-record-bindings.md).

**Four separate decisions.** Proposing a change, approving a resource, publishing a definition and activating execution are different actions with different permissions. An AI client can propose a whole workflow; it cannot turn it on. Drafts stay in `TEST` with execution off.

**Atomic change sets.** An AI client proposes related agents, schemas, rules and connections as one change set over MCP. A person reviews one diff and applies all of it in a single database transaction, or none of it. See [`docs/MCP-V2.md`](docs/MCP-V2.md).

**Rules fail closed.** The rule language supports explicit tolerances, date windows and per-line matching against a baseline (for example, acknowledgment lines against purchase-order lines). Missing values, duplicate keys and malformed numbers fail the check; nothing is inferred. See [`app/rule_language.py`](app/rule_language.py).

**The sandbox cannot reach anything.** Sample validation runs in a separate process with no adapters, no inherited credentials, sockets disabled, and CPU, time and memory limits. See [`app/sample_sandbox.py`](app/sample_sandbox.py).

**Secrets never enter a design.** Agents reference credentials by ID. Drafts, change sets and MCP responses are checked for secret-bearing keys before they are stored or sent, and the database rejects them again independently.

**Tenant isolation lives in the database.** Requests carry the user's own token; row-level security decides access. The API holds no service credential that could bypass it.

More detail: [workflow governance](docs/WORKFLOW-GOVERNANCE.md) · [portable workflow JSON](docs/workflow-json.md) · [design system](docs/design-system.md)

## Architecture

| Directory | Contents |
| --- | --- |
| `app/` | FastAPI backend: authentication, builder, MCP server, validation, runtime, human review |
| `flux_harness/` | Bounded execution harness: host-fixed tool allowlist, cost ceiling, approval checks |
| `web/` | React and TypeScript frontend: workflow canvas, agent library, review queue |
| `catalog/`, `guides/` | Capability catalog, governance rules and builder guidance |
| `migrations/`, `sql/` | Incremental PostgreSQL migrations and row-level-security policies |
| `tests/` | Unit, acceptance and PostgreSQL integration tests |
| `deploy/` | Example Docker Compose, proxy checks and a mail bridge |

## Run the tests

Requires Python 3.12, Node.js and pnpm.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pnpm --dir web install --frozen-lockfile
pnpm --dir web run build
python -m unittest discover -s tests -q
```

The integration suite uses an isolated in-process PostgreSQL (PGlite) with synthetic fixtures. It needs no mail or ERP access.

```sh
pnpm --dir tests/postgres install --frozen-lockfile
python -m unittest discover -s tests/integration -q
```

## Run the application

Copy `.env.example` to `.env`, set `FLUX_SUPABASE_URL` and `FLUX_SUPABASE_PUBLISHABLE_KEY` for your own Supabase project, and load the file into the environment (Uvicorn does not load it for you).

```sh
uvicorn app.main:app --host 127.0.0.1 --port 8496
```

## Status and limitations

This is the source of a working application, not a one-command installer.

- The included migrations are incremental. They assume an existing schema with authentication, tenant and company tables, so a fresh database needs bootstrapping first.
- Mailbox, ERP and messaging adapters need real credentials and their own certification. A healthy service or a saved draft does not prove an integration works.
- Model-backed drafting is optional and off by default. It needs a provider key, an approved model, verified prices and a cost ceiling.
- Parts of the frontend are dense and still need the same formatting pass the Python code has had.
