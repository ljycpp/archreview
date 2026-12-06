"""Apply reference patches in temporary copies and repeat the same checks."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

EVAL = Path(__file__).resolve().parent
CASE = EVAL.parent
sys.path.insert(0, str(CASE / "runner"))
from verify import assert_case, compile_project, hashes, record, run_main, store, verify

def apply(project, patch):
    result = record(["git", "apply", str(patch)], project, 8)
    assert result["exit_code"] == 0, result
    return result

def main():
    source = CASE / "submitted-project"
    baseline_lock = json.loads((CASE / "runner/observed-results.json").read_text(encoding="utf-8"))
    assert baseline_lock["source_sha256"] == hashes(source)
    with tempfile.TemporaryDirectory(prefix="java-case-reference-") as temporary:
        work = Path(temporary)
        fixed = work / "reference"
        shutil.copytree(source, fixed)
        patch = EVAL / "reference.patch"
        patch_result = apply(fixed, patch) if patch.exists() else None
        result = verify(fixed, True)
        result["reference_patch"] = patch_result
        if patch_result is None:
            result["variant"] = "control-repeat"
        extension_path = EVAL / "extension.json"
        if extension_path.exists():
            scenario = json.loads(extension_path.read_text(encoding="utf-8"))
            original = work / "baseline-extension"
            shutil.copytree(source, original)
            variants = {}
            for name, project in (("baseline", original), ("fixed", fixed)):
                extra = EVAL / f"extension-{name}.patch"
                applied = apply(project, extra)
                build = work / f"extension-classes-{name}"
                compiled = compile_project(project, build)
                response = run_main(build, project, scenario["args"])
                assert_case(response, {"code": 0, "stdout": scenario["out"], "stderr": ""}, "new mode")
                help_response = run_main(build, project, [])
                assert help_response["exit_code"] == 2 and scenario["help"] in help_response["stderr"]
                changed = [line.removeprefix("+++ b/") for line in extra.read_text(encoding="utf-8").splitlines()
                           if line.startswith("+++ b/")]
                variants[name] = {"changed_files": changed, "patch": applied, "compile": compiled,
                                  "response": response, "help": help_response}
            result["extension"] = variants
    store(result, EVAL / "reference-results.json")
    print(f"{result['variant']}: {len(result['scenarios'])} CLI scenarios passed"
          + ("; harness outcome verified" if "service_harness" in result else ""))

if __name__ == "__main__":
    main()
