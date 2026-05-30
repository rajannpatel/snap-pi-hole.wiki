Welcome! This guide outlines the steps required to set up a local environment for contributing to this wiki documentation. To maintain high prose quality and structure across all pages, this repository uses **pre-commit** hooks and the **Vale** prose linter.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[🛠️ Step-by-Step Setup](#step-by-step-setup)**<br><sub>Configure the local development environment</sub><br>
- **[⚙️ How the Configurations Work](#how-the-configurations-work)**<br><sub>Explanation of pre-commit and Vale configurations</sub><br>
- **[📏 Style Guide & Linter Rules](#style-guide--linter-rules)**<br><sub>Formatting, Diátaxis, and custom rules</sub><br>
- **[🔍 Local Verification](#local-verification)**<br><sub>Verify files before submitting contributions</sub><br>

</details>

---

<a name="step-by-step-setup"></a>
## 🛠️ Step-by-Step Setup

Follow these steps to configure the local development environment:

### 1. Install prerequisites
Install `pre-commit` and `vale` on the system.

* **Install pre-commit**
   
   Install `pre-commit` using Ubuntu's `apt` repository rather than the Snap store, as the apt repository contains a much more recent version (4.x vs 1.x):
  ```bash
  sudo apt update
  sudo apt install -y pre-commit
  ```
* **Install Vale**
   
   Vale is not packaged in the standard Ubuntu apt repositories. Install `vale` from the Snap store instead:
  ```bash
  sudo snap install vale --classic
  ```

### 2. Initialize Git submodules
This repository uses the Canonical Documentation Style Guide as its base. The rules are stored in a submodule under `.vale/canonical-repo`. After cloning the wiki repository, initialize and update this submodule:
```bash
git submodule update --init --recursive
```

### 3. Register the pre-commit hooks
Run the following command in the root of the repository to register the Git hooks:
```bash
pre-commit install
```
This ensures that running `git commit` triggers the linter to check modified files automatically.

---

<a name="how-the-configurations-work"></a>
## ⚙️ How the Configurations Work

### Pre-commit Configuration (`.pre-commit-config.yaml`)
The pre-commit configuration hooks into Vale to run quality checks on contributions automatically. Here is the configuration:
- **`files ^[^/]+\.md$`**
   
   This filter limits linter execution to Markdown files located in the root directory of the repository. This prevents the linter from running on files inside submodules or subdirectories like `.vale/`.
- **`args [--minAlertLevel=error]`**
   
   This restricts the linter to outputting and blocking commits only on **errors**. Warnings and suggestions are ignored during pre-commit checks to avoid unnecessary friction.

### Vale Configuration (`.vale.ini`)
Vale parses `.vale.ini` to understand which styles and rules to apply to different types of files:
- **Styles Path**
   
   Located at `.vale/styles`.
- **Vocabulary**
   
   Uses the `Canonical` vocabulary to allow project-specific terms (such as "Pi-hole", "Snapcraft", etc.) without flagging them as spelling errors.
- **Base Style**
   
   All Markdown files (`*.md`) inherit from the `Canonical` style guide, with the exception of the upstream `Canonical.025a-latinisms-with-english-equivalents` rule which is deactivated due to compatibility issues.

---

<a name="style-guide--linter-rules"></a>
## 📏 Style Guide & Linter Rules

The wiki enforces standard formatting rules, structural guidelines (based on the Diátaxis framework), and custom style requirements.

### 1. Diátaxis Information Architecture Rules
Depending on the type of guide, specific rules are activated to maintain the correct tone:
* **How-to Guides**
   
   Saved with the `How-to:-*.md` filename pattern.
  * Rule: `Diataxis.HowToAvoidExplanation` (Error)
  * How-to guides must be task-oriented. Avoid conceptual explanations and focus purely on step-by-step instructions. Avoid phrases like *"in this guide `we` will explain"* or *"understand how this works"*.
* **Reference Guides**
   
   Saved with the `Reference:-*.md` filename pattern.
  * Rule: `Diataxis.ReferenceObjective` (Error)
  * Reference guides must be strictly objective, factual, and neutral. Subjective or informal terms like *"easy"*, *"simple"*, *"amazing"*, *"simply"*, or *"don't worry"* are prohibited.
* **Explanation Guides**
   
   Saved with the `Explanation:-*.md` filename pattern.
  * Rule: `Diataxis.ExplanationAvoidSteps` (Error)
  * Explanation guides must focus on concepts, rationale, and architecture. Step-by-step commands (such as `apt install`, `snap install`, or `git clone`) belong in a How-to guide or Tutorial and are blocked here.

### 2. Custom Style Rules
A set of custom rules is enforced in this repository under `.vale/styles/Custom/`:
* **Pronouns**
   
   Enforced by the `Custom.Pronouns` rule.
  * Do not use first-person singular or plural pronouns (e.g., `I`, `me`, `my`, `mine`, `we`, `us`, `our`, `ours`). Use a neutral, passive voice or direct instructional tone instead.
* **Bold Colons**
   
   Enforced by the `Custom.BoldColon` rule.
  * Boldface text must not end with a colon inside the formatting tags.
  * ❌ *Incorrect:* <b>Example:</b> This is a test. (Or bold text ending with a colon inside the formatting tags).
  * ✅ *Correct:* `**Example**: This is a test.`
* **Bold Bullets**
   
   Enforced by the `Custom.BoldBullet` rule.
  * List items starting with a bold header must not contain colons (either inside or outside the bold tags), must be followed by a newline and a blank line, and descriptions must be indented by exactly 3 spaces relative to the bullet.
* **Snapcraft Link Formatting**
   
   Enforced by the `Custom.SnapcraftLink` rule.
  * Links referencing the snap store website must link the domain name `snapcraft.io` in its entirety. Do not link just the word `snapcraft` and leave the `.io` outside of the link syntax.
  * ❌ *Incorrect:* `\[snapcraft\]\(https://snapcraft.io\).io`
  * ✅ *Correct:* `[snapcraft.io](https://snapcraft.io)`
* **H4 Heading Separators**
   
   Enforced by the `Custom.H4Sandwich` rule.
  * All H4 headings (`####`) must be sandwiched immediately between horizontal rule separators (`---`). There must be no blank lines or text between the horizontal rules and the heading itself (with the exception of optional HTML anchors like `<a name="..."></a>` placed immediately above the heading). This rule does not apply to `_Sidebar.md` to prevent navigation clutter.
  * ❌ *Incorrect:*
    ```markdown
    
    #### Required for status and diagnostics
    Connect the network-observe interface...
    ```
  * ✅ *Correct:*
    ```markdown
    ---
    #### Required for status and diagnostics
    ---
    
    Connect the network-observe interface...
    ```
* **H1 Heading Restriction**
   
   Enforced by the `check-toc` pre-commit hook.
  * Documentation pages (excluding `_Sidebar.md`) must not start with an H1 header (`# Heading`). The page title is determined by the wiki page name; pages should begin directly with their introductory text.
  * ❌ *Incorrect:*
    ```markdown
    # How to contribute to the wiki
    
    Welcome! This guide outlines...
    ```
  * ✅ *Correct:*
    ```markdown
    Welcome! This guide outlines...
    ```
* **Table of Contents (TOC)**
   
   Enforced by the `Custom.TOC`, `Custom.NoExternalLinksInTOC` rules, and the `check-toc` pre-commit hook.
  * All documentation pages (excluding `_Sidebar.md`) must contain a Table of Contents block defined inside `<details>` tags.
  * TOC items must be unnumbered links and must be followed by a subtext description on the next line.
  * External links (`http://` or `https://`) are prohibited within the Table of Contents block. TOC items must point to internal document headers.

---

<a name="local-verification"></a>
## 🔍 Local Verification

Verify the work locally before committing:

1. **Verify via pre-commit**
   
   To test all files against pre-commit hooks manually, run:
   ```bash
   pre-commit run --all-files
   ```
2. **Verify via Vale**
   
   To lint files directly using Vale, run:
   ```bash
   vale .
   # Or lint a specific file
   vale How-to:-contribute-to-the-wiki.md
   ```
