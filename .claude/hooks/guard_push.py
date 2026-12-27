#!/usr/bin/env python3
"""PreToolUse hook: ask before a push.

The exact push and pull request commands /e2e-feature uses for its own
`feature/` step branches run without a prompt. A pull request may go into `main`
or into another `feature/` branch, because the steps are stacked. Any other push
asks. Any other pull request command is left to the normal permissions. This
replaces `ask` rules in settings.json, which no hook or skill can make exceptions
to.
"""

import json
import re
import shlex
import sys

BRANCH = r"feature/[a-z0-9]+(?:-[a-z0-9]+)*"

# Options, with or without a value, that can sit between `git` and `push`.
TOKEN = r"""(?:"[^"]*"|'[^']*'|[^\s"'])+"""
OPTIONS = rf"""["']?(?:\s+-{TOKEN}(?:\s+(?!-){TOKEN})?)*\s+"""
GUARDED = re.compile(rf"\bgit{OPTIONS}push\b")


def is_feature_push(command):
    return re.fullmatch(rf"git push -u origin {BRANCH}", command) is not None


def is_feature_pr(command):
    # Anything that could run a second command or expand to other text is refused.
    if re.search(r"[;&|<>`$\\\n]", command):
        return False
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    if words[:3] != ["gh", "pr", "create"] or len(words) != 11:
        return False
    options = dict(zip(words[3::2], words[4::2]))
    return (
        options.keys() == {"--base", "--head", "--title", "--body-file"}
        and re.fullmatch(rf"main|{BRANCH}", options["--base"]) is not None
        and re.fullmatch(BRANCH, options["--head"]) is not None
        and options["--body-file"].endswith(".md")
    )


def decide(command):
    command = command.strip()
    if is_feature_push(command) or is_feature_pr(command):
        return "allow", "Push or pull request for a feature/ branch"
    if GUARDED.search(command.replace("\\\n", " ")):
        return "ask", "Pushes need the developer's yes"
    return None


def main():
    decision = decide(json.load(sys.stdin)["tool_input"]["command"])
    if decision:
        print(
            json.dumps(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": decision[0],
                        "permissionDecisionReason": decision[1],
                    }
                }
            )
        )


if __name__ == "__main__":
    main()
