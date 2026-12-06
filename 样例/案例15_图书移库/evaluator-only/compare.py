"""Apply the evaluator-only patch and verify the identical scenario set."""
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
sys.path.insert(0, str(CASE / "runner"))
from verify import check, command, compile_project, hashes, java, load, save, verify

def apply(project, patch):
    result = command(["git", "apply", "--whitespace=error", str(patch)], project, 15)
    assert result["exit_code"] == 0, result
    return result

def main():
    source = CASE / "submitted-project"
    assert load(CASE / "runner" / "observed-results.json")["source_sha256"] == hashes(source)
    reference_patch = HERE / "reference.patch"
    with tempfile.TemporaryDirectory(prefix="architecture-reference-") as tmp:
        work = Path(tmp)
        target = work / "reference"
        shutil.copytree(source, target)
        applied = apply(target, reference_patch) if reference_patch.exists() else None
        report = verify(target, "reference" if applied else "control-repeat")
        report["reference_patch"] = applied
        extension = HERE / "extension.json"
        if extension.exists():
            spec = load(extension)
            report["extension"] = {}
            for variant, project in (("baseline", source), ("reference", target)):
                copy = work / f"extended-{variant}"
                shutil.copytree(project, copy)
                difference = HERE / f"extension-{variant}.patch"
                applied = apply(copy, difference)
                changed = {path for path, value in hashes(copy).items()
                           if hashes(project).get(path) != value}
                assert changed == set(spec[variant]), changed
                build = work / f"classes-{variant}"
                compiled = compile_project(copy, build)
                results = []
                for trial in spec["scenarios"]:
                    observed = java(copy, build, "sample.Main", *trial["args"])
                    check(observed, trial["expected"])
                    results.append(observed)
                report["extension"][variant] = dict(changed_files=sorted(changed), patch=applied,
                                                    compile=compiled, scenarios=results)
    save(HERE / "reference-results.json", report)
    print(report["variant"], len(report["scenarios"]), "CLI checks passed")

if __name__ == "__main__":
    main()
