# TERN ontology explorer

An interactive map of the 44 classes that have a SHACL shape in the [TERN ontology](https://github.com/ternaustralia/ontology_tern), a model for ecological survey data.

Open `index.html` in a browser. There is nothing to install.

- Click any class to open its links, properties and cardinalities in a pane beside the map, or below it on small screens.
- Choose a class diagram, such as Site-Transect, to show the classes it is named after, the classes linked to them, and the links between them all.
- Search by class or property name.
- A link from a class to itself shows as a small loop.

## Rebuild

After editing `src/page.src.html`:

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

The class diagrams have the names of TERN's own [diagram files](https://github.com/ternaustralia/ontology_tern/tree/master/docs/diagrams). Only the names come from those files, which are older than the shapes. What the diagrams show is worked out from TERN's data:

- **Classes:** every class that a shape in `tern.shapes.ttl` applies to.
- **Links, properties, counts and rules:** from the same shapes.
- **Parent classes and definitions:** from `tern.ttl`.

There is one exception: `hasMethod` and `rdf:value` on `Procedure` link to `Method` because TERN's descriptions say so, although the shapes only ask for an IRI.

A class also has to meet its parents' rules, so with "Include inherited" on, each count is the strictest one that applies.

The page footer lists what is left out: classes that no shape applies to, classes from other ontologies such as `skos:Concept`, properties that `tern.shapes.ttl` does not use, and TERN's separate EcoPlots and DCAT shapes. The layout of the map is this page's own and has no meaning in the ontology. If a refresh adds a class, give it a position in `P` in `src/page.src.html`.
