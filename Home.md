The Pi-hole snap packages Pi-hole as a strictly confined snap for Linux systems that support `snapd`. It provides the Pi-hole FTL DNS engine, web administration interface, command-line wrapper, and snap-managed runtime state in a single package.

Use this documentation to install the snap, choose a supported deployment pattern, operate the service, understand the package architecture, and contribute to the project.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Start with the Pi-hole snap](#start-with-the-pi-hole-snap)**<br><sub>Install and explore a disposable environment</sub><br>
- **[Deploy the snap](#deploy-the-snap)**<br><sub>Choose a runtime target and installation guide</sub><br>
- **[Operate the service](#operate-the-service)**<br><sub>Configure, secure, back up, and troubleshoot Pi-hole</sub><br>
- **[Understand the architecture](#understand-the-architecture)**<br><sub>Learn how confinement, updates, and networking work</sub><br>
- **[Use reference material](#use-reference-material)**<br><sub>Look up supported systems, ports, commands, and configuration</sub><br>
- **[Contribute to the project](#contribute-to-the-project)**<br><sub>Build locally and improve the documentation</sub><br>
- **[Documentation structure](#documentation-structure)**<br><sub>Use tutorials, how-to guides, reference, and explanation</sub><br>

</details>

---

<a name="start-with-the-pi-hole-snap"></a>

## Start with the Pi-hole snap

Start with the tutorial if this is the first time using the Pi-hole snap. The tutorial installs the snap in a disposable Multipass VM, verifies DNS behavior, and removes the test environment when finished.

| Goal | Page |
| --- | --- |
| Install the snap in a disposable VM | [Getting started with the Pi-hole snap](./Tutorial:-getting-started) |
| Compare supported runtime targets | [Deployment environment comparison](./Reference:-deployment-environment-comparison) |
| Review supported deployment patterns | [Supported deployment patterns](./How-to:-supported-deployment-patterns) |

Most command examples in this wiki use Bash syntax. On Windows, run host-side Bash commands from Git Bash unless a guide labels a command block as `powershell`. Run Linux setup commands inside the Ubuntu WSL terminal when a guide refers to WSL2.

---

<a name="deploy-the-snap"></a>

## Deploy the snap

Choose the deployment guide that matches the target environment.

| Environment | Guide |
| --- | --- |
| Direct Linux host | [Install on Linux](./How-to:-install-on-Linux) |
| Ubuntu Core device | [Install on Ubuntu Core](./How-to:-install-on-Ubuntu-Core) |
| LXD container | [Install in a LXD container](./How-to:-install-in-a-LXD-container) |
| Multipass VM | [Install using Multipass](./How-to:-install-using-Multipass) |
| Cloud-init compatible VM or container | [Install using cloud-init](./How-to:-install-using-cloud-init) |

---

<a name="operate-the-service"></a>

## Operate the service

Use the operations guides after the snap is installed.

| Task | Guide |
| --- | --- |
| Resolve common operational issues | [Operator runbook](./How-to:-operator-runbook) |
| Configure DHCP service | [Configure DHCP](./How-to:-configure-DHCP) |
| Configure HTTPS with Caddy | [SSL for web interface using Caddy](./How-to:-SSL-for-web-interface-using-Caddy) |
| Back up and restore snap data | [Backups and restores](./How-to:-backups-and-restores) |
| Change the gravity update schedule | [Customize gravity update schedule](./How-to:-customize-gravity-update-schedule) |
| Migrate an existing Pi-hole installation | [Migrate from an existing install](./How-to:-migrate-from-an-existing-install) |
| Submit diagnostic information | [Submit a bug report](./How-to:-submit-a-bug-report) |

---

<a name="understand-the-architecture"></a>

## Understand the architecture

The explanation pages describe design decisions, runtime boundaries, and project architecture.

| Topic | Page |
| --- | --- |
| Snap packaging rationale and component layout | [Architecture and rationale](./Explanation:-architecture-and-rationale) |
| Host integration and DNS traffic flow | [Topology and architecture](./Explanation:-topology-and-architecture) |
| Strict confinement and snap interfaces | [Security model](./Explanation:-security-model) |
| Refresh behavior and rollback model | [Refresh behavior and updates](./Explanation:-refresh-behavior-and-updates) |
| Build-time patching and upstream adaptation | [Build-time scripting and patches](./Explanation:-build-time-scripting-and-patches) |
| Release channels and pipeline behavior | [Release pipelines and channels](./Explanation:-release-pipelines-and-channels) |
| SBOM generation and vulnerability analysis | [Software Bill of Materials](./Explanation:-software-bill-of-materials) |
| Unbound packaging decision | [Why Unbound is not bundled](./Explanation:-why-Unbound-is-not-bundled) |

---

<a name="use-reference-material"></a>

## Use reference material

The reference pages provide supported values, command behavior, ports, configuration keys, and compatibility details.

| Topic | Reference |
| --- | --- |
| Supported operating systems and architectures | [Supported systems](./Reference:-supported-systems) |
| Ports and firewall requirements | [Ports and firewall](./Reference:-ports-and-firewall) |
| Network compatibility and conflict sources | [Networking compatibility](./Reference:-networking-compatibility) |
| Native snap configuration keys | [Native configuration](./Reference:-native-configuration) |
| CLI wrapper behavior | [CLI wrapper commands](./Reference:-CLI-wrapper-commands) |
| SBOM and VEX artifacts | [SBOM and VEX artifacts](./Reference:-SBOM-and-VEX-artifacts) |

---

<a name="contribute-to-the-project"></a>

## Contribute to the project

Use the contributor documentation to build the snap locally, run project checks, and update the wiki.

| Goal | Page |
| --- | --- |
| Build and test the snap locally | [Packaging a snap locally](./Tutorial:-packaging-a-snap-locally) |
| Choose an editor or AI agent setup guide | [IDE and AI agent setup](./How-to:-IDE-and-AI-agent-integration) |
| Set up VS Code | [Set up VS Code for development](./How-to:-set-up-VS-Code-for-development) |
| Set up Zed | [Set up Zed for development](./How-to:-set-up-Zed-for-development) |
| Configure AI agent workflows | [Configure AI agent workflows](./How-to:-configure-AI-agent-workflows) |
| Look up Workshop actions and task names | [Workshop actions and agent workflows](./Reference:-Workshop-actions-and-agent-workflows) |
| Review historical VM workflows | [Legacy VM workflows](./Reference:-legacy-VM-workflows) |
| Contribute documentation changes | [Contribute to the wiki](./How-to:-contribute-to-the-wiki) |

---

<a name="documentation-structure"></a>

## Documentation structure

This wiki follows the Diátaxis documentation structure.

| Type | Purpose | Starting point |
| --- | --- | --- |
| Tutorials | Learn by completing a guided, disposable workflow. | [Getting started with the Pi-hole snap](./Tutorial:-getting-started) |
| How-to guides | Complete a practical task with ordered steps. | [Supported deployment patterns](./How-to:-supported-deployment-patterns) |
| Reference | Look up technical facts, commands, options, and compatibility data. | [Supported systems](./Reference:-supported-systems) |
| Explanation | Understand architecture, rationale, and background topics. | [Architecture and rationale](./Explanation:-architecture-and-rationale) |
