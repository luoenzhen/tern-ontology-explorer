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

To get TERN's latest files and rebuild the page if anything in them has changed:

```
pip install rdflib
python3 src/update.py
```

This prints what changed. The version, date, class count, links and diagrams all update by themselves. A new class goes in an extra row at the bottom of the map until you give it a position in `P` in `src/page.src.html`.

## Daily check

A GitHub Action, `.github/workflows/check-tern.yml`, runs the same check once a day. If TERN's classes, properties or rules have changed, it puts the rebuilt page on the branch `tern-update` and opens an issue that lists the changes. It never changes `main`: merge the branch to publish the update. You can also start the check by hand from the repository's Actions tab.

GitHub turns off scheduled actions in a public repository after 60 days without activity. If that happens, turn the check back on from the Actions tab.

## Source and credit

Class and property definitions come from the TERN ontology by TERN Australia, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Markup was removed from the text. This is an independent page, not an official TERN product.

The class diagrams have the names of TERN's own [diagram files](https://github.com/ternaustralia/ontology_tern/tree/master/docs/diagrams). Only the names come from those files, which are older than the shapes. What the diagrams show is worked out from TERN's data:

- **Classes:** every class that a shape in `tern.shapes.ttl` applies to.
- **Links, properties, counts, rules and class definitions:** from the same shapes.
- **What the shapes leave out:** parent classes, notes, examples and most class statuses come from `tern.ttl`. Where the two files differ, the shapes win, and the wording from `tern.ttl` is marked "In general".

There is one exception: `hasMethod` and `rdf:value` on `Procedure` link to `Method` because TERN's descriptions say so, although the shapes only ask for an IRI.

The shapes also give each property a readable name and state each rule in words. The page shows those words only where they add a limit that the rule itself leaves out.

A class also has to meet its parents' rules, so with "Include inherited" on, each count is the strictest one that applies.

The page footer lists what is left out: classes that no shape applies to, classes from other ontologies such as `skos:Concept`, properties that `tern.shapes.ttl` does not use, and TERN's separate EcoPlots and DCAT shapes. The layout of the map is this page's own and has no meaning in the ontology.
