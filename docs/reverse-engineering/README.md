# Declaraform — Reverse Engineering Analysis

## 1. Overview

This directory contains the reverse engineering analysis of Declaraform,
a client-side web application developed for generating individual and
group academic declaration forms and merging PDF documents.

The analysis was conducted to recover the application's structural
architecture, identify module dependencies and support future software
maintenance and evolution activities.

## 2. Analysis Information

| Attribute | Details |
|---|---|
| Course | KK45103 Software Evolution Management |
| Analyst | Timothy Lainor |
| Role | Lead Comprehension and Reverse Engineering Analyst |
| Baseline Commit | 3d24a31 |
| Analysis Method | Static Source Code Analysis |
| Programming Language | JavaScript and JSX |
| Selected Modules | 12 |
| Direct Internal Dependencies | 32 |

## 3. Tools and Environment

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.12.3 | Analysis script execution |
| Tree-sitter | 0.27.0 | Source code parsing |
| Tree-sitter JavaScript | 0.25.0 | JavaScript and JSX grammar |
| Graphviz | 2.43.0 | Dependency visualisation |

## 4. Directory Contents

| File | Description |
|---|---|
| [analyse.py](analyse.py) | Automated static dependency analysis script |
| [architecture.png](architecture.png) | Generated component dependency diagram |
| [architecture.dot](architecture.dot) | Graphviz diagram source |
| [DSM.csv](DSM.csv) | Dependency Structure Matrix |
| [imports.csv](imports.csv) | Extracted import statements and source locations |

## 5. Recovered Architecture

![Declaraform Architecture](architecture.png)

The recovered architecture identifies four logical areas:

- Application entry and control
- Feature modules
- Supporting components
- Shared utilities

Arrows represent direct import dependencies between the selected
modules. Green components represent the three primary application
features.

## 6. Dependency Analysis

The Dependency Structure Matrix represents direct dependencies
between the selected source modules.

- 1 indicates a direct import dependency.
- 0 indicates no direct import dependency within the selected scope.
- Rows represent importing modules.
- Columns represent imported modules.

### Coupling Measurements

| Module | Fan-out | Fan-in |
|---|---:|---:|
| main | 3 | 0 |
| App | 5 | 1 |
| IndividualForm | 6 | 1 |
| GroupForm | 6 | 1 |
| PdfMerger | 4 | 1 |
| generatePdf | 2 | 3 |
| PdfPreviewCanvas | 1 | 3 |
| SignatureCanvas | 1 | 2 |
| useBrowserStorage | 2 | 3 |
| pdfStorage | 1 | 1 |
| security | 1 | 10 |
| constants | 0 | 6 |
| **Total** | **32** | **32** |

## 7. Key Findings

- The security module recorded the highest fan-in, with ten
  incoming dependencies.
- IndividualForm and GroupForm recorded the highest fan-out,
  with six outgoing dependencies each.
- All three primary features share PDF generation and preview
  functionality.
- Declaration drafts use sessionStorage, while PDF merger files
  use IndexedDB.
- No circular dependencies were identified within the selected
  modules.

These findings support technical impact analysis, ripple effect
identification and regression testing during future maintenance.

## 8. Reproducing the Analysis

The following commands assume a Debian-based Linux environment.
Execute them from the repository root.

### Install system dependencies

```bash
sudo apt install python3-venv graphviz
```

### Create and activate a virtual environment

```bash
python3 -m venv ../sem-env
source ../sem-env/bin/activate
```

### Install Python dependencies

```bash
python -m pip install tree-sitter==0.27.0 tree-sitter-javascript==0.25.0
```

### Execute the analysis

```bash
python docs/reverse-engineering/analyse.py
```

The command above assumes the repository root. From another directory,
pass the absolute path to the script. It resolves client/src relative to
its own location and leaves the application source untouched.

Each run replaces four files in `docs/reverse-engineering/`. Check
`git diff -- docs/reverse-engineering/` before committing regenerated files.
Graphviz versions and fonts can affect PNG rendering.

The generated files are:

- architecture.png
- architecture.dot
- DSM.csv
- imports.csv

The expected baseline result is:

```text
12 parsed modules, 32 direct internal imports
```

Results may change when analysing a different source code version.

## 9. Analysis Limitations

The analysis focuses on 12 selected core modules and their direct
static import relationships.

External libraries, styling resources, animation components and
other supporting modules outside the selected scope are excluded
from the dependency matrix. In particular, `utils/polyfills.js` supplies
runtime compatibility support. Its imports from `main` and
`PdfPreviewCanvas` remain visible in `imports.csv`, but it is outside
the 12 modules selected for the DSM and diagram.

Tree-sitter reported parsing diagnostics involving ampersands in
JSX display text. The affected locations were inspected and did
not involve the extracted import statements.

The dependency diagram represents static structural relationships.
Runtime execution sequences and data flow require additional
source code inspection and functional verification.