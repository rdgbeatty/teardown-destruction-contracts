"""Offline tests for the Demolition Career scripts (mocked engine, tools/harness.py).

Runs the core career tests in tools/core_tests/, then every tools/tests/test_*.py module's
run() function. Each mission or condition kind owns its own test file there.

Usage:
    pip install lupa
    python3 tools/test_career.py              # everything
    python3 tools/test_career.py villaglass   # core tests plus test files whose name contains "villaglass"
"""

import glob
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import failures  # noqa: E402
from core_tests.career_loop import test_marina_regression, test_solo_loop  # noqa: E402
from core_tests.catalog import test_catalog, test_job_layers, test_scene_specs, test_syntax  # noqa: E402
from core_tests.systems import test_coop_inbox, test_debug_lines, test_kit_and_stock, test_seal_loss  # noqa: E402


def run_discovered(filters):
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")
    if folder not in sys.path:
        sys.path.insert(0, folder)  # shared helpers next to the tests (stock_layout.py)
    for path in sorted(glob.glob(os.path.join(folder, "test_*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        if filters and not any(f in name for f in filters):
            continue
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print("[%s]" % name)
        module.run()


if __name__ == "__main__":
    test_syntax()
    test_catalog()
    test_solo_loop()
    test_marina_regression()
    test_coop_inbox()
    test_kit_and_stock()
    test_seal_loss()
    test_debug_lines()
    test_scene_specs()
    test_job_layers()
    run_discovered(sys.argv[1:])
    print("\n%d failure(s)" % len(failures))
    sys.exit(1 if failures else 0)
