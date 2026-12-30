# Functional network plotting

`plot_network.py` draws KO, pathway and metabolite networks from GraphML files
and saves each as PNG, PDF and SVG.

## Setup

```bash
micromamba env create -f environment.yml
micromamba activate netplot
```

## Usage

```bash
python plot_network.py file1.graphml file2.graphml
```

Outputs are written next to each input file and overwrite files of the same name.
A `.dot` layout file is also created.

## Input fields

- Nodes: `Type` (KO, Pathway, Metabolite), `name`, `Label`
- Edges: `Interaction` (`belongs_to`, `present_in`)
