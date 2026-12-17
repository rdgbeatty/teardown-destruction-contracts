"""Run in-game smoke tests unattended and report the results.

How it works (see docs/assumptions/test-runner.md, M1-M6):
  1. Run the offline checks (check_globals.py, test_career.py, test_autorun.py)
     and stop if any fail.
  2. Write a test plan into the Demolition Career Autorun mod (plan.lua).
  3. Start Teardown through Steam and press a guarded Shift key at the
     flashing-lights warning (M8b). One manual input remains: Play on the plan's
     mod from the menu, because global mods do not run in the menu (M1), the
     menu has no usable auto-start (M7) and mods.play cannot switch mods from a
     level (M2). In that level the autorun mod takes over, loads each step's
     scene with StartLevel (M9), runs its checks, records PASS or FAIL lines in
     its save data, and quits the game. Engine probes are scenes of the
     autorun mod itself, so they run from any mod's level.
  4. Reset plan.lua, then read the results from savegame.xml and the engine
     errors from log.txt.

One-time setup: enable "Demolition Career Autorun" in Teardown's mod manager.
Teardown must not be running when a plan starts; the runner will not touch a
game you are playing.

Usage (from WSL, with lupa installed for the offline checks):
    python3 tools/run_ingame.py boot          # does the autorun mod take over? (any mod)
    python3 tools/run_ingame.py assumptions   # every engine probe scene (any mod)
    python3 tools/run_ingame.py assumptions --probes include_nested   # selected probes
    python3 tools/run_ingame.py hq            # career HQ smoke test (Play Demolition Career)
    python3 tools/run_ingame.py smoke         # hq, then every probe, in one launch (Play Demolition Career)
    python3 tools/run_ingame.py jobs          # launch every playable contract from the HQ terminal
                                              # (Play Demolition Career; savegame.xml backed up and restored)
    python3 tools/run_ingame.py full          # jobs, then every probe, in one launch
    python3 tools/run_ingame.py all           # assumptions, then hq: two launches
    python3 tools/run_ingame.py --collect     # debug lines from the last level played by hand
"""

import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tdlua  # noqa: E402

STEAM_APP = "1167630"
CAREER = "local-demolition-career"
PROBE = "local-demolition-career-probe"
# The autorun mod's source is tools/autorun in this repository. Each run deploys
# it to its folder next to this mod, where Teardown finds it (enabled once in
# the mod manager, M5).
AUTORUN_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "autorun")
AUTORUN_DIR = os.path.join(os.path.dirname(tdlua.ROOT), "Demolition Career Autorun")
PLAN_FILE = os.path.join(AUTORUN_DIR, "plan.lua")
PROBES = os.path.join(AUTORUN_SRC, "probes")
IDLE_PLAN = ("-- Written by tools/run_ingame.py before each run and reset afterwards.\n"
             "-- Plan = nil means the autorun mod only collects debug lines from levels\n"
             "-- played by hand.\nPlan = nil\n")


def line(contains):
    return {"kind": "line", "contains": contains}


BOOT = [{"kind": "boot"}]


def probe_names():
    return sorted(os.path.splitext(n)[0] for n in os.listdir(PROBES) if n.endswith(".xml"))


def probe_steps(names=None):
    """One play step per probe scene (tools/autorun/probes/<name>.xml). Each scene
    lists the assumption IDs it reports in an "expect: A1 A2" comment line; the
    step passes when each has a "PASS <id> " line and nothing failed."""
    steps = []
    for name in names or probe_names():
        path = os.path.join(PROBES, name + ".xml")
        if not os.path.isfile(path):
            sys.exit(f"no probe scene {name} (probes: {', '.join(probe_names())})")
        expected = re.search(r"expect:\s*([A-Za-z0-9 ]+)", tdlua.read(path))
        if not expected:
            sys.exit(f"probes/{name}.xml has no 'expect: <ids>' comment")
        checks = [line(f"PASS {i} ") for i in expected.group(1).split()]
        steps.append({"kind": "play", "path": f"MOD/probes/{name}.xml", "wait": 6,  # the autorun mod's own scene
                      "checks": checks + [{"kind": "nofail"}, {"kind": "noerror"}]})
    return steps


HQ = [{
    "kind": "play", "mod": CAREER, "wait": 6, "actAfter": 3,  # checks the HQ in place
    "actions": [{"kind": "focus", "screen": "career_terminal"}],
    "checks": [line("career: loaded, scene hq"), line("career: hq init, computer"),
               line("terminal: loaded"), line("terminal: draw, screen"),
               {"kind": "body", "tag": "dc_computer"}, {"kind": "screen", "tag": "career_terminal"},
               {"kind": "registry", "key": "level.democareer.office.mail.count", "min": 1},
               {"kind": "focused", "screen": "career_terminal"},
               line("focused true"), {"kind": "noerror"}],
}]


def contract_order():
    source = tdlua.read(os.path.join(tdlua.ROOT, "scripts", "contracts.lua"))
    block = re.search(r"local contractOrder = \{(.*?)\}", source, re.S).group(1)
    return re.findall(r'"([a-z0-9_]+)"', block)


def playable_contracts():
    """[(id, scene id)] for every contract whose mission file names a scene."""
    found = []
    for contract in contract_order():
        source = tdlua.read(os.path.join(tdlua.ROOT, "scripts", "missions", contract + ".lua"))
        scene = re.search(r'sceneId\s*=\s*"([^"]+)"', source)
        if scene and re.search(r'\bfile\s*=\s*"MOD/', source) and "awards" in source:
            found.append((contract, scene.group(1)))
    return found


def launch_steps(contracts=None):
    """One launch step per contract: HQ terminal -> job scene -> abort -> HQ."""
    playable = dict(playable_contracts())
    steps = []
    for contract in contracts or list(playable):
        if contract not in playable:
            sys.exit(f"{contract} is not a playable contract (playable: {', '.join(playable)})")
        steps.append({"kind": "launch", "mod": CAREER, "contract": contract, "scene": playable[contract],
                      "wait": 8, "checks": [line(f"career: loaded, scene {contract}"),
                                            line("career: job init, error nil"), {"kind": "noerror"}]})
    return steps


# Minimum required points per job (docs/missions/score-and-supplies.md).
REQUIRED_POINTS = {"marinaclearance": 2, "beachshade": 3, "leeboatslot": 4, "villaglass": 4,
                   "mallaisle": 5, "cullbus": 5, "marinaboatdoor": 6, "rockfishline": 6, "fruststage": 7,
                   "islatents": 7, "quilezbypass": 8, "beachbar": 8, "leeoffice": 8, "villapitlane": 9,
                   "cullhalfhouse": 9, "islaslipway": 10, "frustmarket": 10, "rockthreeshifts": 10,
                   "mallreopen": 11, "quilezsignoff": 12}


def fixture_record(contracts):
    """A career record that unlocks every contract up to the last one launched,
    with the earlier ones finished at their required points."""
    order = contract_order()
    last = max(order.index(c) for c in contracts)
    entries = {}
    for contract in order[:last]:
        points = REQUIRED_POINTS[contract]
        entries.update({f"best.{contract}": points, f"latest.{contract}": points, f"mail.{contract}": 1})
    return "1;" + ";".join(f"{k}={v}" for k, v in sorted(entries.items()))


# Each plan runs inside one mod, which has to be started by hand (M1, M2).
PLANS = {
    "boot": ("any mod", BOOT),
    "assumptions": ("any mod", None),  # BOOT + probe_steps(--probes)
    "hq": ("Demolition Career", BOOT + HQ),
    # One launch: the HQ checks in place first, then every probe scene. Probe
    # scenes belong to the autorun mod (M9), so nothing can come after them.
    "smoke": ("Demolition Career", None),  # BOOT + HQ + probe_steps(--probes)
    # Launches each playable contract through the HQ terminal and back, with a
    # fixture career record: savegame.xml is backed up and restored byte for byte.
    "jobs": ("Demolition Career", None),  # BOOT + launch_steps(--jobs)
    # One launch: every contract through the HQ terminal, then every probe scene
    # (probes belong to the autorun mod, M9, so they come last).
    "full": ("Demolition Career", None),  # BOOT + launch_steps(--jobs) + probe_steps(--probes)
}
SEQUENCES = {"all": ["assumptions", "hq"]}


def lua_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(value, list):
        return "{ " + ", ".join(lua_value(v) for v in value) + " }"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{k} = {lua_value(v)}" for k, v in value.items()) + " }"
    raise TypeError(value)


def windows(command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, cwd="/mnt/c/", **kwargs)


def appdata():
    override = os.environ.get("TEARDOWN_APPDATA")
    if override:
        return override
    result = windows(["cmd.exe", "/c", "echo %LOCALAPPDATA%"])
    path = windows(["wslpath", "-u", result.stdout.strip()]).stdout.strip() if result.returncode == 0 else ""
    folder = os.path.join(path, "Teardown")
    if not os.path.isdir(folder):
        sys.exit("Teardown's AppData folder not found. Set TEARDOWN_APPDATA.")
    return folder


def game_running():
    result = windows(["tasklist.exe", "/FI", "IMAGENAME eq teardown.exe", "/NH"])
    return "teardown.exe" in result.stdout.lower()


def wait_for(condition, timeout, interval=2):
    end = time.time() + timeout
    while time.time() < end:
        if condition():
            return True
        time.sleep(interval)
    return condition()


def offline_checks():
    for script in (["check_globals.py"], ["check_globals.py", "--mod", AUTORUN_SRC],
                   ["test_career.py"], ["test_autorun.py"]):
        result = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), script[0])] + script[1:],
                                capture_output=True, text=True)
        status = "ok" if result.returncode == 0 else "FAILED"
        print(f"offline {' '.join(script)}: {status}")
        if result.returncode != 0:
            print(result.stdout[-3000:] + result.stderr[-3000:])
            return False
    return True


def read_results(folder):
    """(run id, done id, [lines]) from the autorun mod's save data."""
    tree = ET.parse(os.path.join(folder, "savegame.xml"))
    for mod in tree.getroot().iterfind("./savegame/mod/*"):
        node = mod.find("dcautorun")
        if node is None:
            continue
        lines = []
        out = node.find("out")
        if out is not None:
            count = int(out.find("count").get("value", "0")) if out.find("count") is not None else 0
            for index in range(1, count + 1):
                entry = out.find(f"n{index}")
                lines.append(entry.get("value", "") if entry is not None else "<missing>")
        run = node.find("run")
        done = node.find("done")
        return (run.get("value", "") if run is not None else "",
                done.get("value", "") if done is not None else "", lines)
    return "", "", None


def log_errors(folder):
    path = os.path.join(folder, "log.txt")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as handle:
        return [l.rstrip() for l in handle if " ERROR " in l or " WARN " in l]


def report(folder, run_id=None):
    run, done, lines = read_results(folder)
    print("\n== autorun output")
    if lines is None:
        print("  no autorun save data found (has the autorun mod ever run? see M1)")
        lines = []
    for text in lines:
        print("  " + text)
    errors = log_errors(folder)
    print("\n== log.txt errors and warnings" + ("" if errors else ": none"))
    for text in errors:
        print("  " + text)
    passes = sum(1 for t in lines if t.startswith("PASS"))
    # Engine errors (for example "Error compiling") count as failures too.
    fails = sum(1 for t in lines if t.startswith("FAIL")) + sum(1 for t in errors if " ERROR " in t)
    print(f"\n{passes} passed, {fails} failed", end="")
    if run_id is not None:
        complete = done == run_id
        print(f", run {'complete' if complete else 'INCOMPLETE'} (run '{run}', done '{done}')")
        return 0 if complete and fails == 0 and passes > 0 else 1
    print()
    return 0


def deploy_autorun():
    """Mirror tools/autorun into the autorun mod folder Teardown loads."""
    os.makedirs(AUTORUN_DIR, exist_ok=True)
    wanted = set()
    for folder, _, files in os.walk(AUTORUN_SRC):
        for name in files:
            relative = os.path.relpath(os.path.join(folder, name), AUTORUN_SRC)
            wanted.add(relative)
            target = os.path.join(AUTORUN_DIR, relative)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(os.path.join(folder, name), target)
    # Probes use the imported stock materials without committing game assets.
    for asset in (
        "hollowrockisland/assets/brush/conveyor/conveyorbelt.vox",
        "quilezsecurity/assets/vox/factory_conveyor_machines.vox",
        "quilezsecurity/assets/vox/safe_factory_machinery.vox",
        "leechemicals/assets/platform_office.vox",
        "hollowrockisland/assets/vox/crate_medium_fish_bluepop.vox",
        "evertidesmall/assets/brush/jk_floor_black_marble.vox",
        "evertidesmall/assets/brush/floor_striped.vox",
        "evertidesmall/assets/brush/floor/floor_parquet_diag.vox",
        "quilezsecurity/assets/vox/containers_overhead.vox",
        "frustrum/assets/vox/stage_and_instruments.vox",
        "muratoribeach/assets/vox/scurvy_tom.vox",
    ):
        source = os.path.join(tdlua.ROOT, "maps", asset)
        if not os.path.isfile(source):
            continue
        relative = os.path.join("probes", os.path.basename(source))
        wanted.add(relative)
        shutil.copyfile(source, os.path.join(AUTORUN_DIR, relative))
    for folder, _, files in os.walk(AUTORUN_DIR):
        for name in files:
            if os.path.relpath(os.path.join(folder, name), AUTORUN_DIR) not in wanted:
                os.remove(os.path.join(folder, name))


RECORD_PATTERN = re.compile(rb'(<local-demolition-career>\s*<demolitioncareer>\s*<record value=")([^"]*)(")')


class SavegameGuard:
    """Byte-exact backup of savegame.xml, an optional fixture career record, and
    a verified restore. The backup is also kept under tools/runs/ in case the
    runner itself dies. The game must be closed for both ends."""

    def __init__(self, folder, run_id, record=None):
        self.path = os.path.join(folder, "savegame.xml")
        self.record = record
        runs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs")
        os.makedirs(runs, exist_ok=True)
        self.backup_path = os.path.join(runs, f"{run_id}-savegame-backup.xml")

    def __enter__(self):
        with open(self.path, "rb") as handle:
            self.original = handle.read()
        with open(self.backup_path, "wb") as handle:
            handle.write(self.original)
        print(f"savegame.xml backed up ({len(self.original)} bytes, sha256 {self.digest(self.original)[:12]})"
              f" to tools/runs/{os.path.basename(self.backup_path)}")
        if self.record is not None:
            patched, count = RECORD_PATTERN.subn(lambda m: m.group(1) + self.record.encode() + m.group(3),
                                                 self.original)
            if count != 1:
                sys.exit("savegame.xml has no single Demolition Career record to replace; nothing changed")
            with open(self.path, "wb") as handle:
                handle.write(patched)
            print("fixture career record: " + self.record)
        return self

    def restore(self):
        if game_running() and not wait_for(lambda: not game_running(), 30):
            print(f"WARNING: Teardown is still running; savegame.xml NOT restored. Backup: {self.backup_path}")
            return False
        with open(self.path, "wb") as handle:
            handle.write(self.original)
        with open(self.path, "rb") as handle:
            ok = handle.read() == self.original
        print("savegame.xml restored byte for byte" if ok else
              f"WARNING: savegame.xml restore did not verify. Backup: {self.backup_path}")
        return ok

    def __exit__(self, *exc):
        self.restore()

    @staticmethod
    def digest(data):
        import hashlib
        return hashlib.sha256(data).hexdigest()


def run_plan(name, folder, timeout, probes=None, jobs=None):
    """One launch: write the plan, run the game, reset the plan, report."""
    start_mod, steps = PLANS[name]
    guard = None
    if name == "assumptions":
        steps = BOOT + probe_steps(probes)
    elif name == "smoke":
        steps = BOOT + HQ + probe_steps(probes)
    elif name in ("jobs", "full"):
        steps = BOOT + launch_steps(jobs) + (probe_steps(probes) if name == "full" else [])
        guard = [s["contract"] for s in steps if s["kind"] == "launch"]
        timeout = max(timeout, 90 + 40 * len(guard) + 15 * (len(steps) - len(guard) - 1))
    deploy_autorun()
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    plan = {"runId": run_id, "steps": steps}
    with open(PLAN_FILE, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("-- Written by tools/run_ingame.py; reset after the run.\nPlan = "
                     + lua_value(plan) + "\n")
    print(f"\nrun {run_id}: plan '{name}', {len(steps)} step(s); starting Teardown")
    saves = SavegameGuard(folder, run_id, fixture_record(guard)) if guard else None
    try:
        if saves:
            saves.__enter__()
        try:
            timed_out = launch_and_wait(timeout, start_mod)
        finally:
            with open(PLAN_FILE, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(IDLE_PLAN)
        if timed_out is None:
            return 1
        return finish_run(name, folder, run_id, timed_out)
    finally:
        # Results are read from savegame.xml (in finish_run) before it is restored.
        if saves:
            saves.restore()


def finish_run(name, folder, run_id, timed_out):
    # Keep this launch's log; the next launch overwrites log.txt.
    runs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs")
    os.makedirs(runs, exist_ok=True)
    log = os.path.join(folder, "log.txt")
    if os.path.isfile(log):
        shutil.copyfile(log, os.path.join(runs, f"{run_id}-{name}-log.txt"))
        print(f"log saved to tools/runs/{run_id}-{name}-log.txt")
    code = report(folder, run_id)
    _, _, lines = read_results(folder)
    with open(os.path.join(runs, f"{run_id}-{name}-output.txt"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines or []) + "\n")
    if timed_out:
        print("the game was closed by the runner, so the last lines may be missing")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plan", nargs="?", choices=sorted(PLANS) + sorted(SEQUENCES))
    parser.add_argument("--collect", action="store_true", help="only report the saved output")
    parser.add_argument("--timeout", type=int, default=240, help="seconds before the game is closed")
    parser.add_argument("--skip-offline", action="store_true")
    parser.add_argument("--jobs", help="comma-separated contract IDs for the jobs plan "
                        "(default: every playable contract)")
    parser.add_argument("--probes", help="comma-separated probe scenes for the assumptions plan "
                        "(default: every tools/autorun/probes/*.xml)")
    args = parser.parse_args()
    folder = appdata()

    if args.collect:
        if game_running():
            print("note: Teardown is running; savegame.xml may not have the latest lines yet")
        return report(folder)
    if not args.plan:
        parser.error("choose a plan or --collect")
    if game_running():
        sys.exit("Teardown is running. Close it first; the runner never touches a running game.")
    if not args.skip_offline and not offline_checks():
        return 1
    codes = []
    for name in SEQUENCES.get(args.plan, [args.plan]):
        if game_running() and not wait_for(lambda: not game_running(), 30):
            sys.exit("Teardown is still running after the previous plan")
        codes.append(run_plan(name, folder, args.timeout,
                              args.probes.split(",") if args.probes else None,
                              args.jobs.split(",") if args.jobs else None))
    return max(codes)


# One Left Shift press, sent only if the foreground window belongs to
# teardown.exe, so a key can never land in another application.
GUARDED_KEY = r"""
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Fg {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
'@
$procId = 0
[void][Fg]::GetWindowThreadProcessId([Fg]::GetForegroundWindow(), [ref]$procId)
$p = Get-Process -Id $procId -ErrorAction SilentlyContinue
if ($p -and $p.ProcessName -eq 'teardown') {
  [Fg]::keybd_event(0xA0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 80
  [Fg]::keybd_event(0xA0, 0, 2, [UIntPtr]::Zero); 'sent'
} else { 'skipped, foreground is ' + $(if ($p) { $p.ProcessName } else { 'unknown' }) }
"""


def guarded_key():
    result = windows(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", GUARDED_KEY])
    return (result.stdout.strip() or result.stderr.strip()).splitlines()[-1:] or ["no output"]


def skip_warning(seconds=45, first=6, interval=2):
    """M8b: press a guarded Shift at the flashing-lights warning. log.txt is only
    written when the game quits, so it cannot say when the warning is up; the
    key is sent every `interval` s from `first` s after start (splash.lua takes
    input after about 5 s) while Teardown is the foreground window. Shift does
    nothing in the menu, so late presses are harmless."""
    started = time.time()
    time.sleep(first)
    outcomes = []
    while time.time() - started < seconds and game_running():
        outcome = guarded_key()[0]
        if not outcomes or outcomes[-1] != outcome:
            print("guarded key: " + outcome)
        outcomes.append(outcome)
        time.sleep(interval)
    return outcomes.count("sent")


def launch_and_wait(timeout, start_mod):
    """Start Teardown and wait for it to quit. Returns True on timeout (the game
    is then closed), False on a normal exit, None if it never started."""
    windows(["cmd.exe", "/c", "start", "", f"steam://rungameid/{STEAM_APP}"])
    if not wait_for(game_running, 90):
        print("Teardown did not start within 90 s")
        return None
    print("Teardown started; sending the guarded key at the warning for 45 s")
    print(f"then press Play on: {start_mod}")
    started = time.time()
    skip_warning()
    timed_out = False
    if not wait_for(lambda: not game_running(), timeout):
        timed_out = True
        print(f"timeout after {timeout} s; asking Teardown to close")
        windows(["taskkill.exe", "/IM", "teardown.exe"])
        if not wait_for(lambda: not game_running(), 20):
            windows(["taskkill.exe", "/F", "/IM", "teardown.exe"])
    print(f"Teardown ran for {time.time() - started:.0f} s")
    return timed_out


if __name__ == "__main__":
    sys.exit(main())
