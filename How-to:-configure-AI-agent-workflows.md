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
| Workshop terminal mode | The agent will run commands or implement changes. | Start the agent from `tools/workshop-shell` in a terminal on the Linux host, or from the `Workshop: Shell` task. |
| Native panel mode | The agent will plan, review, or make small human-steered edits. | Disable, deny, or confirmation-gate terminal command tools unless they run Workshop entry points. |

Prefer Workshop terminal mode for command-running agents.

To start a terminal-backed agent:

1. Open the `Workshop: Shell` task from VS Code or Zed, or run `tools/workshop-shell` from the repository root in a terminal on the Linux host.
2. Start the agent CLI or terminal UI in the Workshop shell.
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
4. Deselect the terminal tool and any extension tool that can run shell commands when the panel should not run commands on the Linux host.
5. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette), run [`Chat: Manage Tool Approval`](https://code.visualstudio.com/docs/agents/reference/ai-settings), and review tool approvals when running terminal commands on the Linux host is allowed but must require confirmation.
6. Require approval for terminal commands unless the approved command is a Workshop entry point.

For VS Code agent controls, see the [VS Code chat tools documentation](https://code.visualstudio.com/docs/chat/chat-tools), [VS Code agent overview](https://code.visualstudio.com/docs/agents/overview), and [VS Code AI settings reference](https://code.visualstudio.com/docs/agents/reference/ai-settings).

For VS Code extensions that provide their own agent panel, review that extension's settings and tool permissions separately. If the extension does not expose terminal command controls clearly, do not assign the Implementer role to that panel.

In Zed:

1. Open the [Zed Agent Panel](https://zed.dev/docs/ai/agent-panel).
2. Open the profile selector in the Agent Panel to inspect the active profile.
3. Open the [Zed Agent Profiles](https://zed.dev/docs/ai/agent-profiles) configuration from the selector, or run `agent: manage profiles` from the command palette.
4. Choose **Configure built-in tools** for the active profile.
5. Disable the `terminal` tool in the profile when the panel should not run commands on the Linux host.
6. Open the Zed Settings Editor with `zed: open settings`, or with `Ctrl+,` on Linux or Windows and `Cmd+,` on macOS.
7. Review [Zed Tool Permissions](https://zed.dev/docs/ai/tool-permissions) through `agent.tool_permissions` when running terminal commands on the Linux host is allowed but must require confirmation.
8. Set the `terminal` tool permission to require confirmation unless it is restricted to Workshop entry points.

Use `agent: open settings` only for model providers, External Agents, and MCP servers. It is not where Zed exposes Agent Profiles or Tool Permissions. Use `agent: manage profiles` for Agent Profiles, and use the Settings Editor or settings file for `agent.tool_permissions`. See the [Zed Agent Settings documentation](https://zed.dev/docs/ai/agent-settings) for the distinction between Agent Settings and the Settings Editor.

For Zed agent controls, see the [Zed Agent Panel documentation](https://zed.dev/docs/ai/agent-panel), [Zed Agent Profiles documentation](https://zed.dev/docs/ai/agent-profiles), [Zed Tool Permissions documentation](https://zed.dev/docs/ai/tool-permissions), and [Zed Agent Settings documentation](https://zed.dev/docs/ai/agent-settings).

Approve only these Workshop entry points from a native panel:

- `workshop launch snap-pi-hole`
- `workshop refresh snap-pi-hole`
- `workshop run snap-pi-hole -- ...`
- `tools/workshop-shell`

Do not test native panel behavior by asking the panel to run an arbitrary host command. Use the visible tool list, profile settings, extension settings, and permission prompts.

Use these role assignment rules:

| Role | Surface rule |
| --- | --- |
| Architect | May use native panels when command tools are disabled, denied, or confirmation-gated. |
| Reviewer | May use native panels when command tools are disabled, denied, or confirmation-gated. |
| Implementer | Must use a surface whose shell commands are Workshop-routed. |
| Inline assistant | Use editor-native assistants for small human-steered edits without autonomous terminal execution. |

OpenCode terminal/TUI is acceptable for Implementer only when it is launched from a terminal on the Linux host with `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`. Treat OpenCode desktop like native panel mode unless its terminal or tool execution is confirmed Workshop-routed.

If a panel cannot enforce Workshop-only shell commands, use it only for planning or review. Hand implementation to a Workshop terminal-backed agent.

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, terminal profile overrides, or editor-specific tool permissions.

---

<a name="provide-available-models"></a>

## Provide available models

Do not ask an AI agent to discover model access from local configuration. The repository cannot automatically detect model access or surface availability across Zed, VS Code, agent command-line interfaces, OpenCode, model gateways, inline assistants, or local runtime environments.

Agents must not inspect secrets, API keys, provider configuration, account files, or private settings to discover model access. Provide model access and agent surface details manually from what is visible in the IDE model picker, agent CLI, OpenCode configuration, inline assistant, model gateway, or local runtime.

Markdown files under `.agents/` explain policy and human guidance. Concrete agent, model, and surface assignments use YAML.

The committed YAML files are:

- `.agents/models/selection.schema.yaml`
- `.agents/models/selection.template.yaml`
- `.agents/models/selection.example.yaml`

Use `.agents/models/selection.template.yaml` as the starting point for concrete assignments. Use `.agents/models/selection.schema.yaml` as the contract for generated assignments.

Treat model access and agent surfaces as separate inputs:

- Model access identifies direct providers, gateways such as OpenRouter, or local runtime environments.
- Agent surfaces identify where a model can be used, such as Zed panels, VS Code panels, Workshop terminal command-line interfaces/TUIs, OpenCode terminal/TUI, OpenCode desktop, and inline assistants.

A model visible in one surface must not be assumed available in another surface. For example, a model available through a gateway does not mean the same model is configured in an editor panel or terminal UI.

Developers may provide model access and agent surface details in the prompt, or save personal model inventories only under ignored local paths such as:

- `.agents/local/model-selection.yaml`
- `.agents/models/selection.local.yaml`
- `.agents/models/selection.personal.yaml`

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, or editor-specific tool permissions.

Apply this role-selection intent:

| Role | Selection intent |
| --- | --- |
| Architect | Strongest planning and deep-reasoning model available on a suitable surface. |
| Implementer | Reliable coding model on a surface whose shell commands are Workshop-routed. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass on a suitable surface. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

The YAML example in `.agents/models/selection.example.yaml` is intentionally comprehensive but not personal. It covers direct providers, OpenRouter, local/open-weight runtime environments, Zed, VS Code, Workshop terminal CLI/TUI, OpenCode terminal/TUI, OpenCode desktop, and inline assistants. It is an example and contract, not a recommendation that every developer has those models.

Use this prompt to request role assignments:

```text
Using `.agents/models/selection.md`, `.agents/models/selection.schema.yaml`,
and `.agents/models/selection.template.yaml`, assign Architect, Implementer,
Reviewer, and Inline assistant roles from the model access and agent surfaces
I provide. Do not inspect secrets, provider configuration, account files,
private settings, or local runtime configuration.
```

---

<a name="delegate-agent-work"></a>

## Delegate agent work

Use the checked-in `.agents/` files when splitting work across planner, implementer, and reviewer threads.

1. Ask the Architect to read the request, inspect the relevant files, and produce an implementation packet with `.agents/templates/implementation-packet.md`.
2. Give the Implementer only the implementation packet and `.agents/roles/implementer.md`.
3. Run the Implementer from Workshop terminal mode unless a native panel can enforce Workshop-only shell commands.
4. Ask the Reviewer to inspect the diff, scope, and verification results with `.agents/roles/reviewer.md`.
5. If follow-up work is needed, ask the Reviewer to write a new focused implementation packet.

For the full `.agents` file layout, see [Workshop actions and agent workflows](./Reference:-Workshop-actions-and-agent-workflows).

---

<a name="prepare-wiki-context"></a>

## Prepare wiki context

The main repository does not clone the wiki automatically. From the main repository root, use a terminal on the Linux host to clone the separate wiki repository into `.wiki/` only when the task requires current documentation context:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

On the Linux host, pull the latest wiki content before reading it:

```bash
git -C .wiki pull --ff-only
```

Treat `.wiki/` as read-only unless a maintainer explicitly assigns direct wiki edits. For contributor changes, include a wiki update proposal in the agent response instead of committing `.wiki/` changes from the main repository checkout.
