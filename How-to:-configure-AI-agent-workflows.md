Configure AI agent workflows to contribute to the Pi-hole snap. Perform these configuration steps after launching the Workshop container and verifying that the `Workshop: Doctor` preflight check passes in VS Code or Zed.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Choose an agent UI mode](#choose-an-agent-UI-mode)**<br><sub>Select Workshop terminal mode or native panel mode</sub><br>
- **[Configure native panel permissions](#configure-native-panel-permissions)**<br><sub>Restrict terminal command tools</sub><br>
- **[Provide available models](#provide-available-models)**<br><sub>Assign models without inspecting secrets</sub><br>
- **[Delegate agent tasks](#delegate-agent-tasks)**<br><sub>Use architect, implementer, and reviewer roles</sub><br>
- **[Prepare wiki context](#prepare-wiki-context)**<br><sub>Read or propose documentation updates</sub><br>

</details>

---

<a name="choose-an-agent-UI-mode"></a>

## Choose an agent UI mode

This repository supports two agent UI modes under a single mandatory execution policy: execute all shell commands for this project within the Workshop container.

| Mode | Use case | Required command boundary |
| --- | --- | --- |
| Workshop terminal mode | Bounded implementation and command-running execution. | Start the agent from `tools/workshop-shell` or the `Workshop: Shell` task. |
| Native panel mode | Planning, design reviews, or human-steered inline edits. | Disable, deny, or confirmation-gate terminal command tools unless they run Workshop entry points. |

Prefer Workshop terminal mode for command-running agents.

To start a terminal-backed agent:

1. Open the `Workshop: Shell` task from VS Code or Zed, or run `tools/workshop-shell` from the repository root.
2. Start the agent CLI or terminal UI from the Workshop shell.
3. Give the agent this request:
   ```text
   read .agents/README.md, AGENTS.md, and the relevant policy files under .agents/
   ```
4. Instruct the agent to run the role preflight command to verify its model, surface, and permissions:
   ```bash
   workshop run snap-pi-hole -- agent-role <role>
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

Assign models and configure agent surfaces without exposing API keys, secrets, or gateway URLs. The repository cannot automatically detect model access or surface availability across Zed, VS Code, agent command-line interfaces, OpenCode, model gateways, inline assistants, or local runtime environments.

Provide model access and agent surface details manually from what is visible in the IDE model picker, agent CLI, OpenCode configuration, inline assistant, model gateway, or local runtime.

### Define available models in YAML

Define available models and agent surfaces in a local YAML configuration.

- Model access identifies direct providers, gateways such as OpenRouter, or local runtime environments.
- Agent surfaces identify where a model can be used. Zed, VS Code, Inline assistant, and Workshop terminal CLI/TUI are assumed available; list additional surfaces such as OpenCode terminal/TUI or OpenCode desktop separately.

A model visible in one surface must not be assumed available in another surface. Developers may provide model access and agent surface details in the prompt, or save personal model inventories under ignored local paths. Use `.agents/local/model-selection.yaml` by default. Use the alternatives only when matching an existing local convention or keeping several personal variants:

- `.agents/local/model-selection.yaml` for the normal local inventory.
- `.agents/models/selection.local.yaml` when local overrides sit beside the shared model-selection files.
- `.agents/models/selection.personal.yaml` when keeping a named personal variant separate from other local files.

Do not commit personal model choices, provider account details, API keys, private gateway URLs, local runtime endpoints, or editor-specific tool permissions.

### Delegate role selection to the AI agent

Provide a list of available models and gateways to have the AI agent determine the optimal assignments for each role from the available options. The repository provides both YAML schemas and templates to guide the AI agent during this process.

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
   - Architect: choose the strongest planning and deep-reasoning model available on a suitable surface.
   - Implementer: choose a reliable coding model only on a surface whose shell commands are Workshop-routed.
   - Reviewer: choose a strong reasoning and bug-finding model for a separate review pass.
   - Inline assistant: choose an editor-native assistant for small human-steered edits.

   Model availability rules:
   - A model listed under one provider, gateway, runtime, or surface is not automatically available anywhere else.
   - A model visible in a gateway is not automatically configured in an editor panel or terminal UI.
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
   - Architect
   - Implementer
   - Reviewer
   - Inline assistant
   ```

Role selection must respect the following intent:

| Role | Selection intent |
| --- | --- |
| Architect | Strongest planning and deep-reasoning model available on a suitable surface. |
| Implementer | Reliable coding model on a surface whose shell commands are Workshop-routed. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass on a suitable surface. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

---

<a name="delegate-agent-tasks"></a>

## Delegate agent tasks

Once `.agents/local/model-selection.yaml` is complete, configure the agent launch prompts and enforce the multi-agent workflow roles.

### Configure role-specific launch prompts

Configure role-specific launch prompts to ensure that agents operate strictly within their assigned roles:

- **Zed Architect prompt**
   `You are the Architect for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Architect permissions.`
- **Workshop Implementer prompt**
   `You are the Implementer for snap-pi-hole. Read .agents/local/model-selection.yaml and act only within Implementer permissions.`

### Verify and bootstrap agent roles

Ensure the agent bootstraps and verifies its role assignments immediately upon launch:

1. If the role is unassigned or unknown at launch, the agent must treat itself as unassigned/router and halt execution immediately before reading/editing files or implementing any changes.
2. Run the role preflight verification command before planning:
   ```bash
   workshop run snap-pi-hole -- agent-role <role>
   ```
   This command verifies the agent's assigned model, surface type, and permitted execution environment.

Always begin new prompts for this project with this exact copy-pasteable line:

```text
use a multi-agent workflow as defined in this repo
```

Add your specific task or request immediately after this line.

When the multi-agent workflow is requested, the current planning thread acts as the Architect unless it runs on the selected Implementer model and Workshop-routed surface. The Architect must produce one implementation packet and stop. It must not edit project files, run implementation commands, or apply the packet.

### Run delegation with automatic handoff

Use the automatic handoff action to validate environment configurations and launch the Implementer CLI directly inside the Workshop container.

To execute an automatic handoff:

1. Generate the implementation packet from the Architect thread and save the output to a local Markdown file (e.g., `implementation_packet.md`).
2. Run the handoff action from the repository root:
   ```bash
   workshop run snap-pi-hole -- handoff-implementer implementation_packet.md
   ```
   This script validates the packet file path, verifies that the target Implementer surface is Workshop-routed and compliant based on `.agents/local/model-selection.yaml`, adds the required instructions to the beginning, and launches the Implementer in the interactive agent CLI (`agent`).

### Run delegation with manual handoff

Use manual handoff procedures when the orchestrating agent does not support automatic command execution or when executing tasks step-by-step.

To execute a manual handoff:

1. Stop the Architect thread after it generates the implementation packet.
2. Open the Workshop shell from your host terminal using `tools/workshop-shell` or `workshop run snap-pi-hole -- shell`.
3. Start the configured Implementer agent CLI.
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
3. Boot the agent initially in the unassigned/router mode to inspect the repository.
4. Perform implementation edits only after defining a clear plan, and run the BATS and lint suites in the Workshop container to verify changes before completion.

### Handle an unavailable implementer

If the selected Implementer is unavailable, out of credits, or cannot be launched through Workshop, delegated implementation is blocked. Do not let the Architect, Reviewer, native panel, or a generic platform sub-agent apply the packet.

Return a blocker report and ask the developer to choose one path:

- Update `.agents/local/model-selection.yaml` with a new Workshop-routed Implementer.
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
