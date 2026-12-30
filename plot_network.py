#!/usr/bin/env python3
"""Draw well-spread network figures (PNG, PDF, SVG) from GraphML files.

Needs: Python 3, networkx, and Graphviz (the `sfdp` command).
Usage: python plot_network.py file1.graphml [file2.graphml ...]
"""
import subprocess, sys, textwrap
from pathlib import Path
import networkx as nx

NODE_STYLE = {"Pathway": ("#f4a259", "box"), "KO": ("#a9d1f5", "ellipse"),
              "Metabolite": ("#a8e0a0", "diamond")}
EDGE_STYLE = {"belongs_to": "#7f8c9d99", "present_in": "#2e8b3acc"}
EXTRA = ["#d7b5e8", "#f7e08b", "#f4a6b8", "#b8e0e0", "#cccccc"]

def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'

def draw(path):
    G = nx.read_graphml(path)
    styles = dict(NODE_STYLE)
    present = sorted({d.get("Type", "Unknown") for _, d in G.nodes(data=True)})
    for i, t in enumerate(t for t in present if t not in styles):
        styles[t] = (EXTRA[i % len(EXTRA)], "ellipse")

    title = f"{path.stem} ({G.number_of_nodes()} nodes, {G.number_of_edges()} edges)"
    out = ["digraph G {" if G.is_directed() else "graph G {",
           'graph [overlap=prism, overlap_scaling=-4, sep="+12", K=1.1, repulsiveforce=1.6,'
           ' splines=line, outputorder=edgesfirst, pad=0.5, start=7, fontname="Helvetica",'
           f' labelloc=t, fontsize=64, label={q(title)}];',
           'node [style=filled, fontname="Helvetica", color="#555555", margin="0.06,0.03"];',
           'edge [arrowsize=0.5, penwidth=0.8];']

    ids = {n: f"n{i}" for i, n in enumerate(G.nodes)}
    for n, d in G.nodes(data=True):
        t = d.get("Type", "Unknown")
        color, shape = styles[t]
        name = str(d.get("name", n))
        label = str(d.get("Label", name))
        size = 13
        if t == "KO":
            label = name.replace("KO_", "")
        elif t == "Pathway":
            label, size = textwrap.fill(label, 20), min(18 + G.degree(n) * 0.3, 34)
        else:
            label = textwrap.fill(label, 22)
        out.append(f'{ids[n]} [label={q(label)}, shape={shape}, fillcolor="{color}", fontsize={size}];')

    link = "->" if G.is_directed() else "--"
    for u, v, d in G.edges(data=True):
        color = EDGE_STYLE.get(d.get("Interaction"), "#99999999")
        out.append(f'{ids[u]} {link} {ids[v]} [color="{color}"];')

    words = {"Pathway": "Orange box = ", "KO": "Blue ellipse = ", "Metabolite": "Green diamond = "}
    legend = "".join(f"{words.get(t, 'Other ellipse = ')}{t}\\l" for t in present)
    legend += "Grey edge = belongs_to\\lGreen edge = present_in\\l"
    out.append(f'legend_box [shape=box, style=solid, fontsize=26, label="{legend}"];')
    out.append("}")

    dot = path.with_name(path.stem + ".dot")
    dot.write_text("\n".join(out), encoding="utf-8")
    base = str(path.with_suffix(""))
    subprocess.run(["sfdp", str(dot), "-Tpdf", "-o", base + ".pdf",
                    "-Tsvg", "-o", base + ".svg"], check=True)
    subprocess.run(["sfdp", str(dot), "-Gdpi=110", "-Tpng", "-o", base + ".png"], check=True)
    print("Done:", path.name)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python plot_network.py file1.graphml [file2.graphml ...]")
    for f in sys.argv[1:]:
        draw(Path(f))
