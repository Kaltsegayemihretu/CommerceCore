"""Compare the actual RepoTrace change engine and its snapshot maps with the authored ground truth."""
import argparse
from pathlib import Path
import sys

from scenario_graph import Graph, graph_checks, in_scope, module_name
from validate_scenarios import ROOT, read_specs


def repotrace_graph(report):
    """Read the analyzer's linked symbol IDs. Do not infer missing links from the source text."""
    symbols, calls, imports = {}, [], set()
    for file in report["files"]:
        if file["status"] != "ok" or not in_scope(file["file"]):
            continue
        module = module_name(file["file"])
        for symbol in file["symbols"]:
            if symbol["kind"] == "FUNCTION":
                symbols[symbol["id"]] = module + "." + symbol["qualified_name"]
        calls.extend(file["calls"])
        for entry in file["imports"]:
            if entry["kind"] == "ImportFrom" and not entry["level"]:
                imports.add((module, entry["module"]))
            elif entry["kind"] == "Import":
                imports.update((module, name["name"]) for name in entry["names"])
    edges = {(symbols[call["enclosing_symbol_id"]], symbols[call["target_id"]]) for call in calls
             if call["enclosing_symbol_id"] in symbols and call["target_id"] in symbols}
    return Graph(symbols.values(), edges, imports)


def names(values):
    return ", ".join(f"`{name}`" for name in sorted(values)) or "none"


def match_scores(label, expected, candidates):
    true = len(expected & candidates)
    precision = f"{true / len(candidates):.1%}" if candidates else "undefined"
    recall = f"{true / len(expected):.1%}" if expected else "undefined"
    return [
        f"- {label} included {true} of {len(expected)} expected tests among {len(candidates)} candidates. "
        f"Precision {precision}, recall {recall}.",
        f"  - Missing {names(expected - candidates)}.",
        f"  - Additional {names(candidates - expected)}.",
    ]


def section(row, spec, entry_points, analyzer):
    keep = {}
    review = analyzer(ROOT, row["base"], row["head"], keep=keep)
    if review["status"] != "ok":
        raise ValueError(f"Comparison {row['scenario']} returned {review['status']}: {review['warnings']}")
    before = repotrace_graph(keep["reports"]["before"])
    after = repotrace_graph(keep["reports"]["after"])
    title = f"## {row['scenario']}"
    out = [title, "", f"Compared `{row['base']}` ({review['base']['commit'][:10]}) "
           f"with `{row['head']}` ({review['head']['commit'][:10]}).", ""]
    changed = {c["qualified_name"] for c in review["changes"]}
    affected = {c["qualified_name"] for entry in review["changes"] for c in entry["review_candidates"]}
    files = {c["file"] for c in review["files"]}
    untouched = {c["file"] for entry in review["changes"] for c in entry["review_candidates"]
                 if c["file"].startswith("commercecore/") and c["file"] not in files}
    missing_files = set(row["changed_files"]) - files
    extra_files = files - set(row["changed_files"])
    out += [f"- Changed files reported {names(files)}.", f"- Changed definitions reported {names(changed)}.",
            f"- Untouched application files with reported callers {names(untouched)}."]
    if missing_files or extra_files:
        out.append(f"- Differences from the Git file list. Missing {names(missing_files)}. "
                   f"Additional {names(extra_files)}.")
    expected_functions = set(row["expected_affected_functions"])
    out += [f"- Expected functions present as changed definitions or affected callers "
            f"{names(expected_functions & (changed | affected))}.",
            f"- Expected functions absent from those two lists {names(expected_functions - changed - affected)}."]
    considered = list(graph_checks(before, after, spec, entry_points))
    out += ["", "Checks against the resolved snapshot maps", ""]
    out += [f"- {'Confirmed' if ok else '**Missed**'} · `{label}`." for label, ok in considered]
    if not considered:
        out.append("- No edge or reachability prediction for this comparison.")
    out += ["", "Test selection", ""]
    plan = review["test_plan"]
    all_rows = plan["all_tests"]
    all_tests = {item["name"] for item in all_rows}
    ranked = {item["name"] for item in plan["tests"]}
    expected_tests = set(row["expected_affected_tests"])
    negatives = set(row.get("unrelated_tests", []))
    out += [f"- The default run-first list selected {plan['selected']} of {plan['total_candidates']} candidates.",
            f"- Named expected tests found in the full evidence {names(expected_tests & all_tests)}.",
            f"- Named expected tests missing from the full evidence {names(expected_tests - all_tests)}.",
            f"- Designated unrelated controls included in the full evidence {names(negatives & all_tests)}."]
    # Show a real witness for a distant test and a nearby one, with their tier and version.
    if all_rows:
        closest = all_rows[0]
        farthest = max(all_rows, key=lambda row: row["distance"])
        for item in ([closest] if closest is farthest else [closest, farthest]):
            versions = "/".join(item["seen_in"])
            chain = " -> ".join(item["chain"])
            out.append(f"- {item['tier'].capitalize()} test path ({versions}) `{chain}`.")
    if spec.get("test_target"):
        out += ["", f"The exhaustive test oracle for `{spec['test_target']}` contains "
                f"{len(expected_tests)} tests. Its negative controls are {names(negatives)}.", ""]
        out += match_scores("Default run-first list", expected_tests, ranked)
        out += match_scores("All candidates", expected_tests, all_tests)
    if review.get("gaps"):
        out += ["", "Context reported outside changed definitions", ""]
        out += [f"- `{g['file']}` · {g['message']}" for g in review["gaps"]]
    if review["warnings"]:
        out += ["", "Analyzer notes", "", *[f"- {warning}" for warning in review["warnings"]]]
    return "\n".join(out)


def measure(repotrace_root):
    if repotrace_root:
        root = repotrace_root.resolve()
        if not (root / "repotrace" / "changes" / "change_impact.py").is_file():
            raise ValueError(f"Cannot find the RepoTrace source tree under {root}")
        sys.path.insert(0, str(root))
    try:
        from repotrace.changes.change_impact import analyze_change_impact
    except ImportError as exc:
        raise ValueError("Supply --repotrace-root PATH pointing to the RepoTrace checkout.") from exc
    manifest, expectations = read_specs()
    sections = [
        "# Measured RepoTrace results",
        "These observations come from RepoTrace's change engine with its default depth and 20-test budget. "
        "Map checks use its linked symbol IDs from both tagged revisions. The independent validator "
        "checks the same claims against Python syntax and runs pytest separately.",
        "A removed call between surviving functions can be verified by comparing the two maps. "
        "The review does not produce a dedicated alert for every such edge, a business-layer policy, "
        "or a proof of runtime reachability. Tests listed for individual scenarios are selected examples "
        "except where an exhaustive test oracle is identified.",
    ]
    for row in manifest["scenarios"]:
        print(f"Comparing {row['base']} and {row['head']}", file=sys.stderr, flush=True)
        sections.append(section(row, expectations["scenarios"][row["scenario"]],
                                expectations["production_entry_points"], analyze_change_impact))
    return "\n\n".join(sections) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    embedded = ROOT.parent.parent
    parser.add_argument("--repotrace-root", type=Path,
                        default=embedded if (embedded / "repotrace").is_dir() else None)
    parser.add_argument("--output", type=Path, help="save the measured Markdown report")
    args = parser.parse_args()
    try:
        report = measure(args.repotrace_root)
        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            print(report, end="")
    except (KeyError, ValueError, OSError) as error:
        sys.exit(str(error))
