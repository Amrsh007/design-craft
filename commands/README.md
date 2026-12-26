# Commands

Short slash commands that run one design-craft pass on existing work. Installed as a plugin they appear as
`/design-craft:critique`, `/design-craft:audit` and so on; copied into a project's own commands folder they
appear without the prefix.

| Command | Does | Changes files |
| --- | --- | --- |
| `brief` | Writes `PRODUCT.md` from what the project shows, asking only for gaps | `PRODUCT.md` only |
| `extract` | Turns existing CSS/HTML into draft tokens, near duplicates and off-grid values | Draft `DESIGN.md` only |
| `adapt` | Carries a design to another platform or size with that platform's conventions | Yes |
| `clarify` | Rewrites interface copy in plain Arabic and English | Copy only |
| `heuristic` | Reviews a flow against Nielsen's ten heuristics, by severity | No |
| `critique` | Scores the design on five axes and names the three fixes that matter most | No |
| `audit` | Runs the validator and the De-AI checklist, reports P0–P2 | No |
| `polish` | Fixes P1/P2 details: spacing rhythm, alignment, states, copy | Yes |
| `harden` | Adds the missing states, a11y, RTL and error handling | Yes |
| `stress` | Loads worst-case Arabic and English data and fixes what breaks | Yes |
| `quieter` | Removes visual noise while keeping the hierarchy | Yes |
| `bolder` | Adds contrast and character without breaking the system | Yes |

`<skill-dir>` in the commands means the folder that holds design-craft's `SKILL.md`.
Every command follows the same question rule: ask at most once, only when the answer changes the result,
and otherwise state the assumption and go on.

## Where these commands run
The files use the `$ARGUMENTS` placeholder of agent CLIs that load slash commands from a folder. In a chat
app without slash commands, paste the body of a command file and replace `$ARGUMENTS` with your request.
