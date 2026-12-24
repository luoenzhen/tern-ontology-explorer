# TERN ontology explorer

An interactive map of 38 classes from the [TERN ontology](https://github.com/ternaustralia/ontology_tern), a model for ecological survey data.

Open `index.html` in a browser. There is nothing to install.

- Click any of the 38 classes to open its links, properties and cardinalities in a pane beside the map, or below it on small screens.
- Choose one of TERN's 17 source diagrams to fade the classes it leaves out. The links still come from TERN's current rules.
- Search by class or property name.
- A link from a class to itself shows as a small loop.

## Rebuild

After editing `src/page.src.html` or `src/diagrams.json`:

```
python3 src/build.py
```

To refresh the data, put `tern.ttl` and `tern.shapes.ttl` from the ontology's `docs` folder in a folder called `tern`, then:

```
pip install rdflib
python3 src/extract.py tern
python3 src/build.py
```

If TERN has released a new version, also change the version and date in the footer of `src/page.src.html` and the version below, then build again.

## Source and credit

Class and property definitions come from version 0.9.0 of the TERN ontology by TERN Australia, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Markup was removed from the text. This is an independent page, not an official TERN product.

Properties, counts, rules and links follow the SHACL shapes. Choosing a diagram limits the map to the classes it draws, and a note lists where its links differ from the shapes. There is one exception to the shapes: `hasMethod` and `rdf:value` on `Procedure` link to `Method` because TERN's descriptions say so, although the shapes only ask for an IRI.

A class also has to meet its parents' rules, so with "Include inherited" on, each count is the strictest one that applies.

`src/diagrams.json` lists the classes and links in each diagram. The links were worked out from the shapes at TERN commit `453e009`, the one that added the last diagram, and checked by eye against the images. `extract.py` does not update this file, so check it by hand if TERN changes a diagram.

The map has 38 classes. It leaves out the classes that no diagram draws (the page footer lists them), classes from other ontologies such as `skos:Concept`, properties that TERN defines but its main shapes file does not use, and TERN's separate EcoPlots and DCAT shapes. The layout of the map is this page's own and has no meaning in the ontology.
