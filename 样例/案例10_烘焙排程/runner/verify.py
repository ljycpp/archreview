"""Compile and run deterministic baseline and reference checks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

CASE = Path(__file__).resolve().parents[1]
RUNNER = Path(__file__).resolve().parent

def binary(name):
    home = os.environ.get("JAVA_HOME")
    return str(Path(home) / "bin" / (name + (".exe" if os.name == "nt" else ""))) if home else name

def record(command, cwd, seconds):
    result = subprocess.run([str(arg) for arg in command], cwd=cwd, capture_output=True,
                            encoding="utf-8", errors="replace", timeout=seconds)
    return {"command": result.args, "cwd": str(cwd), "timeout_seconds": seconds,
            "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}

def hashes(project):
    return {file.relative_to(project).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
            for file in sorted(project.glob("src/**/*.java"))}

def jdk(cwd):
    return {name: record([binary(name), flag], cwd, 5)
            for name, flag in (("java", "-version"), ("javac", "-version"))}

def compile_project(project, build):
    sources = sorted(project.glob("src/**/*.java"))
    assert sources
    build.mkdir()
    result = record([binary("javac"), "--release", "21", "-encoding", "UTF-8", "-d", build, *sources], project, 25)
    assert result["exit_code"] == 0, result
    return result

def run_main(build, project, args):
    return record([binary("java"), "-cp", build, "sample.Main", *args], project, 4)

def assert_case(observed, expected, name):
    actual = {"code": observed["exit_code"], "stdout": observed["stdout"].removesuffix("\n"),
              "stderr": observed["stderr"].removesuffix("\n")}
    assert actual == expected, (name, expected, actual)

def expand(value, raw):
    return re.sub(r"\{\{sha256:(\d+)\}\}",
                  lambda found: hashlib.sha256(raw[int(found[1])].encode("utf-8")).hexdigest(), value)

def verify(project, fixed):
    definition = json.loads((RUNNER / "scenarios.json").read_text(encoding="utf-8"))
    report = {"case": CASE.name, "variant": "reference" if fixed else "baseline",
              "jdk": jdk(project), "source_sha256": hashes(project), "scenarios": []}
    with tempfile.TemporaryDirectory(prefix="java-case-run-") as temporary:
        build = Path(temporary) / "classes"
        report["compile"] = compile_project(project, build)
        for scenario in definition["scenarios"]:
            raw = scenario["args"]
            args = [expand(value, raw) for value in raw]
            expected = scenario["fixed" if fixed else "baseline"].copy()
            expected["stdout"] = expand(expected["stdout"], raw)
            observed = run_main(build, project, args)
            assert_case(observed, expected, scenario["name"])
            entry = {"id": scenario["name"], "input": args, "observed": observed}
            if scenario["name"].startswith("scale-"):
                entry["input_scale"] = int(scenario["name"].partition("-")[2])
                entry["metric_kind"] = "operation counter emitted by the executed program"
            report["scenarios"].append(entry)
        if definition["service_harness"]:
            compile_harness = record([binary("javac"), "-J-Duser.language=en", "-J-Duser.country=US",
                                      "--release", "21", "-encoding", "UTF-8", "-cp", build, "-d", build,
                                      RUNNER / "ServiceChecks.java"], project, 15)
            report["service_harness"] = {"compile": compile_harness}
            if fixed:
                assert compile_harness["exit_code"] == 0, compile_harness
                run = record([binary("java"), "-cp", build, "sample.ServiceChecks"], project, 4)
                assert run["exit_code"] == 0, run
                report["service_harness"]["execution"] = run
            else:
                assert compile_harness["exit_code"] != 0 and "constructor Engine" in compile_harness["stderr"], compile_harness
    return report

def store(report, path):
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=CASE / "submitted-project")
    parser.add_argument("--fixed", action="store_true")
    parser.add_argument("--output", type=Path, default=RUNNER / "observed-results.json")
    args = parser.parse_args()
    report = verify(args.project.resolve(), args.fixed)
    store(report, args.output)
    print(f"{report['variant']}: {len(report['scenarios'])} CLI scenarios passed"
          + ("; harness outcome verified" if "service_harness" in report else ""))

if __name__ == "__main__":
    main()
