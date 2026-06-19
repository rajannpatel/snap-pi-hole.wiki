This reference lists Workshop commands, project actions, editor tasks, and AI agent constraints for contributors to the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Execution boundary](#execution-boundary)**<br><sub>Host, editor, agent, and Workshop roles</sub><br>
- **[Lifecycle commands](#lifecycle-commands)**<br><sub>Workshop launch, refresh, and inspection commands</sub><br>
- **[Project actions](#project-actions)**<br><sub>Named actions exposed by Workshop</sub><br>
- **[Editor tasks](#editor-tasks)**<br><sub>Committed VS Code and Zed task names</sub><br>
- **[Agent configuration](#agent-configuration)**<br><sub>Instruction files and runtime environment values</sub><br>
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

| Editor | Task | Purpose |
| --- | --- | --- |
| VS Code | `Workshop: Open Check` | Report missing or stale Workshop setup when the folder opens. |
| VS Code | `Workshop: Launch` | Run `workshop launch snap-pi-hole`. |
| VS Code | `Workshop: Doctor` | Run `workshop run snap-pi-hole -- doctor`. |
| VS Code | `Workshop: Refresh` | Run `workshop refresh snap-pi-hole`. |
| VS Code | `Workshop: Context` | Run `workshop run snap-pi-hole -- context`. |
| Zed | `Workshop: Launch` | Run `workshop launch snap-pi-hole`. |
| Zed | `Workshop: Doctor` | Run `workshop run snap-pi-hole -- doctor`. |
| Zed | `Workshop: Refresh` | Run `workshop refresh snap-pi-hole`. |
| Zed | `Workshop: Context` | Run `workshop run snap-pi-hole -- context`. |

---

<a name="agent-configuration"></a>

## Agent configuration

| File or value | Purpose |
| --- | --- |
| `AGENTS.md` | Repository instruction source for AI coding agents. |
| `.zed/settings.json` | Project-level Zed configuration that can set `"custom_instructions": "AGENTS.md"`. |
| Global editor settings | Location for API keys and model configuration. |
| `workshop run --env <KEY>=<VALUE> snap-pi-hole -- <action>` | Runtime environment value passing for Workshop actions. |

---

<a name="local-helper-files"></a>

## Local helper files

| Path | Purpose |
| --- | --- |
| `.workshop-local/` | Ignored directory for personal wrappers, aliases, prompt fragments, notes, and temporary experiments. |
| `.workshop-local/run.sh` | Optional local wrapper around Workshop actions. |
| `.workshop-local/last-context.txt` | Optional local capture of Workshop context output. |

Workshop does not merge alternate local Workshop definition files from `.workshop-local/`. Shared SDKs, mounts, connections, and actions belong in `workshop.yaml`.
