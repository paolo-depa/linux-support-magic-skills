#!/usr/bin/env python3
"""Build the tiny C fixtures that the debugging cards are written against.

Every artifact is built with gcc from a C source embedded here, so a card
writer or reviewer can regenerate the same small programs and cores instead of
inventing new ones. Output goes to `dev/cache/fixtures/` (git-ignored) unless
`--out` says otherwise. Nothing is written outside that directory, no system
setting is touched, and a crash program is only ever executed under gdb.

The artifacts are evidence for THIS host and toolchain only; they say nothing
about a RHEL, SLES or Debian release.

Usage:
  tools/fixtures/build.py                  build every missing artifact
  tools/fixtures/build.py --list           what exists, what is missing and why
  tools/fixtures/build.py --clean          delete only dev/cache/fixtures/ contents
  tools/fixtures/build.py --path NAME      print the path of one artifact
  tools/fixtures/build.py --group GROUP    build one group only (used by tests)
  tools/fixtures/build.py --out DIR        write under DIR instead

Standard library only, Linux/POSIX.
"""

import argparse
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import resource
except ImportError:  # non-POSIX: the core-size guard is skipped
    resource = None

ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_OUT = ROOT / "dev" / "cache" / "fixtures"
MANIFEST = "MANIFEST.txt"
ONE_HOST_WARNING = (
    "These artifacts are evidence for THIS host and toolchain only, "
    "never for a distro family."
)
GROUPS = ("plain", "shared", "crash", "cores", "debuglink")
GROUP_TOOLS = {
    "plain": ("gcc", "objcopy"),
    "shared": ("gcc",),
    "crash": ("gcc",),
    "cores": ("gcc", "gdb"),
    "debuglink": ("gcc", "objcopy"),
}

SOURCES = {
    "plain.c": """\
#include <stdio.h>

static int add(int a, int b)
{
    return a + b;
}

int main(void)
{
    printf("%d\\n", add(2, 3));
    return 0;
}
""",
    "libfixture.c": """\
int fixture_add(int a, int b)
{
    return a + b;
}
""",
    "needs_lib.c": """\
#include <stdio.h>

extern int fixture_add(int a, int b);

int main(void)
{
    printf("%d\\n", fixture_add(20, 22));
    return 0;
}
""",
    "crash_null_write.c": """\
int main(void)
{
    volatile int *p = 0;
    *p = 1;
    return 0;
}
""",
    "crash_bad_call.c": """\
int main(void)
{
    void (*fn)(void) = (void (*)(void))0x1;
    fn();
    return 0;
}
""",
    "crash_ud2.c": """\
int main(void)
{
    __asm__ __volatile__("ud2");
    return 0;
}
""",
    "crash_kill.c": """\
#include <signal.h>
#include <unistd.h>

int main(void)
{
    kill(getpid(), SIGSEGV);
    return 0;
}
""",
    "crash_double_free.c": """\
#include <stdlib.h>

int main(void)
{
    void *p = malloc(32);
    free(p);
    free(p);
    return 0;
}
""",
    "crash_invalid_free.c": """\
#include <stdlib.h>

int main(void)
{
    void *p = malloc(32);
    free((char *)p + 8);
    return 0;
}
""",
    "crash_heap_overflow.c": """\
#include <stdlib.h>
#include <string.h>

int main(void)
{
    char *a = malloc(32);
    char *b = malloc(32);
    memset(a, 'A', 32 + 16);
    free(b);
    free(a);
    return 0;
}
""",
}


@dataclass(frozen=True)
class Artifact:
    name: str
    group: str
    kind: str
    requires: tuple = ()
    depends: tuple = ()
    source: str = ""
    flags: tuple = ()


class BuildError(Exception):
    pass


def _artifacts():
    add = lambda **kw: Artifact(**kw)
    arts = [
        add(name="plain-nopie", group="plain", kind="cc", requires=("gcc",),
            source="plain.c", flags=("-no-pie", "-O0")),
        add(name="plain-nopie-g", group="plain", kind="cc", requires=("gcc",),
            source="plain.c", flags=("-no-pie", "-g", "-O0")),
        add(name="plain-pie", group="plain", kind="cc", requires=("gcc",),
            source="plain.c", flags=("-fPIE", "-pie", "-O0")),
        add(name="plain-pie-g", group="plain", kind="cc", requires=("gcc",),
            source="plain.c", flags=("-fPIE", "-pie", "-g", "-O0")),
        add(name="plain-nopie.stripped", group="plain", kind="strip",
            requires=("objcopy",), depends=("plain-nopie",)),
        add(name="plain-nopie-g.stripped", group="plain", kind="strip",
            requires=("objcopy",), depends=("plain-nopie-g",)),
        add(name="plain-pie.stripped", group="plain", kind="strip",
            requires=("objcopy",), depends=("plain-pie",)),
        add(name="plain-pie-g.stripped", group="plain", kind="strip",
            requires=("objcopy",), depends=("plain-pie-g",)),
        add(name="libfixture.so", group="shared", kind="cc", requires=("gcc",),
            source="libfixture.c", flags=("-shared", "-fPIC", "-g", "-O0")),
        add(name="needs-lib", group="shared", kind="link", requires=("gcc",),
            source="needs_lib.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-null-write", group="crash", kind="cc", requires=("gcc",),
            source="crash_null_write.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-bad-call", group="crash", kind="cc", requires=("gcc",),
            source="crash_bad_call.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-ud2", group="crash", kind="cc", requires=("gcc",),
            source="crash_ud2.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-kill", group="crash", kind="cc", requires=("gcc",),
            source="crash_kill.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-double-free", group="crash", kind="cc", requires=("gcc",),
            source="crash_double_free.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-invalid-free", group="crash", kind="cc", requires=("gcc",),
            source="crash_invalid_free.c", flags=("-g", "-O0", "-no-pie")),
        add(name="crash-heap-overflow", group="crash", kind="cc", requires=("gcc",),
            source="crash_heap_overflow.c", flags=("-g", "-O0", "-no-pie")),
    ]
    for crash in ("crash-null-write", "crash-bad-call", "crash-ud2", "crash-kill",
                  "crash-double-free", "crash-invalid-free", "crash-heap-overflow"):
        arts.append(add(name=crash + ".core", group="cores", kind="core",
                        requires=("gdb",), depends=(crash,)))
    arts.append(add(name="plain-nopie-g.debug", group="debuglink", kind="debug",
                    requires=("objcopy",), depends=("plain-nopie-g",)))
    arts.append(add(name="plain-nopie-g.debuglink", group="debuglink", kind="debuglink",
                    requires=("objcopy",),
                    depends=("plain-nopie-g", "plain-nopie-g.debug")))
    return arts


ARTIFACTS = _artifacts()
BY_GROUP = {group: [a for a in ARTIFACTS if a.group == group] for group in GROUPS}


def which(name):
    return shutil.which(name)


def _child_env():
    env = dict(os.environ)
    # Belt and braces: keep gdb's debuginfod client silent even if a caller
    # exported server URLs.
    env["DEBUGINFOD_URLS"] = ""
    return env


def _limit_core():
    if resource is None:
        return
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    except (OSError, ValueError):
        pass


def run(cmd, timeout=120, check=True):
    try:
        proc = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            timeout=timeout, env=_child_env(), preexec_fn=_limit_core)
    except FileNotFoundError as exc:
        raise BuildError(f"{cmd[0]} is not available: {exc}")
    except subprocess.TimeoutExpired:
        raise BuildError(f"{cmd[0]} timed out after {timeout}s")
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip().splitlines()
        last = detail[-1] if detail else f"exit {proc.returncode}"
        raise BuildError(f"{' '.join(cmd)} failed: {last}")
    return proc


def tool_version(name):
    if which(name) is None:
        return "not found"
    try:
        proc = subprocess.run(
            [name, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, timeout=30, env=_child_env(), preexec_fn=_limit_core)
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    lines = proc.stdout.splitlines()
    return lines[0].strip() if lines else "unknown"


def ensure_source(out, name):
    path = out / name
    text = SOURCES[name]
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def build_one(art, out):
    if art.kind == "cc":
        ensure_source(out, art.source)
        run(["gcc", *art.flags, "-o", str(out / art.name), str(out / art.source)])
    elif art.kind == "link":
        ensure_source(out, art.source)
        run(["gcc", *art.flags, "-o", str(out / art.name), str(out / art.source),
             "-L" + str(out), "-lfixture", "-Wl,-rpath,$ORIGIN"])
    elif art.kind == "strip":
        run(["objcopy", "--strip-all", str(out / art.depends[0]), str(out / art.name)])
    elif art.kind == "core":
        target = out / art.name
        proc = run(["gdb", "-nx", "-batch", "-iex", "set debuginfod enabled off",
                    "-ex", "run", "-ex", f"generate-core-file {target}",
                    "--args", str(out / art.depends[0])], timeout=300, check=False)
        if not target.is_file():
            raise BuildError(f"gdb wrote no core at {target} (exit {proc.returncode})")
    elif art.kind == "debug":
        # Work on a copy of the original so the -g build stays untouched.
        copy = out / "_onlykeep.tmp"
        try:
            shutil.copy2(out / art.depends[0], copy)
            run(["objcopy", "--only-keep-debug", str(copy), str(out / art.name)])
        finally:
            if copy.exists():
                copy.unlink()
    elif art.kind == "debuglink":
        target = out / art.name
        if target.exists():
            target.unlink()
        shutil.copy2(out / art.depends[0], target)
        run(["objcopy", "--strip-debug", str(target)])
        run(["objcopy", f"--add-gnu-debuglink={out / art.depends[1]}", str(target)])
    else:
        raise BuildError(f"unknown artifact kind {art.kind}")


def command_for(art):
    if art.kind == "cc":
        return f"gcc {' '.join(art.flags)} -o {art.name} {art.source}"
    if art.kind == "link":
        return (f"gcc {' '.join(art.flags)} -o {art.name} {art.source} "
                "-L. -lfixture -Wl,-rpath,$ORIGIN")
    if art.kind == "strip":
        return f"objcopy --strip-all {art.depends[0]} {art.name}"
    if art.kind == "core":
        return (f'gdb -nx -batch -iex "set debuginfod enabled off" '
                f'-ex run -ex "generate-core-file {art.name}" --args {art.depends[0]}')
    if art.kind == "debug":
        return f"objcopy --only-keep-debug <copy of {art.depends[0]}> {art.name}"
    if art.kind == "debuglink":
        return (f"cp {art.depends[0]} {art.name} && "
                f"objcopy --strip-debug {art.name} && "
                f"objcopy --add-gnu-debuglink={art.depends[1]} {art.name}")
    return art.name


def manifest_text(versions=None, presence=None):
    versions = versions or {}
    presence = presence or {}
    lines = ["FIXTURE MANIFEST", ONE_HOST_WARNING, ""]
    for tool in ("gcc", "gdb", "objcopy"):
        lines.append(f"{tool}: {versions.get(tool, 'not recorded')}")
    lines.append("")
    lines.append("name\tgroup\tstatus\tbuild command")
    for art in ARTIFACTS:
        status = "present" if presence.get(art.name) else "missing"
        lines.append(f"{art.name}\t{art.group}\t{status}\t{command_for(art)}")
    return "\n".join(lines) + "\n"


def write_manifest(out, versions):
    presence = {art.name: (out / art.name).exists() for art in ARTIFACTS}
    (out / MANIFEST).write_text(manifest_text(versions, presence), encoding="utf-8")


def list_artifacts(out):
    print(f"fixture kit: {out}")
    present = {art.name: (out / art.name).exists() for art in ARTIFACTS}
    for group in GROUPS:
        missing_tools = [t for t in GROUP_TOOLS[group] if which(t) is None]
        for art in BY_GROUP[group]:
            if present[art.name]:
                print(f"  present  {art.name}")
                continue
            if missing_tools:
                reason = "group skipped: " + ", ".join(t + " not found" for t in missing_tools)
            else:
                dep_missing = [d for d in art.depends if not present.get(d)]
                need_tools = [t for t in art.requires if which(t) is None]
                if dep_missing:
                    reason = "needs " + ", ".join(dep_missing)
                elif need_tools:
                    reason = "needs " + ", ".join(t + " (not found)" for t in need_tools)
                else:
                    reason = "not built"
            print(f"  missing  {art.name}  ({reason})")
        if missing_tools:
            print(f"group {group}: SKIPPED ({', '.join(t + ' not found' for t in missing_tools)})")
        elif all(present[a.name] for a in BY_GROUP[group]):
            print(f"group {group}: complete")
        else:
            print(f"group {group}: incomplete")
    return 0


def build(out, groups=GROUPS):
    out.mkdir(parents=True, exist_ok=True)
    versions = {tool: tool_version(tool) for tool in ("gcc", "gdb", "objcopy")}
    built = skipped = failed = 0
    for group in GROUPS:
        if group not in groups:
            continue
        missing_tools = [t for t in GROUP_TOOLS[group] if which(t) is None]
        if missing_tools:
            print(f"SKIP group {group}: " + ", ".join(t + " not found" for t in missing_tools))
            skipped += len(BY_GROUP[group])
            continue
        for art in BY_GROUP[group]:
            if (out / art.name).exists():
                print(f"present {art.name}")
                continue
            dep_missing = [d for d in art.depends if not (out / d).exists()]
            if dep_missing:
                print(f"SKIP {art.name}: needs " + ", ".join(dep_missing))
                skipped += 1
                continue
            try:
                build_one(art, out)
            except BuildError as exc:
                print(f"FAIL {art.name}: {exc}", file=sys.stderr)
                failed += 1
                continue
            print(f"built   {art.name}")
            built += 1
    write_manifest(out, versions)
    print(f"built {built}, skipped {skipped}, failed {failed}; manifest at {out / MANIFEST}")
    return 1 if failed else 0


def clean(out):
    root = DEFAULT_OUT.resolve()
    target = out.resolve()
    allowed = target == root or root in target.parents
    if not allowed:
        print(f"refusing to clean {target}: only {root} may be cleaned", file=sys.stderr)
        return 2
    if not target.exists():
        print(f"nothing to clean: {target} does not exist")
        return 0
    if not target.is_dir():
        print(f"refusing to clean {target}: not a directory", file=sys.stderr)
        return 2
    # Delete only names this kit writes; leave anything else alone.
    known = {art.name for art in ARTIFACTS} | set(SOURCES) | {MANIFEST, "_onlykeep.tmp"}
    removed = 0
    for entry in sorted(target.iterdir()):
        if entry.name not in known:
            print(f"leaving {entry.name}: not created by this kit", file=sys.stderr)
            continue
        if entry.is_symlink() or entry.is_file():
            entry.unlink()
        elif entry.is_dir():
            shutil.rmtree(entry)
        removed += 1
    print(f"cleaned {removed} entries from {target}")
    return 0


def show_path(out, name):
    artifact = next((art for art in ARTIFACTS if art.name == name), None)
    if artifact is None:
        print(f"unknown artifact: {name}", file=sys.stderr)
        return 2
    print(str((out / artifact.name).resolve()))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--list", action="store_true",
                        help="report which artifacts exist, are missing and why")
    action.add_argument("--clean", action="store_true",
                        help="delete only the contents of dev/cache/fixtures")
    action.add_argument("--path", metavar="NAME",
                        help="print the path of one artifact")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT,
                        help=f"output directory (default: {DEFAULT_OUT})")
    parser.add_argument("--group", action="append", choices=GROUPS,
                        help="build only this group; repeatable (used by tests)")
    args = parser.parse_args(argv)

    if args.list:
        return list_artifacts(args.out)
    if args.clean:
        return clean(args.out)
    if args.path:
        return show_path(args.out, args.path)
    groups = tuple(args.group) if args.group else GROUPS
    return build(args.out, groups)


if __name__ == "__main__":
    sys.exit(main())
