# Installation

MolecularDockingKit is not currently published on PyPI. Install it from a local
clone of this repository.

## 1. Create a supported Python environment

The package supports Python 3.9 through 3.12. A Python 3.12 environment is
recommended for development.

```bash
git clone https://github.com/kumaranu/MolecularDockingKit.git
cd MolecularDockingKit
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

## 2. Install the package

For normal use:

```bash
python -m pip install -e .
```

For development, tests, linting, and type checks:

```bash
python -m pip install -e '.[dev]'
```

For documentation:

```bash
python -m pip install -e '.[docs]'
```

For reproducible PyMOL images:

```bash
python -m pip install -e '.[visualization]'
```

You can combine extras when needed:

```bash
python -m pip install -e '.[dev,docs,visualization]'
```

## 3. Install external executables

The Python package does not install rDock or Open Babel. Those programs must
be available on `PATH`:

- `babel` for PDB-to-MOL2 conversion
- `rbcavity` for cavity generation
- `rbdock` for docking

Install these with the package manager or scientific environment appropriate
for your operating system. Confirm availability with:

```bash
command -v babel
command -v rbcavity
command -v rbdock
```

## 4. Verify the installation

```bash
python -c "import MolecularDockingKit; print('MolecularDockingKit import passed')"
molecular-docking-kit --help
pytest -q
```

The CLI requires rDock parameter files (`prm-template.prm` and `dock.prm`) that
are not bundled with the repository.
