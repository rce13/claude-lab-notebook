# claude-lab-notebook Installation Guide

## Why Turn Sessions into Lab Notebooks?

When working with Claude Code, you've probably experienced:

- "I solved this before, but how did I do it?"
- "I've seen this error before. What was the fix last time?"
- "I can't remember what I worked on yesterday."

Claude Code stores every interaction, tool call, and error in session transcripts (`~/.claude/projects/*.jsonl`). But reading raw JSONL files is impractical.

**claude-lab-notebook** converts these transcripts into wet-lab notebook format. Like a real research notebook, it emphasizes **failures and the trial-and-error process**, not just successes.

## Installation

### 1. Get the Plugin

```bash
git clone https://github.com/ytongu/claude-lab-notebook.git ~/.claude/plugins/claude-lab-notebook
```

### 2. Verify

Start Claude Code and run:

```
/lab-notebook last
```

If a notebook is generated from your most recent session, you're all set.

## Usage

### Basic Commands

```
/lab-notebook              # All sessions from today
/lab-notebook last         # Most recent session only
/lab-notebook 2026-03-01   # Sessions from a specific date
/lab-notebook e4322930     # Specific session ID (first 8 chars is enough)
```

### What Gets Generated

#### 1. Metadata
- Project name, date/time, session ID, model used

#### 2. Summary Statistics
- User prompt count, tool call count, error count
- Tool usage breakdown (Bash, Read, Write, etc.)

#### 3. Trial & Error Record (Key Feature)

Each user prompt becomes a "Trial" entry:

- **[OK]**: Objective achieved
- **[FAIL]**: Failed with errors
- **[WARN]**: Partial errors but continued
- **[?]**: Unknown outcome

Each Trial includes:
- **Objective**: What was attempted
- **Steps**: List of tool calls executed
- **Errors**: Error messages encountered
- **Result**: Final outcome

#### 4. Session Timeline
- Chronological list of all events
- Errors highlighted in **bold**

### Output Location

Notebooks are saved to `~/lab-notebooks/`:

```
~/lab-notebooks/
├── 2026-03-01_e4322930.md
├── 2026-03-02_89373ada.md
└── 2026-03-03_3cdbb8ed.md
```

## Use Cases

### As a Research Journal

Run `/lab-notebook today` at the end of each day. Share with team members or advisors.

### Debugging Retrospective

After a complex debugging session, run `/lab-notebook last`. Get a clear record of what was tried, what failed, and how it was ultimately resolved.

### Weekly/Monthly Reports

Accumulate daily notebooks as material for weekly or monthly reports. Pairs well with cc-session-tools' `/weekly-report`.

## Direct Python Parser Usage

Use the Python script directly without the skill:

```bash
# Markdown output
python3 ~/.claude/plugins/claude-lab-notebook/scripts/parse_session.py \
  ~/.claude/projects/-your-project/session-id.jsonl

# JSON output (for integration with other tools)
python3 ~/.claude/plugins/claude-lab-notebook/scripts/parse_session.py \
  ~/.claude/projects/-your-project/session-id.jsonl json
```

## Uninstalling

```bash
rm -rf ~/.claude/plugins/claude-lab-notebook
```

## License

MIT
