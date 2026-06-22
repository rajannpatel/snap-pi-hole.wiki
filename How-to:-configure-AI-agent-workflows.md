Configure AI agent workflows for the Pi-hole snap. Complete these steps after launching Workshop and verifying that `Workshop: Doctor` and `Workshop: Context` pass.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Choose an agent UI mode](#choose-an-agent-UI-mode)**<br><sub>Select Workshop terminal mode or native panel mode</sub><br>
- **[Configure native panel permissions](#configure-native-panel-permissions)**<br><sub>Restrict terminal command tools</sub><br>
- **[Provide available models](#provide-available-models)**<br><sub>Assign models without inspecting secrets</sub><br>
- **[Delegate agent tasks](#delegate-agent-tasks)**<br><sub>Use architect, implementer, and reviewer roles</sub><br>
- **[Respect the Git push boundary](#respect-the-Git-push-boundary)**<br><sub>Keep pushes outside Workshop and agent execution</sub><br>
- **[Use the included Antigravity CLI](#use-the-included-Antigravity-CLI)**<br><sub>Understand the optional Antigravity CLI helper</sub><br>
- **[Prepare wiki context](#prepare-wiki-context)**<br><sub>Read or propose documentation updates</sub><br>

</details>

---

<a name="choose-an-agent-UI-mode"></a>

## Choose an agent UI mode

The repository supports two agent UI modes under one mandatory execution policy: run every project shell command through Workshop.

| Mode | Use case | Required command boundary |
| --- | --- | --- |
| Workshop terminal mode | Bounded implementation and command-running execution without installing AI tooling on the host. | Start the agent from `tools/workshop-shell` or the `Workshop: Shell` task in VS Code or Zed. |
| Native panel mode | Planning, design reviews, or human-steered inline edits from the editor AI panel. | Install and configure the editor's AI integration on the host, then disable, deny, or confirmation-gate terminal command tools unless they run Workshop entry points. |

Prefer Workshop terminal mode for command-running agents.

Use native panel mode only when the editor AI panel is installed and configured on the host machine. If you do not want host-side AI tooling, open `Workshop: Shell` in VS Code or Zed and start the agent CLI or TUI inside Workshop instead.

To start a terminal-backed agent:

1. Open the `Workshop: Shell` task from VS Code or Zed, or run `tools/workshop-shell` from the repository root.
2. Start the agent CLI or terminal UI from the Workshop shell.
3. Assign the role explicitly in the prompt:
   ```text
   You are the <role> for snap-pi-hole.
   ```
4. Instruct the agent to read `AGENTS.md`, `.agents/README.md`, and the relevant role and policy files under `.agents/`.
5. Instruct the agent to run the role preflight and context commands:
   ```bash
   workshop run snap-pi-hole -- agent-role <role>
   workshop run snap-pi-hole -- context
   ```

---

<a name="configure-native-panel-permissions"></a>

## Configure native panel permissions

Configure native panel permissions to restrict terminal command execution and comply with the Workshop execution policy.

### Restrict tools in VS Code

1. Open the [VS Code Chat view](https://code.visualstudio.com/docs/chat/copilot-chat).
2. Select **Agent** from the agent picker.
3. Select [**Configure Tools**](https://code.visualstudio.com/docs/chat/chat-tools#_enable-tools-for-chat) in the chat input.
4. Deselect the terminal tool and any extension tool that can run shell commands when the panel will not implement changes.
5. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette), run [`Chat: Manage Tool Approval`](https://code.visualstudio.com/docs/agents/reference/ai-settings), and review terminal command approvals.
6. Require approval for terminal commands unless the approved command is a Workshop entry point.

For more information, see the [VS Code chat tools documentation](https://code.visualstudio.com/docs/chat/chat-tools), [VS Code agent overview](https://code.visualstudio.com/docs/agents/overview), and [VS Code AI settings reference](https://code.visualstudio.com/docs/agents/reference/ai-settings). Review extension-specific settings separately if using third-party agent panels. If an extension does not expose terminal command controls clearly, do not assign the Implementer role to that panel.

### Restrict tools in Zed

1. Open the [Zed Agent Panel](https://zed.dev/docs/ai/agent-panel).
2. Open the profile selector in the Agent Panel to inspect the active profile.
3. Open the [Zed Agent Profiles](https://zed.dev/docs/ai/agent-profiles) configuration from the selector, or run `agent: manage profiles` from the command palette.
4. Choose the **Configure built-in tools** option for the active profile.
5. Disable the `terminal` tool in the profile when the panel should not run commands on the host.
6. Open the Zed Settings Editor with `zed: open settings`, or with `Ctrl+,` on Linux or Windows and `Cmd+,` on macOS.
7. Review [Zed Tool Permissions](https://zed.dev/docs/ai/tool-permissions) through `agent.tool_permissions` when terminal commands are allowed but must require confirmation.
8. Set the `terminal` tool permission to require confirmation unless it is restricted to Workshop entry points.

Use `agent: open settings` only for model providers, External Agents, and MCP servers. Manage Agent Profiles through `agent: manage profiles`, and configure tool permissions through the Settings Editor or settings file. See the [Zed Agent Settings documentation](https://zed.dev/docs/ai/agent-settings) for details.

Approve only these Workshop entry points from a native panel:

- `workshop launch snap-pi-hole`
- `workshop refresh snap-pi-hole`
- `workshop run snap-pi-hole -- ...`
- `tools/workshop-shell`

Do not test native panel behavior by asking the panel to run an arbitrary host command. Use the visible tool list, profile settings, extension settings, and permission prompts.

Assign panel roles according to this matrix:

| Role | Native panel assignment |
| --- | --- |
| Architect | Use panels for planning, reading code, and producing implementation packets. |
| Reviewer | Use panels for diff review, scope review, and follow-up packets. |
| Implementer | Use panels only when terminal command tools are disabled, denied, or confirmation-gated so the panel can run only Workshop entry points. |
| Inline assistant | Use panels for small human-steered edits without autonomous terminal execution. |

If a panel cannot enforce Workshop-only shell commands, assign the Architect or Reviewer role to the panel and run a terminal-backed Implementer from `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`. Do not commit personal model choices, tool-permission rules, API keys, local agent server definitions, terminal profile overrides, or editor-specific enforcement settings.

---

<a name="provide-available-models"></a>

## Provide available models

Assign models and configure agent surfaces without exposing API keys, secrets, or gateway URLs. The repository can identify AI SDKs listed in `workshop.yaml`, but it cannot infer account entitlements, editor panel models, private gateways, or local runtime configuration.

Provide additional model access and agent surface details manually from what is visible in the IDE model picker, agent CLI, OpenCode configuration, inline assistant, model gateway, or local runtime.

You can ask the Router to recommend model and surface assignments before creating a local inventory. The Router should inspect `workshop.yaml` to identify installed AI SDKs, probe each installed AI SDK for available models using non-secret commands, and then ask you for any model or surface information that cannot be discovered safely. The Router can recommend a model and surface for Router, Architect, Implementer, and Reviewer without reading secrets or provider configuration.

Use this prompt as a starting point:

```text
You are the Router for snap-pi-hole.

I want recommendations for Router, Architect, Implementer, and Reviewer role assignments.

Run the required Router preflight and context commands first:
- `workshop run snap-pi-hole -- agent-role router`
- `workshop run snap-pi-hole -- context`

Then read `workshop.yaml` and identify installed AI SDKs from the `sdks` list.
For each installed AI SDK, check whether it provides a non-secret model discovery
command. Use only commands that list models, print version information, or show
help text. Do not start an agent session, send prompts, trigger tool execution,
change configuration, perform login, or consume quota as part of discovery.

Do not inspect secrets, API keys, provider configuration, account files, private
settings, local runtime configuration, or editor-specific tool permissions. If
an SDK requires authentication or lacks a safe model-listing command, ask me to
provide the available models for that SDK.

For each role, recommend:
- model
- provider, gateway, or runtime
- agent surface
- rationale
- any blocker or missing information

Additional model access that is not discoverable from Workshop:
- Direct providers:
- Model gateways:
- Local/open-weight runtimes:

Available agent surfaces and models:
- Zed:
- VS Code:
- Inline assistant:
- Workshop terminal CLI/TUI:
- OpenCode terminal/TUI:
- OpenCode desktop:
```

### Define available models in YAML

Define available models and agent surfaces in a local YAML configuration.

- Model access identifies direct providers, gateways such as OpenRouter, or local runtime environments.
- Agent surfaces identify where a model can be used. Zed, VS Code, Inline assistant, and Workshop terminal CLI/TUI are assumed available; list additional surfaces such as OpenCode terminal/TUI or OpenCode desktop separately.

A model visible in one surface must not be assumed available in another surface. Each assigned role must name the provider, gateway, or runtime that launches the selected model on the selected surface. That value must also appear in the surface's `providers_or_gateways` list.

Provide model access and agent surface details in the prompt, or save personal model inventories under ignored local paths. Use `.agents/local/model-selection.yaml` by default. Use the alternatives only when matching an existing local convention or keeping several personal variants:

- `.agents/local/model-selection.yaml` for the normal local inventory.
- `.agents/models/selection.local.yaml` when local overrides sit beside the shared model-selection files.
- `.agents/models/selection.personal.yaml` when keeping a named personal variant separate from other local files.

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, or editor-specific tool permissions.

### Delegate role selection to the AI agent

Provide a list of available models and gateways to have the AI agent assign each role from the available options. The repository provides YAML schemas and templates for this process.

To delegate role selection:

1. Locate the YAML schema and template files in the repository:
   - `.agents/models/selection.schema.yaml`
   - `.agents/models/selection.template.yaml`
2. Copy the prompt block below, replace the placeholders with your active environment specifications, and submit it to the AI agent:
   ```text
   Create or update one local YAML model-selection inventory.

   Output path:
   - Use `.agents/local/model-selection.yaml` unless I explicitly provide a different path.

   Use this output path for this request: `.agents/local/model-selection.yaml`

   I will provide model access and agent surface details below. Use only those details. Do not discover model access from local configuration.

   Read these checked-in files if they exist:
   - `.agents/models/selection.md`
   - `.agents/templates/model-selection.md`
   - `.agents/models/selection.schema.yaml`
   - `.agents/models/selection.template.yaml`

   Use `.agents/models/selection.template.yaml` as the starting structure. Keep the output YAML compatible with `.agents/models/selection.schema.yaml`.

   Use YAML for concrete agent, model, and surface assignments.

   Populate the output only from the model access and agent surfaces I provide below. Use exact provider names, model IDs, surface names, and availability constraints from my lists. Do not invent providers, models, gateways, local runtimes, editor surfaces, command permissions, or role assignments.

   Do not inspect secrets, API keys, provider configuration, account files, private settings, private gateway configuration, local runtime configuration, or editor-specific tool permissions. Do not commit the generated inventory.

   If a required schema field or role assignment cannot be populated from the details below, stop and ask me for the missing details.

   Role-selection rules:
   - Router: choose a fast, low-latency model for request classification, direct read-only answers, verification-only routing, handoff coordination, and Architect briefs. Prefer GPT-5.5 on Low for fast responses with lighter reasoning when it is available. For `agy`, prefer a comparable fast model such as Gemini 3.5 Flash (Low), or Gemini 3.5 Flash (Medium) when Low is too shallow.
   - Architect: choose the strongest planning and deep-reasoning model available on a suitable surface.
   - Implementer: choose a reliable coding model only on a surface whose shell commands are Workshop-routed, and set the provider, gateway, or runtime that launches that model on that surface.
   - Reviewer: choose a strong reasoning and bug-finding model for a separate review pass.
   - Inline assistant: choose an editor-native assistant for small human-steered edits.

   Model availability rules:
   - A model listed under one provider, gateway, runtime, or surface is not automatically available anywhere else.
   - A model visible in a gateway is not automatically configured in an editor panel or terminal UI.
   - For every assigned role, set `provider_or_gateway` to the provider, gateway, or runtime that launches that model on the selected surface. The same value must appear in the selected surface's `providers_or_gateways` list.
   - If a surface does not show command routing or permission behavior, do not use that surface for Implementer.

   Model access:
   - Direct providers:
   - Model gateways:
   - Local/open-weight runtimes:

   Assume these agent surfaces are available unless I say otherwise:
   - Zed
   - VS Code
   - Inline assistant
   - Workshop terminal CLI/TUI

   Workshop terminal CLI/TUI command behavior is Workshop-routed by policy.

   For each surface, list only the models available there:
   - Zed:
   - VS Code:
   - Inline assistant:
   - Workshop terminal CLI/TUI:
   - OpenCode terminal/TUI:
   - OpenCode desktop:

   Assign:
   - Router
   - Architect
   - Implementer
   - Reviewer
   - Inline assistant
   ```

Role selection must respect the following intent:

| Role | Selection intent |
| --- | --- |
| Router | First-contact intake role. It classifies requests, answers read-only questions, routes verification-only work, coordinates handoffs, and writes Architect briefs for implementation-oriented work. Use a fast, low-latency model such as GPT-5.5 on Low, or a comparable `agy` model such as Gemini 3.5 Flash (Low). |
| Architect | Strongest planning and deep-reasoning model available on a suitable surface. |
| Implementer | Reliable coding model on a surface whose shell commands are Workshop-routed. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass on a suitable surface. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

---

<a name="delegate-agent-tasks"></a>

## Delegate agent tasks

Once `.agents/local/model-selection.yaml` is complete, configure the agent launch prompts and enforce the multi-agent workflow roles.

### Configure role-specific launch prompts

Configure role-specific launch prompts so agents operate within their assigned roles:

- `You are the Router for snap-pi-hole. Read AGENTS.md and act only within Router permissions.`
- `You are the Architect for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Architect permissions.`
- `You are the Implementer for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Implementer permissions.`
- `You are the Reviewer for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Reviewer permissions.`

### Verify and bootstrap agent roles

Verify role assignments immediately after launch:

1. If the role is unassigned or unknown at launch, treat the agent as Router.
2. Do not let an agent self-reassign by running a different `agent-role` command. Start a new thread with an explicit role prompt to change roles.
3. Run the role preflight and context commands before planning, editing, reviewing, or running project checks:
   ```bash
   workshop run snap-pi-hole -- agent-role <role>
   workshop run snap-pi-hole -- context
   ```
   The `agent-role` command prints the assigned model, provider or gateway, surface type, and permitted execution environment. For Router, `agent-role router` can use the surface-agnostic fallback when no model-selection file exists.

Always begin new prompts for this project with this exact copy-pasteable line:

```text
use a multi-agent workflow as defined in this repo
```

Add your specific task or request immediately after this line.

When the multi-agent workflow is requested, the current planning thread acts as the Architect unless it runs on the selected Implementer model through the selected provider or gateway on the selected Workshop-routed surface. The Architect must produce one implementation packet and stop. It must not edit project files, run implementation commands, or apply the packet.

If a Router receives an implementation-oriented follow-up, the Router must write one Architect brief and stop. A Router thread must not become the Architect or Implementer.

### Run delegation with automatic handoff

Use the automatic handoff action only when your local Implementer uses `agy`. This helper reflects one local launcher setup; it is not a repository-wide requirement. Users may use another agent CLI, TUI, editor panel, gateway, or runtime when it satisfies the Workshop routing and model-selection rules.

To execute an automatic handoff:

1. Generate the implementation packet from the Architect thread and save the output to a local Markdown file (e.g., `implementation_packet.md`).
2. Run the handoff action from the repository root:
   ```bash
   workshop run snap-pi-hole -- handoff-implementer implementation_packet.md
   ```
   This script validates the packet path and `.agents/local/model-selection.yaml`. It requires `assignments.implementer.surface_id` to be `workshop_terminal_cli_tui`, `assignments.implementer.provider_or_gateway` to be `agy`, `model_access.gateways` to include `agy`, and the selected surface to list both the `agy` gateway and selected model. The script adds the Implementer instructions at the start and launches `agy --prompt-interactive`.

Use manual handoff when your Implementer runs through any other compliant agent surface or launcher.

---

<a name="respect-the-Git-push-boundary"></a>

## Respect the Git push boundary

AI agents may inspect Git state inside Workshop, but they must not run `git push` from Workshop. They also must not add SSH host keys, configure `known_hosts`, request push credentials, or prepare Workshop SSH trust to make pushing possible.

After an agent has completed and verified a change, review the diff and push from the host editor environment or another maintainer-controlled environment:

```bash
git push
```

Treat pushing as a human maintainer action. If an agent is asked to push, it must stop before pushing and direct the maintainer to push from the host.

---

<a name="use-the-included-Antigravity-CLI"></a>

## Use the included Antigravity CLI

The project `workshop.yaml` includes the `agy` SDK so Workshop can provide the Google Antigravity CLI in the project environment. This makes the `handoff-implementer` helper available for maintainers who use `agy` locally.

Using `agy` is optional. It is one supported Workshop terminal launcher, not the required agent platform for contributors. You may use another agent CLI, TUI, editor panel, gateway, or runtime environment when it satisfies the model-selection and Workshop routing rules.

The Google Antigravity CLI can be used with a standard Google account. Free-tier access, default models, context limits, and daily prompt or tool allowances are controlled by the underlying Google AI plan and may change. Check the [Google Antigravity pricing page](https://antigravity.google/pricing) before relying on a specific quota.

> [!NOTE]
> The free tier is useful for small-to-medium implementation packets and localized code generation. It is not a good fit for broad project-wide tasks. Antigravity can use asynchronous sub-agents, so one prompt can consume quota through multiple parallel agent actions.

If you use the free tier, keep packets narrow:

- Prefer focused implementation packets with one behavior and one test area.
- Avoid broad repository cleanups or open-ended investigation.
- Stop delegated work when quota is exhausted, then launch the Implementer later, update model selection, or switch explicitly to single-agent mode.

### Run delegation with manual handoff

Use manual handoff procedures when the orchestrating agent does not support automatic command execution or when executing tasks step-by-step.

To execute a manual handoff:

1. Stop the Architect thread after it generates the implementation packet.
2. Open the Workshop shell from your host terminal using `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`.
3. Start the configured Implementer agent CLI using the provider or gateway listed in `.agents/local/model-selection.yaml`.
4. Copy and paste the role prompt and the packet content into the Implementer agent:
   ```text
   You are the Implementer for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Implementer permissions.

   Read AGENTS.md and .agents/roles/implementer.md first.

   [Paste implementation packet contents here]
   ```
5. Instruct the Implementer to edit only the allowed files and run only the validation commands specified in the packet.
6. Copy the final summary from the Implementer and the code diff (`git diff`) and feed them to the Reviewer model, prompting it to evaluate the changes using `.agents/roles/reviewer.md`.

### Fall back to single-agent execution

If the active agent surface does not define local model-selection roles, or if you choose to use a single-agent flow where one model handles all tasks (Architect, Implementer, and Reviewer):

1. Acknowledge that the single agent assumes all role responsibilities sequentially.
2. Ensure the agent runs all terminal commands exclusively inside the Workshop container.
3. Start the agent as Router when the role is unknown. Use Router for intake and direct read-only answers, then switch to a new explicitly assigned thread if implementation is required.
4. Perform implementation edits only after defining a clear plan, and run the BATS and lint suites in the Workshop container to verify changes before completion.

### Handle an unavailable implementer

If the selected Implementer is unavailable, out of credits, or cannot be launched through its configured provider or gateway inside Workshop, delegated implementation is blocked. Do not let the Architect, Reviewer, native panel, or a generic platform sub-agent apply the packet.

Return a blocker report and ask the developer to choose one path:

- Update `.agents/local/model-selection.yaml` with a new Workshop-routed Implementer, including the provider or gateway that launches the model on that surface.
- Launch the configured Implementer later.
- Explicitly switch this task to single-agent mode.

Until the developer selects one of those paths, halt delegated implementation.

For the full `.agents` file layout, see the [Workshop actions and agent workflows reference guide](./Reference:-Workshop-actions-and-agent-workflows).

---

<a name="prepare-wiki-context"></a>

## Prepare wiki context

The main repository does not clone the wiki automatically. Clone the separate wiki repository into `.wiki/` only when the task requires current documentation context:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

Pull the latest wiki content before reading it:

```bash
git -C .wiki pull --ff-only
```

Treat `.wiki/` as read-only unless a maintainer explicitly assigns direct wiki edits. For contributor changes, include a wiki update proposal in the agent response instead of committing `.wiki/` changes from the main repository checkout.
