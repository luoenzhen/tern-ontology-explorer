# TERN ontology explorer

An interactive map of the main classes in the [TERN ontology](https://github.com/ternaustralia/ontology_tern), the model for Australian ecological data.

Open `index.html` in a browser. There is nothing to install.

- Click any of the 38 classes to open a pop-up with its links, properties and cardinalities.
- Show only the classes in one of TERN's 17 source diagrams.
- Search by class or property name.
- Step through an invented field visit.
- Copy a Turtle starter for a class. The starters are not validated against the SHACL shapes.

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

Where the diagrams and the SHACL shapes differ, the page follows the shapes. Two value types on `Procedure` (`hasMethod` and `vocabulary`) come from the diagrams.
