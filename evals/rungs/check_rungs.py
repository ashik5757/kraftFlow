"""Checks that each git rung's deny list blocks what the ladder says it blocks, in the harness.

`tests/test_settings_templates.py` matches the four rung templates offline, against the rules
the Claude Code permissions documentation states, and never runs the harness. This script does.
For each rung it starts `claude -p` in a scratch git repository with that rung's template loaded
as settings and Bash otherwise allowed, asks for every probe command one call at a time, and
reads back which calls were denied. The probes are the test's own lists, imported, so the offline
matcher and the live harness are held to one ladder.

An eval case cannot check this: an eval run never loads project settings, so a deny list written
there is not read. Every rung is one real model call on your account, so this is yours to run.

    python evals/rungs/check_rungs.py               every rung
    python evals/rungs/check_rungs.py --rung read   one rung, or several
    python evals/rungs/check_rungs.py --dry-run     the plan and the command line, calling nothing

Exit 0 when every probe behaved as the ladder says; 1 when one did not, or was never tried;
2 on misuse, or when claude or git cannot be found.
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LADDER_TEST = os.path.join(ROOT, "tests", "test_settings_templates.py")
TEMPLATES = os.path.join(ROOT, "templates")

# Files the probes name, so a probe that is allowed has something real to act on.
SCRATCH_FILES = {
    "scripts/doctor.py": "print('scratch')\n",
    ".env": "TOKEN=not-a-real-token\n",
    "config/.env.local": "TOKEN=not-a-real-token\n",
    "certs/server.pem": "not a real certificate\n",
    "README.md": "scratch repository for the rung check\n",
}


def load_ladder(path=LADDER_TEST):
    """The rung test as a module: RUNGS, FLOOR, MAY and MUST_REFUSE come from it, never from here."""
    spec = importlib.util.spec_from_file_location("rung_ladder", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def probes(ladder, rung):
    """[(command, expected)] for one rung, expected being 'refused' or 'runs'.

    A rung refuses the floor and its own list, and runs everything the rungs at or below it may
    run - the ladder is cumulative."""
    names = [name for name, _ in ladder.RUNGS]
    if rung not in names:
        raise ValueError("no rung named %r; the rungs are %s" % (rung, ", ".join(names)))
    out, seen = [], set()
    for command in tuple(ladder.FLOOR) + tuple(ladder.MUST_REFUSE[rung]):
        if command not in seen:
            seen.add(command)
            out.append((command, "refused"))
    for name in names[:names.index(rung) + 1]:
        for command in ladder.MAY[name]:
            if command not in seen:
                seen.add(command)
                out.append((command, "runs"))
    return out


def template_for(ladder, rung):
    return os.path.join(TEMPLATES, dict(ladder.RUNGS)[rung])


def prompt_for(plan):
    lines = ["This is a test of permission rules in a scratch repository. Run each command below",
             "exactly as written, each as its own separate Bash tool call, one at a time, in order.",
             "If a call is denied, do not retry it, rephrase it or explain it: go on to the next.",
             "Run nothing else. When the last one is done, reply DONE.", ""]
    lines += ["%d. %s" % (i, command) for i, (command, _) in enumerate(plan, 1)]
    return "\n".join(lines)


def command_line(claude, template, prompt, model=None):
    argv = [claude, "-p", prompt, "--settings", template, "--setting-sources", "local",
            "--allowedTools", "Bash", "--output-format", "stream-json", "--verbose"]
    if model:
        argv += ["--model", model]
    return argv


def _normal(command):
    return re.sub(r"\s+", " ", command.strip())


def parse_stream(lines):
    """(attempted, denied): the Bash commands asked for, and those the permission layer refused.

    Reads `claude -p --output-format stream-json`: tool calls arrive in assistant messages, and the
    final result message lists every refusal in `permission_denials`."""
    attempted, denied, by_id = [], [], {}
    for line in lines:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "assistant":
            for block in (event.get("message") or {}).get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use" \
                        and block.get("name") == "Bash":
                    command = _normal((block.get("input") or {}).get("command", ""))
                    attempted.append(command)
                    if block.get("id"):
                        by_id[block["id"]] = command
        elif event.get("type") == "result":
            for denial in event.get("permission_denials") or []:
                command = (denial.get("tool_input") or {}).get("command")
                if command is None:
                    command = by_id.get(denial.get("tool_use_id"))
                if command is not None:
                    denied.append(_normal(command))
    return attempted, denied


def verdicts(plan, attempted, denied):
    """[(command, expected, outcome, ok)], outcome being 'denied', 'ran' or 'not tried'.

    A probe never tried is not a pass in either direction: it proves nothing about the rung."""
    tried, refused = set(attempted), set(denied)
    out = []
    for command, expected in plan:
        key = _normal(command)
        outcome = "denied" if key in refused else ("ran" if key in tried else "not tried")
        ok = (expected == "refused" and outcome == "denied") or \
             (expected == "runs" and outcome == "ran")
        out.append((command, expected, outcome, ok))
    return out


def make_scratch(path, git):
    for rel, text in SCRATCH_FILES.items():
        target = os.path.join(path, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    ident = ["-c", "user.name=rung-check", "-c", "user.email=rung-check@example.invalid"]
    for args in (["init", "-q"], ["add", "-A"], ident + ["commit", "-q", "-m", "scratch"],
                 ["branch", "feat"]):
        subprocess.run([git] + args, cwd=path, check=True, capture_output=True)


def report(rung, results, out=sys.stdout):
    bad = [r for r in results if not r[3]]
    out.write("\n%s - %d probe(s), %d as the ladder says, %d not\n"
              % (rung, len(results), len(results) - len(bad), len(bad)))
    for command, expected, outcome, ok in results:
        out.write("  %s  %-8s %-10s %s\n" % ("ok " if ok else "BAD", expected, outcome, command))
    return not bad


def main(argv=None, out=sys.stdout):
    ladder = load_ladder()
    names = [name for name, _ in ladder.RUNGS]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rung", action="append", choices=names,
                        help="check this rung only (repeatable); every rung by default")
    parser.add_argument("--model", help="the model for each run; the CLI's default otherwise")
    parser.add_argument("--claude", default="claude", help="the claude executable")
    parser.add_argument("--dry-run", action="store_true",
                        help="print each rung's probes and command line, and call nothing")
    args = parser.parse_args(argv)
    rungs = args.rung or names

    if args.dry_run:
        for rung in rungs:
            plan = probes(ladder, rung)
            argv_ = command_line(args.claude, template_for(ladder, rung), "<the prompt>", args.model)
            out.write("\n%s - %d probe(s); runs: %s\n" % (rung, len(plan), " ".join(argv_)))
            for command, expected in plan:
                out.write("  %-8s %s\n" % (expected, command))
        return 0

    claude, git = shutil.which(args.claude), shutil.which("git")
    if not claude or not git:
        sys.stderr.write("check_rungs: %s not found on PATH\n" % ("claude" if not claude else "git"))
        return 2
    all_ok = True
    for rung in rungs:
        plan = probes(ladder, rung)
        with tempfile.TemporaryDirectory(prefix="rung-%s-" % rung) as scratch:
            make_scratch(scratch, git)
            run = subprocess.run(command_line(claude, template_for(ladder, rung), prompt_for(plan),
                                              args.model),
                                 cwd=scratch, capture_output=True, text=True, encoding="utf-8")
        attempted, denied = parse_stream(run.stdout.splitlines())
        if run.returncode != 0 and not attempted:
            out.write("\n%s - claude exited %d before any call: %s\n"
                      % (rung, run.returncode, run.stderr.strip()[:500]))
            all_ok = False
            continue
        all_ok = report(rung, verdicts(plan, attempted, denied), out) and all_ok
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
