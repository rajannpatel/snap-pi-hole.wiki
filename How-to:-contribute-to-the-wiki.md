Set up the local wiki authoring environment before editing documentation. The wiki uses pre-commit hooks and Vale to enforce Markdown structure, Diátaxis page types, and Canonical style rules.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install authoring tools](#install-authoring-tools)**<br><sub>Install pre-commit and Vale</sub><br>
- **[Initialize style rules](#initialize-style-rules)**<br><sub>Fetch Canonical rule submodules</sub><br>
- **[Register pre-commit hooks](#register-pre-commit-hooks)**<br><sub>Run checks before commits</sub><br>
- **[Apply wiki style rules](#apply-wiki-style-rules)**<br><sub>Write pages that pass local validation</sub><br>
- **[Verify documentation changes](#verify-documentation-changes)**<br><sub>Run Vale and structural checks</sub><br>

</details>

---

<a name="install-authoring-tools"></a>

## Install authoring tools

Install `pre-commit` and `vale` on the authoring machine.

On Ubuntu, install `pre-commit` with `apt`:

```bash
sudo apt update
sudo apt install -y pre-commit
```

Install Vale from the Snap Store:

```bash
sudo snap install vale --classic
```

---

<a name="initialize-style-rules"></a>

## Initialize style rules

Initialize the submodules that provide the Canonical Documentation Style Guide rules:

```bash
git submodule update --init --recursive
```

The wiki Vale configuration reads local rules from `.vale/styles` and shared Canonical rules from the initialized submodule.

---

<a name="register-pre-commit-hooks"></a>

## Register pre-commit hooks

Register the hooks from the repository root:

```bash
pre-commit install
```

The hooks run Vale, verify the custom table of contents format, and check Snapcraft link formatting for Markdown files in the wiki root.

---

<a name="apply-wiki-style-rules"></a>

## Apply wiki style rules

Use the following rules when editing wiki pages:

- Match the filename to the Diátaxis page type, such as `How-to:-*.md`, `Reference:-*.md`, or `Explanation:-*.md`.
- Start pages with a short introduction, not an H1 heading.
- Include the required `<details>` table of contents block.
- Keep TOC links internal and make each TOC item match the anchored heading text.
- Use numbered lists for ordered procedures.
- Use bullets for prerequisites, options, and non-sequential information.
- Wrap commands, paths, ports, configuration keys, and package names in backticks.
- Use descriptive link text instead of `here` or `click here`.
- Avoid first-person pronouns.
- Keep bold list labels on their own line with the description indented beneath them.

---

<a name="verify-documentation-changes"></a>

## Verify documentation changes

Run all pre-commit checks:

```bash
pre-commit run --all-files
```

Run Vale directly for one file:

```bash
vale 'How-to:-contribute-to-the-wiki.md'
```

Run the custom TOC checker directly when editing headings or TOC entries:

```bash
python3 .hooks/check_toc.py 'How-to:-contribute-to-the-wiki.md'
```
