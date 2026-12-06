"""Verify one JDK 21 case without running any external service."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
CASE = HERE.parent

def binary(name):
    home = os.environ.get("JAVA_HOME")
    suffix = ".exe" if os.name == "nt" else ""
    return str(Path(home) / "bin" / (name + suffix)) if home else name

def command(args, cwd, timeout):
    task = subprocess.run([str(arg) for arg in args], cwd=cwd, timeout=timeout, capture_output=True)
    stdout = task.stdout.decode("utf-8").replace("\r\n", "\n")
    stderr = task.stderr.decode("utf-8").replace("\r\n", "\n")
    return dict(command=task.args, cwd=str(cwd), timeout_seconds=timeout,
                exit_code=task.returncode, stdout=stdout, stderr=stderr)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def hashes(project):
    return {p.relative_to(project).as_posix(): sha(p.read_bytes())
            for p in sorted(project.rglob("*.java"))}

def load(file):
    return json.loads(file.read_text(encoding="utf-8"))

def save(file, data):
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")

JAVA_UTF8 = ["-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8"]
JDK_TOOL_UTF8 = ["-J" + option for option in JAVA_UTF8]

def compile_project(project, build):
    sources = sorted(project.glob("src/**/*.java"))
    assert sources, project
    build.mkdir()
    result = command([binary("javac"), *JDK_TOOL_UTF8, "--release", "21", "-encoding", "UTF-8",
                      "-d", build, *sources], project, 30)
    assert result["exit_code"] == 0, result
    return result

def java(project, build, klass, *args):
    return command([binary("java"), *JAVA_UTF8, "-cp", build, klass, *args], project, 8)

def check(result, expected):
    actual = {"code": result["exit_code"], "stdout": result["stdout"].removesuffix("\n"),
              "stderr": result["stderr"].removesuffix("\n")}
    assert actual == expected, (expected, actual, result["command"])

def verify(project, mode):
    spec = load(HERE / "scenarios.json")
    expectation = "fixed" if mode in ("reference", "control-repeat") else "baseline"
    versions = {name: command([binary(name), "-version"], project, 8)
                for name in ("java", "javac")}
    assert all(record["exit_code"] == 0 for record in versions.values()), versions
    report = {"case": spec["case"], "variant": mode, "jdk": versions,
              "source_sha256": hashes(project), "scenarios": []}
    with tempfile.TemporaryDirectory(prefix="architecture-jdk-") as tmp:
        build = Path(tmp) / "classes"
        report["compile"] = compile_project(project, build)
        for item in spec["scenarios"]:
            observed = java(project, build, "sample.Main", *item["args"])
            check(observed, item[expectation])
            entry = dict(id=item["name"], input=item["args"], observed=observed)
            if "input_scale" in item:
                entry.update(input_scale=item["input_scale"], metric_unit=item["metric_unit"],
                             metric_kind="runtime operation counter")
            report["scenarios"].append(entry)
        if "jdeps" in spec:
            observed = command([binary("jdeps"), *JDK_TOOL_UTF8, "-verbose:class", "-filter:none", build], project, 20)
            expectations = spec["jdeps"][expectation]
            assert observed["exit_code"] == 0, observed
            for source, target, present in expectations:
                found = any(line.split()[:3] == [source, "->", target]
                            for line in observed["stdout"].splitlines())
                assert found == present, (source, target, observed)
            report["dependency_check"] = {"expected_edges": expectations, "observed": observed}
        if "service_harness" in spec:
            test = spec["service_harness"]
            observed = command([binary("javac"), *JDK_TOOL_UTF8, "-J-Duser.language=en",
                                "--release", "21", "-encoding", "UTF-8",
                                "-cp", build, "-d", build, HERE / "ServiceChecks.java"], project, 20)
            harness = {"compile": observed}
            if expectation == "baseline":
                assert observed["exit_code"] == 1, observed
                assert test["baseline_diagnostic"] in observed["stderr"], observed
            else:
                execution = java(project, build, "sample.ServiceChecks")
                check(execution, test["fixed"])
                harness["execution"] = execution
            report["service_harness"] = harness
    return report

def verify_archive(archive, project, destination):
    expected = {p.relative_to(project).as_posix(): p.read_bytes()
                for p in project.rglob("*") if p.is_file()}
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
        names = bundle.namelist()
        assert len(names) == len(set(names)) and set(names) == expected.keys(), names
        assert all(name in ("README.md", "ARCHITECTURE.md", "API.md")
                   or (name.startswith("src/") and name.endswith(".java")) for name in names), names
        for name, data in expected.items():
            assert bundle.read(name) == data, name
        bundle.extractall(destination)
    return verify(destination, "upload-zip")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upload", action="store_true", help="verify extracted upload ZIP")
    args = parser.parse_args()
    project = CASE / "submitted-project"
    if args.upload:
        archive, = CASE.glob("*_上传包.zip")
        with tempfile.TemporaryDirectory(prefix="architecture-upload-") as tmp:
            report = verify_archive(archive, project, Path(tmp))
        save(HERE / "upload-results.json", report)
    else:
        report = verify(project, "baseline")
        save(HERE / "observed-results.json", report)
    print(report["variant"], len(report["scenarios"]), "CLI checks passed")

if __name__ == "__main__":
    main()
