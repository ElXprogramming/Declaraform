"""Read client/src without modifying it and regenerate four files beside this script.

The outputs are imports.csv, DSM.csv, architecture.dot and architecture.png.
Run from any working directory with Graphviz on PATH.
"""

import csv
import subprocess
from pathlib import Path

import tree_sitter_javascript as js
from tree_sitter import Language, Parser

OUT_DIR = Path(__file__).resolve().parent
REPO_ROOT = OUT_DIR.parents[1]
SOURCE_ROOT = REPO_ROOT / "client" / "src"
FEATURES = {"IndividualForm", "GroupForm", "PdfMerger"}
PATHS = (
    "main.jsx",
    "App.jsx",
    "features/individualForm/IndividualForm.jsx",
    "features/groupForm/GroupForm.jsx",
    "features/pdfMerger/PdfMerger.jsx",
    "features/pdfGeneration/generatePdf.js",
    "components/common/PdfPreviewCanvas.jsx",
    "components/form/SignatureCanvas.jsx",
    "hooks/useBrowserStorage.js",
    "utils/pdfStorage.js",
    "utils/security.js",
    "utils/constants.js",
)


def collect_imports(files):
    """Record every static import, counting only direct edges within scope."""
    parser = Parser(Language(js.language()))
    targets = {}
    for index, path in enumerate(files):
        targets[path] = targets[path.with_suffix("")] = index

    rows = []
    edges = set()
    for index, path in enumerate(files):
        tree = parser.parse(path.read_bytes())
        if tree.root_node.has_error:
            print("Check JSX text diagnostics:", path.name)
        for node in tree.root_node.named_children:
            if node.type != "import_statement":
                continue
            source = node.child_by_field_name("source")
            line = node.start_point.row + 1
            if node.has_error or source is None:
                raise ValueError(f"Invalid import at {path}:{line}")
            specifier = source.text.decode("utf-8")[1:-1]
            target = ""
            if specifier.startswith("."):
                resolved = (path.parent / specifier).resolve()
                if resolved in targets:
                    dest = targets[resolved]
                    target = files[dest].stem
                    edges.add((index, dest))
            rows.append([path.stem, line, specifier, target])
    return rows, edges


def write_tables(names, rows, edges):
    """Use the same module ordering for the rows and columns of the DSM."""
    with (OUT_DIR / "imports.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["Importer", "Line", "Source", "Included target"])
        writer.writerows(rows)

    with (OUT_DIR / "DSM.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["Importer", *names])
        for i, name in enumerate(names):
            flags = [int((i, j) in edges) for j in range(len(names))]
            writer.writerow([name, *flags])


def write_diagram(names, edges):
    """Highlight feature interfaces by name regardless of their list order."""
    dot = [
        "digraph G {",
        'graph [rankdir=TB, nodesep=0.22, ranksep=0.65, bgcolor="white"];',
        'node [shape=component,style=filled,fontname="Helvetica",'
        'fontsize=14,color="#236080"]; edge [color="#527387",arrowsize=0.7];',
    ]
    for i, name in enumerate(names):
        color = "#cceee7" if name in FEATURES else "#e3effa"
        dot.append(f'n{i} [label="{name}",fillcolor="{color}"];')
    dot.extend(f"n{i} -> n{j};" for i, j in sorted(edges))
    dot.append("}")
    graph = OUT_DIR / "architecture.dot"
    graph.write_text("\n".join(dot), encoding="utf-8")
    image = OUT_DIR / "architecture.png"
    subprocess.run(["dot", "-Tpng", "-Gdpi=180", graph, "-o", image], check=True)


def main():
    files = [(SOURCE_ROOT / path).resolve() for path in PATHS]
    names = [path.stem for path in files]
    rows, edges = collect_imports(files)
    write_tables(names, rows, edges)
    write_diagram(names, edges)
    print(f"{len(files)} parsed modules, {len(edges)} direct internal imports")
    for i, name in enumerate(names):
        deps = [names[j] for src, j in sorted(edges) if src == i]
        print(name, "depends on", ", ".join(deps) or "none in scope")


if __name__ == "__main__":
    main()
