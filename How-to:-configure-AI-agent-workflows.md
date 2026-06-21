Configure AI agent workflows for contributing to the Pi-hole snap. Use this guide after Workshop is launched and `Workshop: Doctor` passes in VS Code or Zed.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Choose an agent UI mode](#choose-an-agent-UI-mode)**<br><sub>Select Workshop terminal mode or native panel mode</sub><br>
- **[Configure native panel permissions](#configure-native-panel-permissions)**<br><sub>Restrict terminal command tools</sub><br>
- **[Provide available models](#provide-available-models)**<br><sub>Assign models without inspecting secrets</sub><br>
- **[Delegate agent work](#delegate-agent-work)**<br><sub>Use architect, implementer, and reviewer roles</sub><br>
- **[Prepare wiki context](#prepare-wiki-context)**<br><sub>Read or propose documentation updates</sub><br>

</details>

---

<a name="choose-an-agent-UI-mode"></a>

## Choose an agent UI mode

This repository supports two agent UI modes under one mandatory execution policy: every shell command an agent runs for this project must enter Workshop.

| Mode | Use when | Required command boundary |
| --- | --- | --- |
| Workshop terminal mode | The agent will run commands or implement changes. | Start the agent from `tools/workshop-shell` or the `Workshop: Shell` task. |
| Native panel mode | The agent will plan, review, or make small human-steered edits. | Disable, deny, or confirmation-gate terminal command tools unless they run Workshop entry points. |

Prefer Workshop terminal mode for command-running agents.

To start a terminal-backed agent:

1. Open the `Workshop: Shell` task from VS Code or Zed, or run `tools/workshop-shell` from the repository root.
2. Start the agent CLI or terminal UI from the Workshop shell.
3. Give the agent this request:
   ```text
   read .agents/README.md, AGENTS.md, and the relevant policy files under .agents/
   ```

---

<a name="configure-native-panel-permissions"></a>

## Configure native panel permissions

Use native panel mode only when the panel can stay within the Workshop execution policy.

In VS Code:

1. Open the [VS Code Chat view](https://code.visualstudio.com/docs/chat/copilot-chat).
2. Select **Agent** from the agent picker.
3. Select [**Configure Tools**](https://code.visualstudio.com/docs/chat/chat-tools#_enable-tools-for-chat) in the chat input.
4. Deselect the terminal tool and any extension tool that can run shell commands when the panel will not implement changes.
5. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette), run [`Chat: Manage Tool Approval`](https://code.visualstudio.com/docs/agents/reference/ai-settings), and review terminal command approvals.
6. Require approval for terminal commands unless the approved command is a Workshop entry point.

For VS Code agent controls, see the [VS Code chat tools documentation](https://code.visualstudio.com/docs/chat/chat-tools), [VS Code agent overview](https://code.visualstudio.com/docs/agents/overview), and [VS Code AI settings reference](https://code.visualstudio.com/docs/agents/reference/ai-settings).

For VS Code extensions that provide their own agent panel, review that extension's settings and tool permissions separately. If the extension does not expose terminal command controls clearly, do not assign the Implementer role to that panel.

In Zed:

1. Open the [Zed Agent Panel](https://zed.dev/docs/ai/agent-panel).
2. Open the profile selector in the Agent Panel to inspect the active profile.
3. Open the [Zed Agent Profiles](https://zed.dev/docs/ai/agent-profiles) configuration from the selector, or run `agent: manage profiles` from the command palette.
4. Choose the **Configure built-in tools** option, for the active profile.
5. Disable the `terminal` tool in the profile when the panel should not run commands on the host.
6. Open the Zed Settings Editor with `zed: open settings`, or with `Ctrl+,` on Linux or Windows and `Cmd+,` on macOS.
7. Review [Zed Tool Permissions](https://zed.dev/docs/ai/tool-permissions) through `agent.tool_permissions` when terminal commands are allowed but must require confirmation.
8. Set the `terminal` tool permission to require confirmation unless it is restricted to Workshop entry points.

Use `agent: open settings` only for model providers, External Agents, and MCP servers. It is not where Zed exposes Agent Profiles or Tool Permissions. Use `agent: manage profiles` for Agent Profiles, and use the Settings Editor or settings file for `agent.tool_permissions`. See the [Zed Agent Settings documentation](https://zed.dev/docs/ai/agent-settings) for the distinction between Agent Settings and the Settings Editor.

For Zed agent controls, see the [Zed Agent Panel documentation](https://zed.dev/docs/ai/agent-panel), [Zed Agent Profiles documentation](https://zed.dev/docs/ai/agent-profiles), [Zed Tool Permissions documentation](https://zed.dev/docs/ai/tool-permissions), and [Zed Agent Settings documentation](https://zed.dev/docs/ai/agent-settings).

Approve only these Workshop entry points from a native panel:

- `workshop launch snap-pi-hole`
- `workshop refresh snap-pi-hole`
- `workshop run snap-pi-hole -- ...`
- `tools/workshop-shell`

Do not test native panel behavior by asking the panel to run an arbitrary host command. Use the visible tool list, profile settings, extension settings, and permission prompts.

Use these panel role assignments:

| Role | Native panel assignment |
| --- | --- |
| Architect | Use panels for planning, reading code, and producing implementation packets. |
| Reviewer | Use panels for diff review, scope review, and follow-up packets. |
| Implementer | Use panels only when terminal command tools are disabled, denied, or confirmation-gated so the panel can run only Workshop entry points. |
| Inline assistant | Use panels for small human-steered edits without autonomous terminal execution. |

If a panel cannot enforce Workshop-only shell commands, assign Architect or Reviewer to the panel and use a terminal-backed Implementer launched from `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`.

Do not commit personal model choices, tool-permission rules, API keys, local agent server definitions, terminal profile overrides, or editor-specific enforcement settings.

---

<a name="provide-available-models"></a>

## Provide available models

Do not ask an AI agent to discover model access from local configuration. The repository cannot automatically detect model access or surface availability across Zed, VS Code, agent command-line interfaces, OpenCode, model gateways, inline assistants, or local runtime environments.

Agents must not inspect secrets, API keys, provider configuration, account files, or private settings to discover model access. Provide model access and agent surface details manually from what is visible in the IDE model picker, agent CLI, OpenCode configuration, inline assistant, model gateway, or local runtime.

Use the prompt below to have an agent create the local YAML inventory. The
prompt tells the agent which local file to write and how to use the repository
schema and template if they are present.

Treat model access and agent surfaces as separate inputs:

- Model access identifies direct providers, gateways such as OpenRouter, or local runtime environments.
- Agent surfaces identify where a model can be used. Zed, VS Code, Inline assistant, and Workshop terminal CLI/TUI are assumed available unless you say otherwise; list additional surfaces such as OpenCode terminal/TUI or OpenCode desktop separately.

A model visible in one surface must not be assumed available in another surface. For example, a model available through a gateway does not mean the same model is configured in an editor panel or terminal UI.

Developers may provide model access and agent surface details in the prompt, or save personal model inventories only under ignored local paths. Use `.agents/local/model-selection.yaml` by default. Use the alternatives only when you already have a repo-specific reason, such as matching an existing local convention or keeping several personal variants:

- `.agents/local/model-selection.yaml` for the normal local inventory.
- `.agents/models/selection.local.yaml` when local overrides should sit beside the shared model-selection files.
- `.agents/models/selection.personal.yaml` when keeping a named personal variant separate from other local files.

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, or editor-specific tool permissions.

Copy the whole prompt block below, replace the placeholders inside it, and send
it to the agent that should create the local model-selection inventory.

```text
Create or update one local YAML model-selection inventory.

Output path:
- Use `.agents/local/model-selection.yaml` unless I explicitly provide a
  different path.
- Also acceptable when explicitly requested:
  - `.agents/models/selection.local.yaml`
  - `.agents/models/selection.personal.yaml`

Use this output path for this request: `.agents/local/model-selection.yaml`

I will provide model access and agent surface details below. Use only those
details. Do not discover model access from local configuration.

Read these checked-in files if they exist:
- `.agents/models/selection.md`
- `.agents/templates/model-selection.md`
- `.agents/models/selection.schema.yaml`
- `.agents/models/selection.template.yaml`

Use `.agents/models/selection.template.yaml` as the starting structure. Keep
the output YAML compatible with `.agents/models/selection.schema.yaml`.

Use YAML for concrete agent, model, and surface assignments. If a Markdown
summary is useful, draft it only as local notes under `.agents/local/`, and do
not replace the YAML assignment file with Markdown.

Populate the output only from the model access and agent surfaces I provide
below. Use exact provider names, model IDs, surface names, and availability
constraints from my lists. Do not invent providers, models, gateways, local
runtimes, editor surfaces, command permissions, or role assignments.

Do not inspect secrets, API keys, provider configuration, account files,
private settings, private gateway configuration, local runtime configuration,
or editor-specific tool permissions. Do not commit the generated inventory or
local notes.

If a required schema field or role assignment cannot be populated from the
details below, stop and ask me for the missing details instead of discovering
them from local configuration.

Role-selection rules:
- Architect: choose the strongest planning and deep-reasoning model available
  on a suitable surface.
- Implementer: choose a reliable coding model only on a surface whose shell
  commands are Workshop-routed.
- Reviewer: choose a strong reasoning and bug-finding model for a separate
  review pass.
- Inline assistant: choose an editor-native assistant for small human-steered
  edits.

Model availability rules:
- A model listed under one provider, gateway, runtime, or surface is not
  automatically available anywhere else.
- A model visible in a gateway is not automatically configured in an editor
  panel or terminal UI.
- If a surface does not show command routing or permission behavior, do not
  use that surface for Implementer.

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
- Architect
- Implementer
- Reviewer
- Inline assistant
```

Apply this role-selection intent:

| Role | Selection intent |
| --- | --- |
| Architect | Strongest planning and deep-reasoning model available on a suitable surface. |
| Implementer | Reliable coding model on a surface whose shell commands are Workshop-routed. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass on a suitable surface. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

The YAML example in `.agents/models/selection.example.yaml` is intentionally comprehensive but not personal. It covers direct providers, OpenRouter, local/open-weight runtime environments, Zed, VS Code, Workshop terminal CLI/TUI, OpenCode terminal/TUI, OpenCode desktop, and inline assistants. It is an example and contract, not a recommendation that every developer has those models.

---

<a name="delegate-agent-work"></a>

## Delegate agent work

Once `.agents/local/model-selection.yaml` is complete, always begin new prompts for this project with the exact copy-pasteable line below:

```text
use a multi-agent workflow as defined in this repo
```

Then add the task or request immediately after that line.

When you ask for the multi-agent workflow, the current planning thread is the Architect unless it is explicitly running on the selected Implementer model and Workshop-routed surface from the active model-selection inventory. The Architect must produce one implementation packet and stop. It must not edit project files, run implementation commands, or apply the packet.

Start the configured Implementer in a separate thread from `Workshop: Shell`, `tools/workshop-shell`, or `workshop run snap-pi-hole -- shell`. Give the Implementer only the packet and `.agents/roles/implementer.md`.

Do not accept implementation done by the planning panel as a delegated implementation pass. Do not substitute a generic platform sub-agent, nested agent, or same-model worker for the configured Implementer unless it is launched on the selected Implementer model and Workshop-routed surface.

Use the checked-in `.agents/` files when splitting work across planner, implementer, and reviewer threads.

1. Ask the Architect to read the request, inspect the relevant files, and produce one implementation packet with `.agents/templates/implementation-packet.md`.
2. Stop the Architect after it returns the packet unless the developer explicitly cancels delegation and switches the task to single-agent mode.
3. Start a separate worker thread on the selected Implementer model and Workshop-routed surface.
4. Give the Implementer only the implementation packet and `.agents/roles/implementer.md`.
5. Ask the Implementer to edit only the allowed files and run only the listed Workshop commands.
6. Ask the Reviewer to inspect the diff, scope, and verification results with `.agents/roles/reviewer.md`.
7. If follow-up work is needed, ask the Reviewer to write a new focused implementation packet and repeat from the Implementer step.

### Implementer unavailable

If the selected Implementer is unavailable, out of credits, or cannot be launched through Workshop, delegated implementation is blocked. Do not let the Architect, Reviewer, native panel, or a generic platform sub-agent apply the packet.

Return a blocker report and ask the developer to choose one path:

- update `.agents/local/model-selection.yaml` with a new Workshop-routed Implementer;
- launch the configured Implementer later;
- explicitly switch this task to single-agent mode.

Until the developer chooses one of those paths, stop delegated implementation.

For the full `.agents` file layout, see [Workshop actions and agent workflows](./Reference:-Workshop-actions-and-agent-workflows).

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
