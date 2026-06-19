This reference lists Workshop commands, project actions, editor tasks, wiki checkout rules, and AI agent workflow files for contributors to the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Execution boundary](#execution-boundary)**<br><sub>Host, editor, agent, and Workshop roles</sub><br>
- **[Lifecycle commands](#lifecycle-commands)**<br><sub>Workshop launch, refresh, and inspection commands</sub><br>
- **[Project actions](#project-actions)**<br><sub>Named actions exposed by Workshop</sub><br>
- **[Editor tasks](#editor-tasks)**<br><sub>Committed VS Code and Zed task names</sub><br>
- **[Wiki checkout policy](#wiki-checkout-policy)**<br><sub>Read, propose, and edit wiki content</sub><br>
- **[Agent workflow files](#agent-workflow-files)**<br><sub>Roles, templates, examples, and constraints</sub><br>
- **[Verification matrix](#verification-matrix)**<br><sub>Recommended checks for common change types</sub><br>
- **[Local helper files](#local-helper-files)**<br><sub>Ignored local wrappers and notes</sub><br>

</details>

---

<a name="execution-boundary"></a>

## Execution boundary

| Component | Location | Responsibility |
| --- | --- | --- |
| Editor | Linux host, WSL2 environment, or macOS Linux VM | File editing and terminal access. |
| AI agent | Same environment as the editor | Repository-aware assistance using `AGENTS.md`. |
| Workshop container | LXD-managed project container | Builds, tests, lint checks, snap installation, and smoke checks. |
| Wiki checkout | Optional `.wiki/` subdirectory | Current documentation context from the separate wiki repository. |
| Host Multipass VM | Outside Workshop | Ubuntu Core and external runtime validation when required. |

Project tools such as `npm`, `snapcraft`, `bats`, `shellcheck`, and `yamllint` are run through Workshop actions, not directly on the host.

---

<a name="lifecycle-commands"></a>

## Lifecycle commands

| Command | Purpose |
| --- | --- |
| `workshop launch snap-pi-hole` | Create or start the project Workshop environment. |
| `workshop run snap-pi-hole -- doctor` | Validate the Workshop toolchain. |
| `workshop run snap-pi-hole -- context` | Print repository state and available actions. |
| `workshop refresh snap-pi-hole` | Refresh the environment after `workshop.yaml` or toolchain changes. |

---

<a name="project-actions"></a>

## Project actions

| Action | Purpose |
| --- | --- |
| `doctor` | Check required tools, snap Chromium, Snapcraft, npm tooling, and common utilities. |
| `context` | Show repository state and action metadata. |
| `lint` | Run project lint checks. |
| `shellcheck` | Run ShellCheck over intended shell files. |
| `yamllint` | Validate intended YAML files. |
| `test` | Run project tests. |
| `deps-js` | Install dashboard JavaScript test dependencies. |
| `lint-js` | Run JavaScript lint checks. |
| `format-check` | Check dashboard formatting. |
| `test-jsdom` | Run dashboard logic tests. |
| `test-playwright-snap` | Run dashboard Playwright tests with snap Chromium. |
| `build` | Build the snap with Snapcraft. |
| `install` | Install the locally built snap for runtime testing. |
| `smoke` | Run smoke checks against the installed snap. |
| `logs` | Show snap logs. |
| `debug` | Run diagnostic commands for the installed snap. |
| `coverage` | Generate test coverage where configured. |
| `clean` | Remove generated build state. |
| `uninstall` | Remove the locally installed snap. |

Action invocation format:

```bash
workshop run snap-pi-hole -- <action>
```

---

<a name="editor-tasks"></a>

## Editor tasks

| Task | Available in | Purpose |
| --- | --- | --- |
| `Workshop: Open Check` | VS Code | Report missing or stale Workshop setup when the folder opens. |
| `Workshop: Launch` | VS Code, Zed | Run `workshop launch snap-pi-hole`. |
| `Workshop: Doctor` | VS Code, Zed | Run `workshop run snap-pi-hole -- doctor`. |
| `Workshop: Refresh` | VS Code, Zed | Run `workshop refresh snap-pi-hole`. |
| `Workshop: Context` | VS Code, Zed | Run `workshop run snap-pi-hole -- context`. |
| `Workshop: Test` | VS Code, Zed | Run `workshop run snap-pi-hole -- test`. |
| `Workshop: Lint` | VS Code, Zed | Run `workshop run snap-pi-hole -- lint`. |
| `Workshop: Deps JS` | VS Code, Zed | Run `workshop run snap-pi-hole -- deps-js`. |
| `Workshop: Test JSDOM` | VS Code, Zed | Run `workshop run snap-pi-hole -- test-jsdom`. |
| `Workshop: Test Playwright Snap` | VS Code, Zed | Run `workshop run snap-pi-hole -- test-playwright-snap`. |
| `Workshop: Lint JS` | VS Code, Zed | Run `workshop run snap-pi-hole -- lint-js`. |
| `Workshop: Format Check` | VS Code, Zed | Run `workshop run snap-pi-hole -- format-check`. |
| `Workshop: Build` | VS Code, Zed | Run `workshop run snap-pi-hole -- build`. |
| `Workshop: Install` | VS Code, Zed | Run `workshop run snap-pi-hole -- install`. |
| `Workshop: Smoke` | VS Code, Zed | Run `workshop run snap-pi-hole -- smoke`. |
| `Wiki: Pull Latest` | VS Code, Zed | Run `git -C .wiki pull --ff-only`. |
| `Wiki: Status` | VS Code, Zed | Run `git -C .wiki status --short`. |
| `Wiki: Diff` | VS Code, Zed | Run `git -C .wiki diff`. |

---

<a name="wiki-checkout-policy"></a>

## Wiki checkout policy

The latest documentation lives in the separate `snap-pi-hole.wiki` repository. A standard clone of the main `snap-pi-hole` repository does not create `.wiki/`.

Clone the wiki only when current documentation context is required:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

Pull the latest wiki content before reading it:

```bash
git -C .wiki pull --ff-only
```

Use one documentation mode for each change:

| Mode | Use when | Output |
| --- | --- | --- |
| `read-only context` | A code change needs current documentation context for planning or review. | Pull `.wiki/`, read the required files, and make no wiki edits. |
| `wiki update proposal` | A contributor change requires user-facing documentation updates. | Include proposed wiki changes in the agent response using `.agents/templates/wiki-update-proposal.md`. |
| `direct wiki edit` | A maintainer explicitly assigns wiki edits and has wiki push access configured. | Edit `.wiki/`, run wiki checks, and commit from inside `.wiki/` separately. |

Main repository commits do not include `.wiki/` changes.

---

<a name="agent-workflow-files"></a>

## Agent workflow files

| File or value | Purpose |
| --- | --- |
| `AGENTS.md` | Repository instruction source for AI coding agents. |
| `.agents/README.md` | Overview of the planner, implementer, and reviewer workflow. |
| `.agents/roles/architect.md` | Planning role that inspects the repository and writes one implementation packet. |
| `.agents/roles/implementer.md` | Worker role that applies the packet, runs listed checks, and stops at blockers. |
| `.agents/roles/reviewer.md` | Review role that checks the diff, scope, and verification results. |
| `.agents/templates/model-selection.md` | Capability-based model assignment template for multi-model work. |
| `.agents/templates/implementation-packet.md` | Required task packet structure for delegated implementation. |
| `.agents/templates/review-report.md` | Review output structure for delegated work. |
| `.agents/templates/blocker-report.md` | Stop report structure when a worker cannot complete a packet. |
| `.agents/templates/wiki-update-proposal.md` | Proposal structure for documentation updates that should not edit `.wiki/` directly. |
| `.agents/examples/dashboard-js-change.md` | Example packet for dashboard JavaScript changes. |
| `.agents/examples/snap-runtime-change.md` | Example packet for snap runtime changes. |
| `.zed/settings.json` | Project-level Zed configuration that can set `"custom_instructions": "AGENTS.md"`. |
| Global editor settings | Location for API keys and provider configuration. |
| `workshop run --env <KEY>=<VALUE> snap-pi-hole -- <action>` | Runtime environment value passing for Workshop actions. |

The supported loop uses a planning thread, a bounded implementation thread, and a review thread. The planner chooses scope and verification, the worker edits only the listed files, and the reviewer treats the worker output as a pull request.

Role selection is provider-neutral. Choose models from an explicit list supplied by the developer, the IDE model picker, an agent CLI, an inline assistant, a model gateway, or a local runtime. Do not inspect secrets or private provider configuration to infer model access. If model availability is unknown, use a single-agent flow and ask the developer for the available model list before delegation.

---

<a name="verification-matrix"></a>

## Verification matrix

| Change type | Focused verification | Broader verification |
| --- | --- | --- |
| Shell runtime or helper | `workshop run snap-pi-hole -- test tests/unit/<file>.bats` | `workshop run snap-pi-hole -- lint` |
| Snap hook | `workshop run snap-pi-hole -- test tests/unit/hooks.bats` | `workshop run snap-pi-hole -- lint` |
| Snapcraft metadata | `workshop run snap-pi-hole -- test tests/unit/snapcraft-schema.bats` | `workshop run snap-pi-hole -- build` |
| Dashboard JavaScript | `workshop run snap-pi-hole -- deps-js` and `workshop run snap-pi-hole -- test-jsdom` | `workshop run snap-pi-hole -- lint-js` and `workshop run snap-pi-hole -- format-check` |
| Snap runtime behavior | Focused BATS test | `workshop run snap-pi-hole -- build`, `workshop run snap-pi-hole -- install`, and `workshop run snap-pi-hole -- smoke` |
| Wiki context only | `git -C .wiki pull --ff-only` | No wiki edits |
| Wiki update proposal | Review the proposal against current `.wiki/` content | No wiki commit |
| Direct wiki edit | `git -C .wiki status --short` and relevant `.wiki/.hooks` checks | Separate `.wiki/` commit and push |

---

<a name="local-helper-files"></a>

## Local helper files

| Path | Purpose |
| --- | --- |
| `.workshop-local/` | Ignored directory for personal wrappers, aliases, prompt fragments, notes, and temporary experiments. |
| `.workshop-local/run.sh` | Optional local wrapper around Workshop actions. |
| `.workshop-local/last-context.txt` | Optional local capture of Workshop context output. |

Workshop does not merge alternate local Workshop definition files from `.workshop-local/`. Shared SDKs, mounts, connections, and actions belong in `workshop.yaml`.
