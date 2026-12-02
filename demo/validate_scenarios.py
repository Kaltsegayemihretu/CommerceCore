"""Check all ten Git revisions independently of RepoTrace. Use --quick to skip execution."""
import argparse
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile

from scenario_graph import graph_checks, independent_graph, in_scope


ROOT = Path(__file__).resolve().parents[1]
TAGS = (
    "01-baseline", "02-notification-disconnect", "03-unintegrated-refund-feature",
    "04-deep-pricing-impact", "05-shared-service-impact", "06-coupling-growth",
    "07-audit-disconnect", "08-indirect-test-impact", "09-layering-drift", "10-combined-review",
)


def read_specs():
    demo = ROOT / "demo"
    manifest = json.loads((demo / "scenario_manifest.json").read_text(encoding="utf-8"))
    graph = json.loads((demo / "graph_expectations.json").read_text(encoding="utf-8"))
    if [row["scenario"] for row in manifest["scenarios"]] != list(TAGS):
        raise ValueError("The manifest must contain all ten ordered scenario tags.")
    if set(graph["scenarios"]) != set(TAGS):
        raise ValueError("Graph expectations must cover exactly the ten scenario tags.")
    return manifest, graph


def git(*args):
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def clean_environment():
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("PYTEST_ADDOPTS", None)
    env.update(PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTHONUTF8="1")
    return env


def run_snapshot(snapshot, row, startup):
    command = [sys.executable, *startup[1:]]
    started = subprocess.run(command, cwd=snapshot, env=clean_environment(), capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=30)
    if started.returncode:
        raise ValueError(f"Startup returned {started.returncode}: {started.stdout}\n{started.stderr}")
    # Running from stdin puts the exported repository first on sys.path. The probe
    # can therefore check an older revision with the oracle shipped on the current branch.
    probed = subprocess.run([sys.executable, "-", row["scenario"]], cwd=snapshot, env=clean_environment(),
                            input=(ROOT / "demo" / "probe_snapshot.py").read_text(encoding="utf-8"),
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    if probed.returncode:
        raise ValueError(f"Policy probe failed: {probed.stdout}\n{probed.stderr}")
    report_path = snapshot / "pytest-results.xml"
    tested = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider",
                             f"--junitxml={report_path}"], cwd=snapshot, env=clean_environment(),
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    if tested.returncode not in (0, 1) or not report_path.is_file():
        raise ValueError(f"pytest could not finish ({tested.returncode}): {tested.stdout}\n{tested.stderr}")
    cases = ElementTree.parse(report_path).findall(".//testcase")
    failed, errors, skipped = [], [], []
    for case in cases:
        module = case.attrib.get("classname", "").replace(".", "/")
        node = f"{module}.py::{case.attrib['name']}"
        if case.find("error") is not None:
            errors.append(node)
        if case.find("skipped") is not None:
            skipped.append(node)
        if case.find("failure") is not None:
            failed.append(node)
    expected = sorted(row["expected_failing_tests"])
    if (errors or skipped or sorted(failed) != expected or len(cases) != row["expected_test_count"]
            or tested.returncode != int(bool(expected))):
        raise ValueError(f"pytest results differ: {len(cases)} cases, failures={sorted(failed)}, "
                         f"errors={errors}, skips={skipped}\n{tested.stdout}")
    return f"startup and policy probes passed, pytest {len(cases) - len(failed)} passed / {len(failed)} failed"


def verify_affected(before, after, row):
    names = before.definitions | after.definitions
    changed = {name for name in names if before.bodies.get(name) != after.bodies.get(name)}
    functions = {after.resolve(name) for name in row["expected_affected_functions"]}
    files = {name.rsplit(".", 1)[0].replace(".", "/") + ".py" for name in functions}
    if files != set(row["expected_affected_files"]):
        raise ValueError(f"Expected affected files differ from the functions' source files: {sorted(files)}")
    examples = functions | {after.resolve(test) for test in row["expected_affected_tests"]}
    for example in examples:
        if not any(graph.distance(example, target) is not None
                   for graph in (after, before) if example in graph.definitions
                   for target in changed & graph.definitions):
            raise ValueError(f"No independent call path from {example} to any changed definition")


def verify_test_oracle(graph, row, spec):
    """The authored 08 list enumerates *all* direct-call-connected tests, including long paths."""
    for name in [*row["expected_affected_functions"], *row["expected_affected_tests"], *row.get("unrelated_tests", [])]:
        graph.resolve(name)
    target = spec.get("test_target")
    if not target:
        return
    distances = graph.test_distances(target)
    expected = {graph.resolve(name) for name in row["expected_affected_tests"]}
    actual = set(distances)
    if actual != expected:
        raise ValueError(f"test paths to {target}: missing={sorted(expected - actual)}, "
                         f"additional={sorted(actual - expected)}")
    unrelated = {graph.resolve(name) for name in row["unrelated_tests"]}
    if (not unrelated or actual & unrelated or len(expected) < 8 or 1 not in distances.values()
            or max(distances.values()) < 5):
        raise ValueError(f"Expected unrelated controls, eight connected tests, and direct and deep tests: {distances}")


def verify(quick):
    manifest, expectations = read_specs()
    previous = None
    startup = manifest.get("startup_command", ["python", "main.py"])
    if not isinstance(startup, list) or not startup or startup[0] not in {"python", "python3"}:
        raise ValueError("startup_command must be an argv array starting with python.")
    for i, row in enumerate(manifest["scenarios"]):
        tag = TAGS[i]
        try:
            base = TAGS[max(0, i - 1)]
            if (row["base"], row["head"]) != (base, tag):
                raise ValueError("Comparison must use the previous tag and this tag (baseline compares to itself).")
            head_ref, base_ref = f"refs/tags/{tag}", f"refs/tags/{base}"
            commit = git("rev-parse", "--verify", head_ref + "^{commit}").decode().strip()
            if i:
                parents = git("rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
                expected_parent = git("rev-parse", "--verify", base_ref + "^{commit}").decode().strip()
                if parents != [expected_parent]:
                    raise ValueError(f"{tag} must directly follow {base} with exactly one parent.")
            names = git("diff", "--name-only", "-z", base_ref, head_ref, "--").decode().split("\x00")
            changed = sorted(name for name in names if name)
            if changed != sorted(row["changed_files"]):
                raise ValueError(f"changed files {changed} differ from {row['changed_files']}")
            archive = git("archive", "--format=zip", commit)
            with ZipFile(io.BytesIO(archive)) as snapshot:
                sources = {name: snapshot.read(name) for name in snapshot.namelist()
                           if name.endswith(".py") and in_scope(name)}
                current = independent_graph(sources)
                for entry in expectations["production_entry_points"]:
                    current.resolve(entry)
                spec = expectations["scenarios"][tag]
                checks = list(graph_checks(previous or current, current, spec, expectations["production_entry_points"]))
                missed = [label for label, ok in checks if not ok]
                if missed:
                    raise ValueError("graph mismatches: " + "; ".join(missed))
                verify_affected(previous or current, current, row)
                verify_test_oracle(current, row, spec)
                status = "startup, policy probes and pytest skipped"
                if not quick:
                    with tempfile.TemporaryDirectory(prefix="commercecore-verify-") as directory:
                        for name in snapshot.namelist():
                            path = PurePosixPath(name)
                            if path.is_absolute() or ".." in path.parts or "\\" in name or ":" in name:
                                raise ValueError(f"Invalid snapshot path {name}")
                        snapshot.extractall(directory)
                        status = run_snapshot(Path(directory), row, startup)
            print(f"{tag}: {commit[:10]}, {len(changed)} changed files, {len(checks)} graph checks, {status}", flush=True)
            previous = current
        except (KeyError, ValueError, OSError, subprocess.SubprocessError) as exc:
            raise ValueError(f"{tag}: {exc}") from exc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="check Git and graph facts only")
    try:
        verify(parser.parse_args().quick)
    except (KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
