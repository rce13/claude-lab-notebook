#!/usr/bin/env python3
"""
Claude Code session transcript parser for lab-notebook generation.
Parses JSONL transcript files and extracts structured events.
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path


def parse_transcript(filepath):
    """Parse a JSONL transcript file into structured events."""
    events = []

    with open(filepath, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            rec_type = record.get("type")
            timestamp = record.get("timestamp", "")

            if rec_type == "user":
                msg = record.get("message", {})
                content = msg.get("content", "")
                # Extract user text
                if isinstance(content, str):
                    user_text = content
                elif isinstance(content, list):
                    parts = []
                    tool_results = []
                    for item in content:
                        if isinstance(item, dict):
                            if item.get("type") == "text":
                                parts.append(item.get("text", ""))
                            elif item.get("type") == "tool_result":
                                tool_results.append({
                                    "tool_use_id": item.get("tool_use_id", ""),
                                    "content": str(item.get("content", ""))[:500],
                                    "is_error": item.get("is_error", False),
                                })
                        elif isinstance(item, str):
                            parts.append(item)
                    user_text = "\n".join(parts)
                    if tool_results:
                        events.append({
                            "type": "tool_results",
                            "timestamp": timestamp,
                            "results": tool_results,
                        })
                        continue
                else:
                    user_text = str(content)

                # Skip claude-mem observer messages
                if "Claude-Mem" in user_text[:100] or "observed_from_primary_session" in user_text[:200]:
                    continue

                if user_text.strip():
                    events.append({
                        "type": "user_input",
                        "timestamp": timestamp,
                        "text": user_text[:2000],
                    })

            elif rec_type == "assistant":
                msg = record.get("message", {})
                content = msg.get("content", [])
                model = msg.get("model", "unknown")
                usage = msg.get("usage", {})

                if isinstance(content, list):
                    for item in content:
                        if not isinstance(item, dict):
                            continue
                        item_type = item.get("type")

                        if item_type == "text":
                            text = item.get("text", "")
                            if text.strip():
                                events.append({
                                    "type": "assistant_text",
                                    "timestamp": timestamp,
                                    "text": text[:3000],
                                    "model": model,
                                })

                        elif item_type == "tool_use":
                            tool_name = item.get("name", "unknown")
                            tool_input = item.get("input", {})
                            events.append({
                                "type": "tool_call",
                                "timestamp": timestamp,
                                "tool": tool_name,
                                "input": _summarize_tool_input(tool_name, tool_input),
                            })

    return events


def _summarize_tool_input(tool_name, tool_input):
    """Create a concise summary of tool input."""
    if tool_name == "Bash":
        return tool_input.get("command", "")[:300]
    elif tool_name == "Read":
        return tool_input.get("file_path", "")
    elif tool_name == "Write":
        return f"Write to {tool_input.get('file_path', '?')}"
    elif tool_name == "Edit":
        return f"Edit {tool_input.get('file_path', '?')}"
    elif tool_name in ("Glob", "Grep"):
        pattern = tool_input.get("pattern", "")
        path = tool_input.get("path", "")
        return f"{pattern} in {path}" if path else pattern
    elif tool_name == "WebSearch":
        return tool_input.get("query", "")
    elif tool_name == "WebFetch":
        return tool_input.get("url", "")
    elif tool_name == "Agent":
        return tool_input.get("prompt", "")[:200]
    else:
        return json.dumps(tool_input, ensure_ascii=False)[:200]


def extract_trial_and_error(events):
    """Identify trial-and-error patterns: attempts, failures, retries, successes."""
    trials = []
    current_trial = None

    for event in events:
        if event["type"] == "user_input":
            if current_trial:
                trials.append(current_trial)
            current_trial = {
                "objective": event["text"][:200],
                "timestamp": event["timestamp"],
                "steps": [],
                "errors": [],
                "outcome": "unknown",
            }

        elif event["type"] == "tool_call" and current_trial:
            current_trial["steps"].append({
                "tool": event["tool"],
                "action": event["input"][:150],
                "timestamp": event["timestamp"],
            })

        elif event["type"] == "tool_results" and current_trial:
            for result in event["results"]:
                if result["is_error"]:
                    current_trial["errors"].append({
                        "content": result["content"][:300],
                        "timestamp": event["timestamp"],
                    })
                    current_trial["outcome"] = "error"

        elif event["type"] == "assistant_text" and current_trial:
            text_lower = current_trial.get("last_response", "").lower()
            # Detect error/failure keywords
            error_keywords = ["error", "fail", "cannot", "unable", "exception",
                              "traceback", "not found", "permission denied",
                              "エラー", "失敗", "できません"]
            success_keywords = ["success", "complete", "done", "finished",
                                "完了", "成功", "できました"]
            text = event["text"].lower()
            if any(kw in text for kw in error_keywords):
                if current_trial["outcome"] != "error":
                    current_trial["outcome"] = "partial_error"
            if any(kw in text for kw in success_keywords):
                current_trial["outcome"] = "success"

            current_trial["last_response"] = event["text"][:500]

    if current_trial:
        trials.append(current_trial)

    return trials


def generate_notebook(session_file, output_format="markdown"):
    """Generate a lab notebook entry from a session transcript."""
    events = parse_transcript(session_file)
    if not events:
        return None

    trials = extract_trial_and_error(events)

    # Session metadata
    first_ts = events[0].get("timestamp", "")
    last_ts = events[-1].get("timestamp", "")
    session_id = Path(session_file).stem
    project = Path(session_file).parent.name

    # Count statistics
    user_inputs = [e for e in events if e["type"] == "user_input"]
    tool_calls = [e for e in events if e["type"] == "tool_call"]
    errors = [e for e in events if e["type"] == "tool_results"
              and any(r["is_error"] for r in e["results"])]

    # Tool usage breakdown
    tool_counts = {}
    for e in tool_calls:
        tool = e["tool"]
        tool_counts[tool] = tool_counts.get(tool, 0) + 1

    notebook = {
        "session_id": session_id,
        "project": project,
        "date": first_ts[:10] if first_ts else "unknown",
        "start_time": first_ts,
        "end_time": last_ts,
        "stats": {
            "user_prompts": len(user_inputs),
            "tool_calls": len(tool_calls),
            "errors": len(errors),
            "tool_breakdown": tool_counts,
        },
        "trials": trials,
        "events": events,
    }

    if output_format == "json":
        return json.dumps(notebook, indent=2, ensure_ascii=False)
    else:
        return format_markdown(notebook)


def format_markdown(notebook):
    """Format notebook data as a wet-lab-style Markdown document."""
    lines = []
    date = notebook["date"]
    project = notebook["project"].replace("-", "/").lstrip("/")

    lines.append(f"# Lab Notebook: {date}")
    lines.append(f"")
    lines.append(f"**Project**: `{project}`")
    lines.append(f"**Session**: `{notebook['session_id'][:8]}...`")

    if notebook["start_time"] and notebook["end_time"]:
        start = notebook["start_time"][11:16]
        end = notebook["end_time"][11:16]
        lines.append(f"**Time**: {start} - {end} UTC")

    lines.append(f"")

    # Statistics
    stats = notebook["stats"]
    lines.append(f"## Summary Statistics")
    lines.append(f"")
    lines.append(f"| Metric | Count |")
    lines.append(f"|--------|-------|")
    lines.append(f"| User prompts | {stats['user_prompts']} |")
    lines.append(f"| Tool calls | {stats['tool_calls']} |")
    lines.append(f"| Errors encountered | {stats['errors']} |")
    lines.append(f"")

    if stats["tool_breakdown"]:
        lines.append(f"**Tools used**: {', '.join(f'{k}({v})' for k, v in sorted(stats['tool_breakdown'].items(), key=lambda x: -x[1]))}")
        lines.append(f"")

    # Trial and Error Record
    lines.append(f"---")
    lines.append(f"")
    lines.append(f"## Trial & Error Record")
    lines.append(f"")

    for i, trial in enumerate(notebook["trials"], 1):
        outcome_icon = {"success": "OK", "error": "FAIL", "partial_error": "WARN", "unknown": "?"}
        icon = outcome_icon.get(trial["outcome"], "?")

        lines.append(f"### Trial {i} [{icon}]")
        lines.append(f"")

        # Objective
        obj = trial["objective"].split("\n")[0][:150]
        lines.append(f"**Objective**: {obj}")
        lines.append(f"")

        # Steps
        if trial["steps"]:
            lines.append(f"**Steps**:")
            for step in trial["steps"][:10]:
                action = step["action"][:100].replace("\n", " ")
                lines.append(f"- `{step['tool']}`: {action}")
            if len(trial["steps"]) > 10:
                lines.append(f"- ... (+{len(trial['steps']) - 10} more steps)")
            lines.append(f"")

        # Errors
        if trial["errors"]:
            lines.append(f"**Errors**:")
            for err in trial["errors"]:
                err_text = err["content"][:200].replace("\n", " ")
                lines.append(f"- {err_text}")
            lines.append(f"")

        # Outcome
        if trial.get("last_response"):
            resp = trial["last_response"][:300].replace("\n", " ")
            lines.append(f"**Result**: {resp}")
            lines.append(f"")

    # Key events timeline
    lines.append(f"---")
    lines.append(f"")
    lines.append(f"## Session Timeline")
    lines.append(f"")

    for event in notebook["events"]:
        ts = event.get("timestamp", "")[11:19]
        if event["type"] == "user_input":
            text = event["text"].split("\n")[0][:100]
            lines.append(f"- **{ts}** USER: {text}")
        elif event["type"] == "tool_call":
            action = event["input"][:80].replace("\n", " ")
            lines.append(f"- {ts} `{event['tool']}`: {action}")
        elif event["type"] == "tool_results":
            for r in event["results"]:
                if r["is_error"]:
                    err = r["content"][:80].replace("\n", " ")
                    lines.append(f"- {ts} **ERROR**: {err}")

    lines.append(f"")
    lines.append(f"---")
    lines.append(f"*Generated by claude-lab-notebook*")

    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 parse_session.py <session.jsonl> [json|markdown]", file=sys.stderr)
        sys.exit(1)

    session_file = sys.argv[1]
    fmt = sys.argv[2] if len(sys.argv) > 2 else "markdown"

    if not os.path.exists(session_file):
        print(f"Error: {session_file} not found", file=sys.stderr)
        sys.exit(1)

    result = generate_notebook(session_file, fmt)
    if result:
        print(result)
    else:
        print("No events found in transcript.", file=sys.stderr)
        sys.exit(1)
