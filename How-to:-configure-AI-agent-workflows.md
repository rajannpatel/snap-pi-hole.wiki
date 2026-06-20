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
4. Deselect the terminal tool and any extension tool that can run shell commands when the panel should not run commands on the host.
5. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette), run [`Chat: Manage Tool Approval`](https://code.visualstudio.com/docs/agents/reference/ai-settings), and review tool approvals when running terminal commands on the host is allowed but must require confirmation.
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
7. Review [Zed Tool Permissions](https://zed.dev/docs/ai/tool-permissions) through `agent.tool_permissions` when running terminal commands on the host is allowed but must require confirmation.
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

If a panel cannot enforce Workshop-only shell commands, assign Architect or Reviewer to the panel and use a terminal-backed Implementer launched from `tools/workshop-shell`.

Do not commit personal model choices, tool-permission rules, API keys, local agent server definitions, terminal profile overrides, or editor-specific enforcement settings.

---

<a name="provide-available-models"></a>

## Provide available models

Do not ask an AI agent to discover model access from local configuration. The repository cannot automatically detect which models are available in Zed, VS Code, an agent CLI, a model gateway, an inline assistant, or a local runtime.

Agents must not inspect secrets, API keys, provider configuration, account files, or private settings to discover model access. Provide the available model list manually from what is visible in the IDE model picker, agent CLI, inline assistant, model gateway, or local runtime.

Shared model-selection policy belongs in `.agents/models/selection.md`. Personal model inventories, filled assignment worksheets, provider notes, and local agent configuration do not belong in the repository.

Provide available models in the prompt, or save local notes only under ignored paths such as:

- `.agents/local/model-selection.md`
- `.agents/models/selection.local.md`
- `.agents/models/selection.personal.md`

Do not commit personal model choices, account-specific provider names, API keys, private gateway URLs, local runtime endpoints, or tool-permission rules.

Use this role-selection intent:

| Role | Selection intent |
| --- | --- |
| Architect | Strongest planning and deep-reasoning model available. |
| Implementer | Reliable coding model that follows narrow packets and stops on blockers. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

Provide the model list in this format:

```md
Available models:

Zed:
- Claude Opus 4.1
- Claude Sonnet 4.5

VS Code:
- GitHub Copilot GPT-5
- Claude Sonnet 4.5

Agent CLI:
- codex gpt-5
- claude sonnet

Inline assistant:
- GitHub Copilot

Model gateway:
- OpenRouter: Claude Opus 4.1, Claude Sonnet 4.5, Gemini 2.5 Pro

Local/open-weights:
- none
```

Use this prompt to request role assignments:

```text
Using `.agents/models/selection.md` and `.agents/templates/model-selection.md`,
assign Architect, Implementer, Reviewer, and Inline assistant roles from this
available model list. Do not inspect secrets or provider configuration.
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

The main repository does not clone the wiki automatically. Clone the separate wiki repository into `.wiki/` only when the task requires current documentation context:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

Pull the latest wiki content before reading it:

```bash
git -C .wiki pull --ff-only
```

Treat `.wiki/` as read-only unless a maintainer explicitly assigns direct wiki edits. For contributor changes, include a wiki update proposal in the agent response instead of committing `.wiki/` changes from the main repository checkout.
