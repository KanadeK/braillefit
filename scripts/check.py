"""BrailleFit's single local and CI release gate."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
VERSION = "0.1.0"


def run(
    command: list[str],
    *,
    cwd: Path = ROOT,
    expected: int = 0,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    print(f"> {subprocess.list2cmdline(command)}")
    result = subprocess.run(
        command,
        cwd=cwd,
        check=False,
        text=True,
        capture_output=capture,
    )
    if result.returncode != expected:
        if capture:
            print(result.stdout, end="")
            print(result.stderr, end="", file=sys.stderr)
        raise SystemExit(
            f"Gate command exited {result.returncode}; expected {expected}: "
            f"{subprocess.list2cmdline(command)}"
        )
    return result


def verify_source_examples(python: str) -> None:
    with tempfile.TemporaryDirectory(prefix="braillefit-source-") as temporary:
        base = Path(temporary)
        cases = [
            ("short-book.brf", "success", 0, True),
            ("boundary-40x9.brf", "boundary", 0, True),
            ("height-10-lines.brf", "overflow", 1, False),
            ("invalid-utf8.brf", "invalid", 2, None),
        ]
        for input_name, output_name, exit_code, compatible in cases:
            output = base / output_name
            run(
                [
                    python,
                    "-m",
                    "braillefit",
                    "check",
                    str(ROOT / "examples" / input_name),
                    "--profiles",
                    str(ROOT / "examples" / "profiles.json"),
                    "--output",
                    str(output),
                ],
                expected=exit_code,
                capture=True,
            )
            if compatible is not None:
                payload = json.loads((output / "report.json").read_text(encoding="utf-8"))
                if payload["overall_compatible"] is not compatible:
                    raise SystemExit(
                        f"Example {input_name} produced the wrong compatibility result."
                    )
            elif output.exists():
                raise SystemExit(f"Invalid example {input_name} unexpectedly created reports.")


def build_distributions(python: str) -> Path:
    if DIST.resolve().parent != ROOT.resolve():
        raise SystemExit(f"Refusing to clean unexpected distribution path: {DIST}")
    if DIST.exists():
        shutil.rmtree(DIST)
    run([python, "-m", "build", "--outdir", str(DIST), str(ROOT)])

    wheel = DIST / f"braillefit-{VERSION}-py3-none-any.whl"
    source = DIST / f"braillefit-{VERSION}.tar.gz"
    if not wheel.is_file() or not source.is_file():
        raise SystemExit("Build did not produce the expected wheel and source archive.")
    return wheel


def verify_installed_wheel(uv: str, wheel: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="braillefit-wheel-") as temporary:
        base = Path(temporary)
        environment = base / "venv"
        run([uv, "venv", str(environment), "--python", sys.executable])
        clean_python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run([uv, "pip", "install", "--python", str(clean_python), "--no-deps", str(wheel)])

        shutil.copytree(ROOT / "examples", base / "examples")
        executable = environment / (
            "Scripts/braillefit.exe" if os.name == "nt" else "bin/braillefit"
        )
        result = run(
            [
                str(executable),
                "check",
                "examples/short-book.brf",
                "--profiles",
                "examples/profiles.json",
                "--output",
                "demo-report",
            ],
            cwd=base,
            capture=True,
        )
        if "display-40x9 | 40x9 | FITS | 0" not in result.stdout:
            raise SystemExit("Installed entry point did not produce the documented real result.")
        payload = json.loads((base / "demo-report" / "report.json").read_text(encoding="utf-8"))
        if payload["tool"]["version"] != VERSION or payload["overall_compatible"] is not True:
            raise SystemExit("Installed wheel report has unexpected version or compatibility data.")


def verify_readme() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    command = (
        "braillefit check examples/short-book.brf --profiles examples/profiles.json "
        "--output demo-report"
    )
    if command not in readme:
        raise SystemExit(
            "README no longer contains the installed-entry-point command used by the gate."
        )


def main() -> None:
    uv = shutil.which("uv")
    if uv is None:
        raise SystemExit("uv is required; install uv 0.11.20 and rerun this gate.")

    python = sys.executable
    run([python, "-m", "ruff", "format", "--check", "."])
    run([python, "-m", "ruff", "check", "."])
    run([python, "-m", "mypy", "src", "tests", "scripts"])
    with tempfile.TemporaryDirectory(prefix="braillefit-pytest-") as temporary:
        run(
            [
                python,
                "-m",
                "pytest",
                "--basetemp",
                str(Path(temporary) / "cases"),
                "-o",
                f"cache_dir={Path(temporary) / 'cache'}",
            ]
        )
    run([uv, "audit", "--locked"])
    verify_source_examples(python)
    verify_readme()
    wheel = build_distributions(python)
    verify_installed_wheel(uv, wheel)
    print("BRAILLEFIT_RELEASE_GATE=PASS")


if __name__ == "__main__":
    main()
