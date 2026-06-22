This reference lists Workshop commands, project actions, editor tasks, wiki checkout rules, and AI agent workflow files for contributors to the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Execution boundary](#execution-boundary)**<br><sub>Host, editor, agent, and Workshop roles</sub><br>
- **[Agent execution policy](#agent-execution-policy)**<br><sub>Workshop confinement and UI modes</sub><br>
- **[Lifecycle commands](#lifecycle-commands)**<br><sub>Workshop launch, refresh, and inspection commands</sub><br>
- **[Project actions](#project-actions)**<br><sub>Named actions exposed by Workshop</sub><br>
- **[Editor tasks](#editor-tasks)**<br><sub>Committed VS Code and Zed task names</sub><br>
- **[Git push boundary](#Git-push-boundary)**<br><sub>Keep pushes outside Workshop and agent execution</sub><br>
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
| Editor | Linux host, WSL2 environment, or macOS Linux VM | File editing, UI integration, and terminal access. |
| Model access | Direct provider, gateway such as OpenRouter, or local runtime | Model availability source. This is separate from the agent surface where the model is used. |
| Agent surface | Zed panel, VS Code panel, Workshop terminal CLI/TUI, OpenCode terminal/TUI, OpenCode desktop, or inline assistant | Planning, editing, and review interface. Shell commands still follow the Workshop execution policy. |
| Workshop container | LXD-managed project container | Agent shell execution, builds, tests, lint checks, snap installation, and smoke checks. |
| `agy` SDK | Workshop-provided Google Antigravity CLI | Optional terminal launcher used by the local `handoff-implementer` helper. Other compliant launchers may be used through manual handoff. |
| Wiki checkout | Optional `.wiki/` subdirectory | Current documentation context from the separate wiki repository. |
| Host Multipass VM | Outside Workshop | Ubuntu Core and external runtime validation when required. |

Project tools such as `npm`, `snapcraft`, `bats`, `shellcheck`, and `yamllint` are run through Workshop actions, not directly on the Linux host. Agent shell commands for this project must enter Workshop.

---

<a name="agent-execution-policy"></a>

## Agent execution policy

This repository supports two agent UI modes under one mandatory execution policy: every shell command an agent runs for this project must enter Workshop. The mandatory policy is defined in `.agents/security/workshop-confinement.md`.

`git clone` your `snap-pi-hole` fork to your Linux host, and run the startup checks in the repository root, before assigning AI agents any work. Use one of these methods to run the startup checks:

Terminal on the Linux host:

1. Open a terminal on the Linux host and change to the `snap-pi-hole` repository root.
2. Run:
   ```bash
   workshop launch snap-pi-hole
   workshop run snap-pi-hole -- doctor
   workshop run snap-pi-hole -- context
   ```

VS Code:

1. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette).
2. Run [`Tasks: Run Task`](https://code.visualstudio.com/docs/debugtest/tasks).
3. Select `Workshop: Launch`.
4. Repeat the task picker steps for `Workshop: Doctor`.
5. Repeat the task picker steps for `Workshop: Context`.

Zed:

1. Open the [Zed Command Palette](https://zed.dev/docs/command-palette).
2. Run [`task: spawn`](https://zed.dev/docs/tasks).
3. Select `Workshop: Launch`.
4. Repeat the task picker steps for `Workshop: Doctor`.
5. Repeat the task picker steps for `Workshop: Context`.

After the startup checks pass:

1. Choose Workshop terminal mode or native panel mode in personal, uncommitted preferences.
2. Provide model access and agent surface details before asking an agent to assign roles.

For the editor procedure, see [IDE and AI agent setup](./How-to:-IDE-and-AI-agent-integration).

| Mode | Use when | Shell command rule |
| --- | --- | --- |
| Workshop terminal mode | An agent will run commands or implement changes, or the user does not want to install AI tooling on the host. | Start the agent from `tools/workshop-shell` in a terminal on the Linux host, or from the `Workshop: Shell` task in VS Code or Zed. |
| Native panel mode | An agent will plan, review, or make small human-steered edits from the editor AI panel. | Install and configure the editor's AI integration on the host. Do not allow arbitrary host shell execution. |

Native panel mode depends on host-side AI tooling, such as the editor's built-in AI feature or an installed AI extension. Workshop terminal mode does not require host-side AI tooling; users can open `Workshop: Shell` from VS Code or Zed and run an agent CLI or TUI inside Workshop.

Native panel raw terminal tools must be disabled, denied, or confirmation-gated unless they run one of these entry points:

- `workshop launch snap-pi-hole`
- `workshop refresh snap-pi-hole`
- `workshop run snap-pi-hole -- ...`
- `tools/workshop-shell`

| Role | Native panel assignment |
| --- | --- |
| Architect | Allowed for planning, reading code, and producing implementation packets when command tools are disabled, denied, or confirmation-gated. |
| Reviewer | Allowed for diff review, scope review, and follow-up packets when command tools are disabled, denied, or confirmation-gated. |
| Implementer | Allowed only on a surface whose shell commands are Workshop-routed. |
| Inline assistant | Allowed for small human-steered edits without autonomous terminal execution. |

OpenCode terminal/TUI is acceptable for Implementer only when it is launched from a terminal on the Linux host with `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`. Treat OpenCode desktop like native panel mode unless its terminal or tool execution is confirmed Workshop-routed.

If a panel cannot enforce Workshop-only shell commands, do not assign it the Implementer role. Use it only for planning or review, then hand the packet to a Workshop terminal-backed agent.

Personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, terminal profile overrides, and editor-specific tool permissions must not be committed. Users choose their UI mode and enforcement details in personal, uncommitted editor or agent preferences.

Git inspection by agents runs inside Workshop, but `git push` does not. AI agents must not push from Workshop, request push credentials, add SSH host keys, update `known_hosts`, or configure Workshop SSH trust. A human maintainer pushes reviewed work from the host editor environment or another maintainer-controlled environment.

When the repository multi-agent workflow is requested, the current planning thread acts as Architect unless it is explicitly running on the selected Implementer model through the selected provider or gateway on the selected Workshop-routed surface from the active model-selection inventory. The Architect may inspect files and produce one implementation packet, but must stop before editing project files, running implementation commands, or applying the packet.

If a role is unknown at launch, the agent acts as Router. The Router may answer read-only repository questions, run a requested verification-only command when the current surface is Workshop-routed, coordinate manual handoffs, or write one Architect brief for implementation-oriented work. A Router thread must not self-escalate to Architect, Implementer, or Reviewer by running a different `agent-role` command.

Implementation starts only in a separate worker thread on the selected Implementer model, provider or gateway, and surface. A platform sub-agent, nested agent, or same-model worker is not a compliant replacement unless it is launched through the configured provider or gateway on the configured Workshop-routed surface.

If the selected Implementer is unavailable, out of credits, or cannot be launched through its configured provider or gateway inside Workshop, delegated implementation is blocked. Return a blocker report and ask the developer whether to update model selection, launch the Implementer later, or explicitly switch to single-agent mode.

Agents must not discover role assignments by inspecting secrets, API keys, provider configuration, account files, local agent server definitions, or private editor settings. The repository can identify Workshop-installed AI SDKs from `workshop.yaml`, but it cannot automatically infer account entitlements, editor panel models, private gateways, inline assistant models, or local runtime configuration.

Contributors provide model access and agent surface details manually when the Router cannot discover them safely from Workshop. Use information visible in the IDE model picker, agent CLI, OpenCode configuration, inline assistant, model gateway, or local runtime.

Users may ask the Router to read `workshop.yaml`, identify installed AI SDKs, probe each SDK with non-secret model discovery commands, and then recommend model and surface assignments for Router, Architect, Implementer, and Reviewer. Use the prompt in [Configure AI agent workflows](./How-to:-configure-AI-agent-workflows) to request recommendations or create the local YAML inventory. The Router must ask the user for model details when an SDK requires authentication, lacks a safe model-listing command, or would consume quota during discovery.

Model access and agent surfaces are separate:

- Model access means direct providers, gateways such as OpenRouter, or local runtime environments.
- Agent surfaces mean Zed panels, VS Code panels, Workshop terminal command-line interfaces/TUIs, OpenCode terminal/TUI, OpenCode desktop, and inline assistants.

A model visible in one surface must not be assumed available in another surface. Each assigned role must name the provider, gateway, or runtime that launches the selected model on the selected surface, and that value must also appear in the surface's `providers_or_gateways` list.

Developers may provide model access and surface details in the prompt, or save personal inventories only under ignored local paths. Use `.agents/local/model-selection.yaml` by default. The alternatives are for existing local conventions or separate personal variants:

- `.agents/local/model-selection.yaml`
- `.agents/models/selection.local.yaml`
- `.agents/models/selection.personal.yaml`

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, or editor-specific tool permissions.

| Role | Selection intent |
| --- | --- |
| Router | First-contact intake role. It classifies requests, answers read-only questions, routes verification-only work, coordinates handoffs, and writes Architect briefs for implementation-oriented work. Use a fast, low-latency model such as GPT-5.5 on Low, or a comparable `agy` model such as Gemini 3.5 Flash (Low). It can inspect `workshop.yaml`, probe Workshop-installed AI SDKs with non-secret model discovery commands, and recommend model and surface assignments. |
| Architect | Strongest planning and deep-reasoning model available on a suitable surface. |
| Implementer | Reliable coding model on a surface whose shell commands are Workshop-routed. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass on a suitable surface. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

The YAML example in `.agents/models/selection.example.yaml` is intentionally comprehensive but not personal. It covers direct providers, OpenRouter, local/open-weight runtime environments, Zed, VS Code, Workshop terminal CLI/TUI, OpenCode terminal/TUI, OpenCode desktop, and inline assistants. It is an example and contract, not a recommendation that every developer has those models.

Example role-assignment request:

```text
Using `.agents/models/selection.md`, `.agents/models/selection.schema.yaml`,
and `.agents/models/selection.template.yaml`, recommend Router, Architect,
Implementer, and Reviewer assignments from the model access and agent surfaces
I provide. Do not inspect secrets, provider configuration, account files,
private settings, local runtime configuration, or editor-specific tool
permissions.
```

Do not describe Zed or VS Code native agent panels as fully secure or automatically confined by the repository alone. If a native panel proposes a raw host shell command, deny it, require confirmation, or switch to Workshop terminal mode.

---

<a name="lifecycle-commands"></a>

## Lifecycle commands

Run lifecycle commands from a terminal on the Linux host. Workshop executes the requested project action inside the Workshop container.

| Command | Purpose |
| --- | --- |
| `workshop launch snap-pi-hole` | Create or start the project Workshop environment. |
| `workshop run snap-pi-hole -- agent-role <role>` | Run the role preflight verification check. Replace `<role>` with `router`, `architect`, `implementer`, or `reviewer`. |
| `workshop run snap-pi-hole -- doctor` | Validate the Workshop toolchain. |
| `workshop run snap-pi-hole -- context` | Print repository state and available actions. |
| `workshop run snap-pi-hole -- shell` | Open an interactive Workshop shell. |
| `workshop refresh snap-pi-hole` | Refresh the environment after `workshop.yaml` or toolchain changes. |
| `tools/workshop-shell` | Enter the shared Workshop shell wrapper for command-running agents. |

---

<a name="project-actions"></a>

## Project actions

| Action | Purpose |
| --- | --- |
| `agent-role` | Verify agent's model, provider or gateway, surface (e.g. `workshop_terminal_cli_tui`), and allowed behavior. The Router role can use a surface-agnostic fallback when no model-selection file exists. |
| `doctor` | Check required command-line tools, Snapcraft, snapd, npm tooling, and common utilities. |
| `context` | Show repository state and action metadata. |
| `shell` | Open a Workshop shell for command-running agents and interactive inspection. |
| `lint` | Run project lint checks. |
| `shellcheck` | Run ShellCheck over intended shell files. |
| `yamllint` | Validate intended YAML files. |
| `test` | Run project tests. |
| `deps-js` | Install dashboard JavaScript test dependencies. |
| `lint-js` | Run JavaScript lint checks. |
| `format-check` | Check dashboard formatting. |
| `handoff-implementer` | Optional local helper for users whose Implementer launcher is `agy`. It validates that specific assignment and launches `agy --prompt-interactive` with the implementation packet. Other compliant agent CLIs, TUIs, panels, gateways, and runtime environments use manual handoff. |
| `test-jsdom` | Run dashboard logic tests. |
| `test-playwright-snap` | Run dashboard Playwright tests with Playwright-managed Chromium. |
| `build` | Build the snap with Snapcraft. |
| `install` | Install the locally built snap for runtime testing. |
| `smoke` | Run smoke checks against the installed snap. |
| `logs` | Show snap logs. |
| `debug` | Run diagnostic commands for the installed snap. |
| `coverage` | Generate test coverage where configured. |
| `clean` | Remove generated build state. |
| `uninstall` | Remove the locally installed snap. |

Action invocation format from a terminal on the Linux host:

```bash
workshop run snap-pi-hole -- <action>
```

The `agy` SDK is included in `workshop.yaml` so the Google Antigravity CLI is available inside Workshop. It does not make `agy` mandatory for contributors. Free-tier access is controlled by the user's Google AI plan and can change; check the [Google Antigravity pricing page](https://antigravity.google/pricing) before relying on a specific quota. Keep free-tier work narrow because Antigravity may use asynchronous sub-agents, and one prompt can consume quota through multiple parallel actions.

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
| `Workshop: Shell` | VS Code, Zed | Run `workshop run snap-pi-hole -- shell`. |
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

<a name="Git-push-boundary"></a>

## Git push boundary

Agents may run Git inspection commands inside Workshop, including `git status`, `git diff`, and `git log`. Agents must not run `git push` from Workshop.

Pushes are maintainer operations. After reviewing the agent-produced diff and verification results, push from the host editor environment or another maintainer-controlled environment:

```bash
git push
```

Do not configure Workshop SSH trust for pushing. Agents must not add SSH host keys, update `known_hosts`, request push credentials, or ask for access that would enable pushing from Workshop.

---

<a name="wiki-checkout-policy"></a>

## Wiki checkout policy

The latest documentation lives in the separate `snap-pi-hole.wiki` repository. A standard clone of the main `snap-pi-hole` repository does not create `.wiki/`.

On the Linux host, clone the wiki only when current documentation context is required:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

On the Linux host, pull the latest wiki content before reading it:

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
| `.agents/README.md` | Central overview for the AI agent workflow. |
| `.agents/bootstrap.md` | Role assignment, role preflight, `context` check, Router fallback, and launch caveats. |
| `.agents/commands.md` | Canonical Workshop actions and lower-level command references. |
| `.agents/security/workshop-confinement.md` | Mandatory Workshop confinement policy for agent shell commands. |
| `.agents/docs/wiki-workflow.md` | Wiki clone, pull, read-only, proposal, and direct-edit modes. |
| `.agents/models/selection.md` | Model-selection policy that separates model access from agent surfaces. |
| `.agents/models/selection.schema.yaml` | Machine-readable contract for generated agent role assignments. |
| `.agents/models/selection.template.yaml` | Starting YAML file for concrete agent, model, and surface assignments. |
| `.agents/models/selection.example.yaml` | Comprehensive non-personal example covering provider, gateway, runtime, editor, terminal, OpenCode, and inline assistant surfaces. |
| `.agents/workflows/delegation.md` | Architect, implementer, reviewer workflow, multi-agent hard stop, and blocker path. |
| `.agents/workflows/editor-preflight.md` | VS Code and Zed readiness checks for Workshop-backed agent work. |
| `.agents/workflows/verification.md` | Standard verification loop and area-specific check matrix. |
| `.agents/policies/formatting.md` | Formatting rules for code, documentation, and generated content. |
| `.agents/policies/git-boundary.md` | Git inspection, commit, tag, and push boundaries for agents. |
| `.agents/policies/scope-and-hygiene.md` | Scope control, generated files, local preferences, and user-change preservation. |
| `.agents/roles/router.md` | Intake role for read-only answers, verification-only routing, handoff coordination, and Architect briefs. |
| `.agents/roles/architect.md` | Planning role that inspects the repository, writes one implementation packet, then stops. |
| `.agents/roles/implementer.md` | Worker role that applies the packet only when launched through the selected provider or gateway on the selected Workshop-routed Implementer surface. |
| `.agents/roles/reviewer.md` | Review role that checks the diff, scope, and verification results. |
| `.agents/templates/model-selection.md` | Human prompt note for the YAML model-selection workflow. |
| `.agents/templates/implementation-packet.md` | Required task packet structure, model assignments, handoff rule, stop conditions, and worker final response format. |
| `.agents/templates/role-launch-prompts.md` | Minimal launch prompts for Router, Architect, Implementer, and Reviewer threads. |
| `.agents/templates/review-report.md` | Review output structure for delegated work. |
| `.agents/templates/blocker-report.md` | Stop report structure when a worker cannot complete a packet. |
| `.agents/templates/wiki-update-proposal.md` | Proposal structure for documentation updates that should not edit `.wiki/` directly. |
| `.agents/examples/dashboard-js-change.md` | Example packet for dashboard JavaScript changes. |
| `.agents/examples/snap-runtime-change.md` | Example packet for snap runtime changes. |
| `.zed/settings.json` | Project-level Zed configuration that can set `"custom_instructions"` to assign the Architect role at launch. |
| `tools/agent-role` | Script to print assignments and allowed behaviors for a given role. |
| `tools/workshop-shell` | Shared Workshop shell entry point for terminal-backed agents. |
| Global editor settings | Personal location for API keys, model choices, local agent server definitions, terminal profile overrides, and editor-specific tool permissions. Do not commit these settings. |
| `workshop run --env <KEY>=<VALUE> snap-pi-hole -- <action>` | Runtime environment value passing for Workshop actions. |

The supported loop uses a planning thread, a bounded implementation thread, and a review thread. The planner chooses scope and verification, writes one packet, and stops. The worker edits only the listed files from the selected Implementer model, provider or gateway, and surface. The reviewer treats the worker output as a pull request and writes a follow-up packet when more work is needed.

Role selection starts from explicit model access and agent surface details supplied by the developer, the IDE model picker, an agent CLI, OpenCode, an inline assistant, a model gateway, or a local runtime. Do not inspect secrets or private provider configuration to infer model access. If model availability is unknown, use a single-agent flow and ask the developer for model access and agent surface details before delegation. If the selected Implementer cannot be launched through its configured provider or gateway on the configured Workshop-routed surface, stop delegated implementation until the developer updates model selection, launches the Implementer later, or explicitly switches to single-agent mode.

---

<a name="verification-matrix"></a>

## Verification matrix

Run `workshop run ...` verification commands from a terminal on the Linux host. Workshop executes the project action inside the Workshop container.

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
