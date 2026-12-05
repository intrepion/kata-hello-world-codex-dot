"""Report authored CLI source coverage from a branch-instrumented Rust binary."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("binary", type=Path)
parser.add_argument("llvm_bin", type=Path, help="LLVM tools from the compiler used to build the binary")
args = parser.parse_args()
binary = args.binary.resolve(strict=True)
llvm_bin = args.llvm_bin.resolve(strict=True)
source = (Path(__file__).resolve().parents[2] / "cli/src/main.rs").resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="hello-world-cli-coverage-") as scratch:
    scratch = Path(scratch)
    env = dict(os.environ, LLVM_PROFILE_FILE=str(scratch / "smoke-%p.profraw"))
    subprocess.run(
        [sys.executable, str(Path(__file__).with_name("cli_terminal_smoke.py")), str(binary)],
        env=env, check=True, timeout=45,
    )
    profiles = sorted(scratch.glob("smoke-*.profraw"))
    if len(profiles) != 2 or any(path.stat().st_size == 0 for path in profiles):
        raise SystemExit("Expected profiles from both clean terminal exits.")
    merged = scratch / "merged.profdata"
    subprocess.run(
        [str(llvm_bin / "llvm-profdata"), "merge", "--sparse", *map(str, profiles), "-o", str(merged)],
        check=True, timeout=30,
    )
    report = json.loads(subprocess.check_output(
        [str(llvm_bin / "llvm-cov"), "export", str(binary), "-instr-profile", str(merged), str(source)],
        text=True, timeout=30,
    ))
files = [entry for unit in report["data"] for entry in unit["files"]]
if len(files) != 1 or Path(files[0]["filename"]).resolve() != source:
    raise SystemExit("The report did not isolate the authored CLI source.")
summary = files[0]["summary"]
if not summary["branches"]["count"]:
    raise SystemExit("Branch coverage is missing. Build with -Z coverage-options=branch.")
print(json.dumps({"scope": "cli/src/main.rs", "lines": summary["lines"], "branches": summary["branches"]}))
