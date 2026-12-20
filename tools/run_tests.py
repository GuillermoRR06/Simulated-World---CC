"""Ejecuta las pruebas de INSTINCT como módulos independientes de Python."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TEST_DIRS = ("simulation/tests", "test_instinct", "ui/tests")
TIMEOUT = 90


def discover_tests() -> list[str]:
    modules = []
    for directory in TEST_DIRS:
        folder = ROOT / directory
        files = sorted({
            *folder.glob("test_*.py"),
            *folder.glob("*_test.py"),
        })

        if not files:
            raise RuntimeError(f"No tests found in {directory}")

        for file in files:
            module = ".".join(file.relative_to(ROOT).with_suffix("").parts)
            modules.append(module)

    return modules


def main() -> int:
    try:
        modules = discover_tests()
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    # Las pruebas usan assert, por lo que no deben ejecutarse con optimización.
    env.pop("PYTHONOPTIMIZE", None)

    failures = []
    print(f"Running {len(modules)} test modules...", flush=True)

    for module in modules:
        print(f"\n--- {module} ---", flush=True)

        try:
            result = subprocess.run(
                [sys.executable, "-m", module],
                cwd=ROOT,
                env=env,
                timeout=TIMEOUT,
                check=False,
            )
        except subprocess.TimeoutExpired:
            failures.append(module)
            print(f"FAIL: timeout ({TIMEOUT}s)", flush=True)
            continue

        if result.returncode == 0:
            print("PASS", flush=True)
        else:
            failures.append(module)
            print(f"FAIL: exit code {result.returncode}", flush=True)

    print(f"\nPassed: {len(modules) - len(failures)}/{len(modules)}")
    print(f"Failed: {len(failures)}")
    for module in failures:
        print(f" - {module}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
