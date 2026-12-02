"""A small, independent graph oracle for CommerceCore's explicitly named Python calls."""
import ast
from collections import defaultdict, deque
from pathlib import PurePosixPath


def module_name(path):
    parts = list(PurePosixPath(path).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def in_scope(path):
    return path == "main.py" or path.startswith(("commercecore/", "tests/"))


class Graph:
    def __init__(self, definitions, edges, imports, bodies=None):
        self.definitions = set(definitions)
        self.bodies = bodies or {}
        self.edges = set(edges)
        self.imports = set(imports)
        self.names = defaultdict(list)
        self.children = defaultdict(set)
        for symbol in self.definitions:
            self.names[symbol.rsplit(".", 1)[-1]].append(symbol)
        for caller, callee in self.edges:
            self.children[caller].add(callee)

    def resolve(self, name):
        if name in self.definitions:
            return name
        matches = self.names.get(name, [])
        if len(matches) != 1:
            raise ValueError(f"{name!r} has {len(matches)} matching functions: {sorted(matches)}")
        return matches[0]

    def has_edge(self, caller, callee):
        try:
            return (self.resolve(caller), self.resolve(callee)) in self.edges
        except ValueError:
            # A newly added or deleted function has no edges on the other side.
            if caller not in self.names and caller not in self.definitions:
                return False
            if callee not in self.names and callee not in self.definitions:
                return False
            raise

    def distance(self, source, target):
        source, target = self.resolve(source), self.resolve(target)
        todo = deque([(source, 0)])
        seen = {source}
        while todo:
            node, depth = todo.popleft()
            if node == target:
                return depth
            for child in self.children[node] - seen:
                seen.add(child)
                todo.append((child, depth + 1))
        return None

    def test_distances(self, target):
        tests = (name for name in self.definitions if name.startswith("tests.")
                 and name.rsplit(".", 1)[-1].startswith("test_"))
        result = {}
        for name in tests:
            depth = self.distance(name, target)
            if depth is not None:
                result[name] = depth
        return result


def independent_graph(sources):
    """Resolve explicit module-level imports and plain top-level functions only.

    Does not import the program, infer method dispatch, attach fixtures to tests, or
    count a function passed as a value as a call. This is the fixture's declared scope.
    """
    modules = {module_name(path): ast.parse(source, filename=path)
               for path, source in sources.items() if path.endswith(".py") and in_scope(path)}
    functions, bindings, imports = {}, {}, set()
    for module, tree in modules.items():
        names = bindings[module] = {}
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                full = f"{module}.{node.name}"
                names[node.name] = full
                functions[full] = node
            elif isinstance(node, ast.ImportFrom):
                origin = node.module or ""
                if node.level:
                    prefix = module.split(".")[:-node.level]
                    origin = ".".join(prefix + ([origin] if origin else []))
                elif origin not in modules and module.startswith("tests.") and f"tests.{origin}" in modules:
                    origin = f"tests.{origin}"
                imports.add((module, origin))
                for item in node.names:
                    names[item.asname or item.name] = f"{origin}.{item.name}"
            elif isinstance(node, ast.Import):
                for item in node.names:
                    imports.add((module, item.name))
                    root_name = item.name.split(".")[0]
                    names[item.asname or root_name] = item.name if item.asname else root_name
    edges = set()
    for caller, definition in functions.items():
        names = bindings[caller.rsplit(".", 1)[0]]
        for statement in definition.body:
            for call in ast.walk(statement):
                if not isinstance(call, ast.Call):
                    continue
                expression = call.func
                attributes = []
                while isinstance(expression, ast.Attribute):
                    attributes.append(expression.attr)
                    expression = expression.value
                if isinstance(expression, ast.Name) and expression.id in names:
                    target = ".".join([names[expression.id]] + list(reversed(attributes)))
                    if target in functions:
                        edges.add((caller, target))
    bodies = {name: ast.dump(node, include_attributes=False) for name, node in functions.items()}
    return Graph(functions, edges, imports, bodies)


def graph_checks(before, after, scenario, entry_points):
    """Yield the evidence checks in the same order for either graph reader."""
    for kind, desired in (("added", (False, True)), ("removed", (True, False))):
        for caller, callee in scenario.get(f"{kind}_call_edges", []):
            states = before.has_edge(caller, callee), after.has_edge(caller, callee)
            yield f"{kind} call {caller} -> {callee}", states == desired
        for origin, target in scenario.get(f"{kind}_import_edges", []):
            edge = origin, target
            states = edge in before.imports, edge in after.imports
            yield f"{kind} import {origin} -> {target}", states == desired
    for path in scenario.get("required_paths", []):
        if len(path) < 2:
            raise ValueError(f"Expected at least two functions in {path}")
        yield "path " + " -> ".join(path), all(after.has_edge(a, b) for a, b in zip(path, path[1:]))
    for start, end in scenario.get("absent_paths", []):
        yield f"no path {start} -> {end}", after.distance(start, end) is None
    for target in scenario.get("disconnected_functions", []):
        reaches = [entry for entry in entry_points if after.distance(entry, target) is not None]
        label = f"no path from {len(entry_points)} production entries to {target}"
        if reaches:
            label += " (reached by " + ", ".join(reaches) + ")"
        yield label, bool(entry_points) and not reaches
    for callee, callers in scenario.get("required_callers", {}).items():
        for caller in callers:
            yield f"caller {caller} -> {callee}", after.has_edge(caller, callee)
