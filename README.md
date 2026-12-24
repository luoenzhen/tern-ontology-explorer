# TERN ontology explorer

An interactive map of 38 classes from the [TERN ontology](https://github.com/ternaustralia/ontology_tern), a model for ecological survey data.

Open `index.html` in a browser. There is nothing to install.

- Click any of the 38 classes to open a pop-up with its links, properties and cardinalities.
- Show only the classes in one of TERN's 17 source diagrams.
- Search by class or property name.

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

## Source and credit

Class and property definitions come from version 0.9.0 of the TERN ontology by TERN Australia, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Markup was removed from the text. This is an independent page, not an official TERN product.

Where the diagrams and the SHACL shapes differ, the page follows the shapes. There is one exception: `hasMethod` on `Procedure` links to `Method` because TERN's description says so, although the shape only asks for an IRI.

Which classes appear in each diagram was read from the diagram images by hand. The layout of the map is this page's own and has no meaning in the ontology.
