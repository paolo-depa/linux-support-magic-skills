# LB4-S1: design of `lab base NAME --register`

Design only; nothing was run. QEMU flags below are recalled, not checked: the implementer verifies each against `qemu-system-x86_64 -help` / its man page before coding (`-monitor none`, `-nic user,model=...`, `-serial stdio` and the `signal` default of the stdio chardev) and tags nothing `man` without that check.

Three facts from the code change the brief; the rest follows it.
- `guarded_argv` refuses the brief's argv today: `_check_qemu_system` demands every `drive` role to be `vms/<vm>/overlay.qcow2` and every `dst` to be inside `vms/`. A new role and a small branch are needed (section 1).
- Without `-netdev`/`-nic`, QEMU adds a default user-mode NIC. Registration needs outbound network (SCC or RMT), so the design says `-nic user` on purpose: outbound NAT only, no `hostfwd`.
- `StaticInvariantTest.test_processes_and_signals_have_one_place_each` pins `Popen` to `{"_popen", "_spawn"}`; the new spawn function extends that set.

## 1. QEMU argv

Built by `register_argv(paths, name, guard)` through `guarded_argv(QEMU_SYSTEM, items, guard)`:

    qemu-system-x86_64 -machine q35,accel=kvm -cpu host -smp 2 -m 2048
      -display none -monitor none -no-reboot -serial stdio
      -pidfile <cache>/register-<NAME>.pid
      -drive file=<bases>/<NAME>.staging.qcow2,if=virtio,format=qcow2
      -nic user,model=virtio-net-pci

(one line in the real argv; paths are the resolved ones `guarded_argv` returns)

- Machine, cpu, smp, memory: same as `qemu_argv`. The registration records the hardware it sees; the later `up` boot shows the same machine, and one config means one thing to test.
- Disk: the staging file is the only drive, read-write (no `readonly`), `format=qcow2` named so it is never probed. No backing file: it came out of the checked `qemu-img convert` of `make_base`, so no extra `qemu-img info` (the test asserts `RUN` is never called).
- `-serial stdio`: the guest serial console is the tool's stdin/stdout, so no `console.log` exists. `-monitor none` leaves no QEMU monitor on the same terminal. With the default stdio chardev, Ctrl-C on the terminal ends QEMU (host signal) instead of reaching the guest; this is the one emergency stop, and the hint line says so (section 4).
- `-no-reboot`: a guest reboot makes QEMU exit instead of restarting; poweroff and reboot both end QEMU with status 0 and so end the tool cleanly. The human who needs a reboot (for example after a kernel update) runs `--register` again: the staging file stays, the command is repeatable.
- Network: `-nic user,model=virtio-net-pci` only. No `hostfwd`, no `-netdev`, no `restrict`, no seed, no cdrom, no ssh key. Nothing on the host listens.
- Firmware: BIOS only, no `-bios`. Reason: one path, no flag; the SLES images are hybrid, and `up` has its own BIOS-then-UEFI fallback for the later boots. Cost: a UEFI-only image shows a silent console; the hint says Ctrl-C ends it. See open question 1.
- Pidfile: `dev/cache/lab/register-<NAME>.pid` (new `register_pid_path(paths, name)`): QEMU writes it, no vm dir exists, cache cleanup never touches the cache root's loose files.

Guard change (`tools/lab`, `_check_qemu_system`), the only security-relevant edit:
- New role `STAGING = "staging"` appended to `ROLES`. `arg(STAGING, path, "file={},if=virtio,format=qcow2")`.
- A `staging` item must pass `_staging_path` (name ends `.staging.qcow2`, parent is `bases/`) and `_require_target(..., must_exist=True)` (inside the cache, exists, no symbolic link). At most one; not combinable with a `drive` or `src` role; any plain item `-netdev`, `-net` or containing `hostfwd` is refused.
- With a `staging` item the one `dst` must equal `<cache>/register-<stem>.pid` (stem = staging name without the suffix); the `inside vms/` rule applies to every other argv as before.
- The protected check at the top (`guard.hit`) is unchanged, so a staging path that is in `protected.txt` is a `ProtectedStop`. Every qemu-img shape check already refuses an unknown role, so `staging` is refused there (a test pins it).

## 2. Spawn

- New seam beside `SPAWN`: `SPAWN_CONSOLE = _spawn_console`, `_spawn_console(argv)` = `subprocess.Popen(argv, stdin=None, stdout=None, stderr=None)`: inherited descriptors, no pipe, no `DEVNULL`, no capture, no `start_new_session`. The tool never holds a descriptor that could carry a byte of the guest console.
- Same session and process group as the tool, so the terminal's Ctrl-C and its hangup reach QEMU as for a child of the shell. A new session would leave QEMU without a controlling terminal.
- `base` does NOT join `INTERRUPT_VERBS`. The tool holds only a pidfile to clean; the deferred-signal machinery would delay the stop, and SIGHUP/SIGINT already reach QEMU directly. What the tool does instead: `process.wait()` in a loop that catches `KeyboardInterrupt` and waits again (the same Ctrl-C ended QEMU; the tool must not return to the shell before QEMU restored the terminal).
- Tool killed with SIGKILL (or SIGTERM sent to the tool alone): QEMU keeps running on the terminal, a stray. Decision: accept and document, no stale scanner (`destroy --stale` stays vm-dir based). The pidfile makes it visible: the next `--register` and `--protect` find a live lab QEMU on that staging file and refuse with its pid (section 3). QEMU's own image lock also stops a second writer. Terminal close sends SIGHUP to both and leaves only a stale pidfile.
- `OSError` from the seam: `LabError(1, f"cannot start {QEMU_SYSTEM}: {exc.strerror or exc}", "environment")`, as `start_vm`.

## 3. `register_base(name, root=None)`: refusals in order

1. TTY: `if not (ISATTY(sys.stdin) and ISATTY(sys.stdout)): raise LabError(1, "base --register needs a person at a terminal (stdin and stdout); refused")`. First check, before any file is looked at.
2. `names = base_paths(paths, name)` (exit 2 on a bad name).
3. Staging: `lstat` fails -> `LabError(1, f"{display(staging)} is missing; run `lab base {name} --image <sles-row>` first")`; a link or non-regular file -> `LabError(1, f"{display(staging)} is not a regular file")`.
4. Already sealed: final or pristine `lexists` -> `LabError(1, f"{display(that)} exists; {name} is already protected, registration is done once")`.
5. Pidfile via `settle_register_pid(paths, guard, name)` (also used by `protect_base`): read with `_dir_pid(paths.cache, "register-<name>.pid")`; none -> go on. Alive and `_is_register_qemu(pid, staging)` (argv[0] is `qemu-system-x86_64`, some argument starts `file=<real staging>,`; read through `PROC_CMDLINE`) -> `LabError(1, f"a registration console for {name} is already running (pid {pid}); power the guest off or stop that qemu first", "environment")`. Dead, or alive but another program (a reused pid): remove the file with `delete_file(paths, guard, pidfile)`, signal nothing, go on. Reason for remove: a pidfile alone is harmless, refusing would make the human delete a file by hand.
6. `guard = open_guard(paths)` (registry check, exit 1 `STOP protected` on drift); `guard.hit(staging)` -> `ProtectedStop(staging, "register", "the staging file is protected")`. Then build argv, which repeats the check.

`protect_base` gains one line after its own `open_guard`: `pid = settle_register_pid(...)`; a live pid -> `LabError(1, "a registration console for NAME is still running (pid N); power the guest off before --protect")`. Hashing a file QEMU is writing would seal a torn disk.

## 4. Lifecycle and cleanup

    hint (stderr, before spawn): lab: console of NAME on this terminal; run `poweroff` in the guest when done (Ctrl-C ends QEMU at once)
    process = SPAWN_CONSOLE(argv)          # OSError -> section 2
    rc = wait loop (KeyboardInterrupt: wait again)
    finally: pidfile removed with delete_file if it still exists (QEMU removes its own on a clean exit)

- rc 0 (poweroff, reboot under `-no-reboot`, Ctrl-C of QEMU): two stdout lines through `lib.printable`:
  `console ended  NAME  dev/cache/lab/bases/NAME.staging.qcow2`
  `next: `lab base NAME --protect` once the guest is registered and powered off; run `--register` again to continue`
  Exit 0. The tool cannot know that the human registered, so the line says "ended", not "registered".
- rc not 0 (KVM missing, image locked, killed by a signal): `LabError(1, f"qemu exited with status {rc}; {display(staging)} is kept", "environment")`, nothing on stdout.
- Never done by this verb: delete, chmod, rename or truncate the staging file (it is the guest's disk); write `.from`, `protected.txt` or `registered.lock`; make the pristine copy; call `qemu-img`. `--protect` does all of that later.
- No disk-budget check: the qcow2 virtual size caps what the guest can write.

## 5. `cmd_base` wiring

Replace the two lines at the `args.register` raise with:

    if args.register:
        lines = register_base(args.name)
    elif args.protect:
        lines = protect_base(args.name)
    else:
        lines = make_base(args.name, args.image, args.size)

(the shared `for line in lines: print(lib.printable(line))` stays; `register_base` returns the two lines only after QEMU ended, and prints nothing itself). The mode-count check (exit 2) and `--size` check stay.

Help, exact new text. In the `base` verb string replace `"--protect hashes ... --register is not implemented in this slice. Exit 1 on a protected target, 4 not approved, 3 over a cap"` by `"--protect hashes the registered staging file, makes it 0444, registers it and makes the one pristine copy. --register boots that staging file with its serial console on your terminal (outbound user-mode network, no ssh, no log; refused without a terminal): register the guest, power it off, then run --protect. Exit 1 on a protected target or a refusal (no terminal, no staging file, already protected, console running), 4 not approved, 3 over a cap"`.
`--register` argument: `help="boot bases/NAME.staging.qcow2 with the guest console on this terminal so a person registers SLES inside; no log, the tool never sees the code"`.

`dev/lab.md` (not edited here). §2 table: no change. §8 sentence "`base NAME --register` boots the staging file with the guest console on the human's terminal: no ssh, no log, refused without a terminal, no credential passed." stays true; one clarification is advised, replacing "no ssh, no log," with "no ssh (outbound user-mode network only and no host forward, because registration needs the registration server), no log,". §10 sentence "every QEMU runs with `-pidfile` in its own session beside an `owner.pid`" is contradicted by this verb: advised addition after it: "The one exception is the registration console of `base --register`: it stays in the human's session, with `-pidfile dev/cache/lab/register-<name>.pid` and no `owner.pid`." The signals sentence ("`run` and `up` (no other verb)") stays true.

## 6. Tests (`tools/test_lab.py`, class `BaseRegisterTest(ProtCase)`, stage with `BaseProtectTest.stage`)

Patch `SPAWN_CONSOLE` (recorder returning a stub process with `pid` and `wait()` that returns `rc`, can raise `KeyboardInterrupt` once, and can write or not write the pidfile), `ISATTY`, `PROC_CMDLINE`, `PID_ALIVE`; `SPAWN`, `SIGNAL` and `RUN` raise on any call (`ProtCase` already blocks `Popen`).
- (a) stdin or stdout not a tty (both orders): exit 1, the exact message, recorder empty, staging untouched.
- (b) no staging: exit 1, message names `base sles --image`; a symlink staging refused.
- (c) pristine exists; final exists: exit 1, nothing spawned, no pidfile.
- (d) argv equals the template exactly (resolved paths); assert no `-netdev`, no `hostfwd`, no `-cdrom`, only one `-drive` and it has no `readonly`, `-serial stdio` present, `-pidfile` ends `register-sles.pid`, `-nic user,model=virtio-net-pci`, no `-bios`; the seam was called with no keywords (inherit), one call.
- (e) stdin replaced by an object whose `read`, `readline`, `readlines`, `fileno` and iteration raise; `INPUT` raises; captured stdout equals the two result lines exactly (rc 0 path); the hint is on stderr.
- (f) pidfile written by the stub and left: gone after exit; written and removed by the stub: no error; also gone when `wait` fails or the rc is not 0.
- (g) rc 0: exit 0 via `lab.main(["base", "sles", "--register"])`, the two lines; rc 1: exit 1, stdout empty, stderr `qemu exited with status 1`, staging bytes unchanged; `KeyboardInterrupt` then rc 0: waited twice, exit 0.
- (h) staging bytes, mtime and mode unchanged, `protected.txt` absent or unchanged, no `.from`, no pristine, `RUN` calls `[]`.
- (i) pidfile cases: live lab-qemu cmdline -> refused with pid, nothing signalled; dead pid -> removed and boot goes on; live pid of another program (`sleep`) -> removed, `SIGNAL` never called; `protect_base` refused while a live console pid exists, and a dead pid file is removed by `--protect`.
- (j) spawn `OSError` -> exit 1 `cannot start qemu-system-x86_64`; staging in `protected.txt` -> `STOP protected`.
- (k) guard: `staging` role accepted only for `bases/*.staging.qcow2` that exists; refused with a `drive` role, with `-netdev`, with `hostfwd`, with a `dst` other than `register-<stem>.pid`; refused in qemu-img argv; an unchanged overlay argv still needs `vms/`; existing `test_qemu_system_policy` still passes.
- (l) `StaticInvariantTest`: `where["Popen"] == {"_popen", "_spawn", "_spawn_console"}`; `INTERRUPT_VERBS == ("run", "up")` still.

## 7. Security note

- The registration code is typed by the human into the guest, through QEMU's inherited descriptors 0 and 1. The tool process never opens, reads, pipes or logs them: no `PIPE`, no `DEVNULL`, no `console.log`, no `-serial file:`, no `ssh`, no `-monitor`; the argv carries no credential. Test (e) pins "no read on `sys.stdin`, stdout holds only the result lines".
- After registration the staging file holds whatever the human's guest wrote, including the registration state (system credentials under `/etc/zypp/credentials.d`). Accepted: it is the customer's own state, in their own image file under git-ignored `dev/cache/lab/`, and becomes a `0444` protected base; `up` boots only overlays on it. It is never committed (AGENTS.md: artifacts stay out of git).
- The guest has outbound NAT during registration, as phase 1 of `up` has; the host exposes nothing to it (no `hostfwd`, no `restrict` needed for inbound).
- Guest output on the terminal is the human's to read; the tool prints none of it.

## Open questions

1. UEFI-only SLES image: BIOS only was chosen; if the real image is UEFI-only the console stays silent. Decide when the first real image is tried (a `--uefi` switch would reuse `FIND_UEFI_FIRMWARE`).
2. Does the manual SLES image have a serial getty (`console=ttyS0`)? Not knowable here; if not, the human cannot log in and the image needs one change outside this tool.
3. Ctrl-C kills QEMU (stdio chardev default) rather than reaching the guest; if a human needs Ctrl-C in the guest, `-chardev stdio,id=c,signal=off -serial chardev:c` is the alternative, at the cost of no host-side emergency key. Chosen: default; revisit after a real run.
