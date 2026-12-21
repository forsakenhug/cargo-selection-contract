"""Check explicit Cargo test package selection against a reviewable list."""
import argparse
from pathlib import Path
import re
import shlex
import sys

NAME = re.compile(r"[A-Za-z0-9_-]+")


def selection(command):
    logical = re.sub(r"\\\r?\n", " ", command).strip()
    if "\n" in logical or "\r" in logical:
        raise ValueError("expected a single logical command line")
    words = shlex.split(logical, comments=True)
    if words[:2] != ["cargo", "test"]:
        raise ValueError("expected one direct cargo test command")
    if any(any(mark in word for mark in "$;&|<>\x60") for word in words):
        raise ValueError("shell expressions are not supported")
    words = words[2:]
    if "--" in words:  # Rust test-runner flags don't select Cargo packages.
        words = words[:words.index("--")]
    if any(w in {"--workspace", "--all", "--exclude"} or w.startswith("--exclude=") for w in words):
        raise ValueError("workspace selection is not an explicit package list")
    packages = set()
    stream = iter(words)
    for word in stream:
        if word in {"-p", "--package"}:
            name = next(stream, "")
        elif word.startswith("--package="):
            name = word.split("=", 1)[1]
        elif word.startswith("-p") and len(word) > 2:
            name = word[2:]
        else:
            continue
        if not NAME.fullmatch(name):
            raise ValueError(f"expected a literal package name, got {name!r}")
        packages.add(name)
    if not packages:
        raise ValueError("no explicit package selection")
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path, help="one expected package name per line")
    parser.add_argument("command", type=Path, help="a text file with one cargo test command")
    args = parser.parse_args()
    try:
        expected = {line.partition("#")[0].strip() for line in
                    args.expected.read_text(encoding="utf-8-sig").splitlines()} - {""}
        if not expected or not all(map(NAME.fullmatch, expected)):
            raise ValueError("expected file must contain literal package names")
        actual = selection(args.command.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    missing, extra = expected - actual, actual - expected
    if missing or extra:
        for label, delta in (("missing", missing), ("unexpected", extra)):
            if delta:
                print(f"{label}: " + ", ".join(sorted(delta)))
        return 1
    print(f"package selection matches ({len(actual)} packages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
