# TERN ontology explorer

An interactive map of the classes in the [TERN ontology](https://github.com/ternaustralia/ontology_tern), a model for ecological survey data.

**Open it here: https://luoenzhen.github.io/tern-ontology-explorer/**

There is nothing to install. You can also open `index.html` from a copy of this repository in a browser.

- Click any class to open its links, properties and cardinalities in a pane beside the map, or over part of it on small screens.
- Choose a class diagram, such as Site-Transect, to show the classes it is named after, the classes linked to them, and the links between them all.
- Shaded boxes are the top classes: other classes are kinds of them, and `tern.ttl` gives them no parent on the map.
- A chosen class also shows the links it inherits from its parent classes, with their names in italics. For example, `Sample` gets `hasSite` from `FeatureOfInterest`.
- Class names and TERN's own links in the descriptions are clickable.
- Search by class or property name.
- Below the map, one list shows the properties that TERN defines without saying which class uses them, and other sections show what the prefixes stand for and what TERN says about the ontology itself.
- A link from a class to itself shows as a small loop.
- **Summary**, in the menu at the top, explains in one paragraph how the main classes fit together. Click a class name in it to see that class in the pane. To link straight to it, add `#summary` to the address. For a class, add its name, such as `#Site`.
- Printing, or saving as a PDF, gives the summary on its own, or the map and then the details of the chosen class.

## On a phone, and as an app

On a phone the page shows one thing at a time, chosen with the bar at the bottom:

- **Classes:** the top classes with their direct kinds, then the other classes that have kinds, then the rest. Tap one to see what it means and what it links to. Tap a property for its description. Other properties, notes and rules are folded away below.
- **Map:** the same map, with only the chosen class's links.
- **Summary:** one paragraph on how the main classes fit together. Tap a class name to open that class.
- **About:** how to read the map, the properties without a class, the prefixes and the sources.

On a tablet the details slide over part of the screen, so the map stays in view.

The page is also an installable app that works offline once you have opened it:

- **iPhone or iPad:** in Safari, tap Share, then Add to Home Screen.
- **Android:** in Chrome, open the menu, then tap Add to Home screen or Install app.
- **Computer:** in Chrome or Edge, use the install button in the address bar.

It needs `manifest.webmanifest`, `sw.js`, `icons` and `fonts` beside `index.html`. When you are online, it loads the latest version of the page. The fonts are Overpass and Overpass Mono, under the SIL Open Font License in `fonts/LICENSE`.

## Rebuild

After editing `src/page.src.html` or `src/summary.md`:

```
python3 src/build.py
```

To get TERN's latest files and rebuild the page if anything in them has changed:

```
pip install rdflib
python3 src/update.py
```

This prints what changed, and `src/check.py` then makes sure that the page says what TERN's files say. The version, date, class count, links and diagrams all update by themselves. A new class goes in an extra row at the bottom of the map until you give it a position in `P` in `src/page.src.html`.

The summary isn't TERN's own text. It is written by hand in `src/summary.md`, with class names between backticks, so it doesn't update by itself. `src/check.py` makes sure that TERN has every class it names, and when one of those classes changes, `src/update.py` tells you to read the summary again.

## Daily check

A GitHub Action, `.github/workflows/check-tern.yml`, runs this once a day. GitHub often starts it a few hours after the planned time. If TERN's classes, properties or rules have changed, it puts the rebuilt page on the branch `tern-update` and opens an issue that lists the changes. The issue also points out any kind of statement that TERN's files didn't have before, since the page may not show it yet, and says whether every fact in TERN's files is on the rebuilt page. If the published page itself is ever wrong, the run fails, and GitHub emails you about that unless you have turned such emails off. It never changes `main`: merge the branch to publish the update. You can also start the check by hand from the repository's Actions tab.

GitHub turns off scheduled actions in a public repository after 60 days without activity. If that happens, turn the check back on from the Actions tab.

## Source and credit

Class and property definitions come from the TERN ontology by TERN Australia, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Formatting marks were removed from the text; TERN's links are kept. This is an independent page, not an official TERN product.

TERN's ontology file, `tern.ttl`, comes first. TERN's SHACL shapes, `tern.shapes.ttl`, are validation rules, and only fill in what the ontology leaves out:

- **From `tern.ttl`:** every class and property it defines, with definitions, statuses, parent classes, notes and examples, the kind of property where it says, the class a property belongs to where the file gives a domain, and what it links to where the file gives a range.
- **From the shapes:** which class uses which property (`tern.ttl` only says so for a few), how many, and the kind of value where `tern.ttl` gives no range. TERN moved this out of the ontology file and into the shapes in March 2025. Wording from the shapes is marked "Shape".

Where the two differ, the page follows `tern.ttl` and shows what the shape asks for beside it. For example, `tern.ttl` says `hasSite` links to `Site`, and the shapes also accept `Transect`.

On `Procedure`, `rdf:value` and `tern:hasMethod` link to `Method` because the shapes' descriptions say so, although their rules only ask for an IRI.

An arrow on the map means that TERN's files name both classes. Some properties ask for a class from another ontology that has a kind on the map: `hasSystemProperty` asks for an `ssn-system:SystemProperty`, and `MeasurementRange` is one. The pane says so, but the map draws no arrow.

The class diagrams have the names of TERN's own [diagram files](https://github.com/ternaustralia/ontology_tern/tree/master/docs/diagrams). Only the names come from those files, which are older. What the diagrams show is worked out from the two files above.

A class also has to meet its parents' rules, so with "Include inherited" on, each count is the strictest one that applies.

Left out: classes from other ontologies such as `skos:Concept`, and TERN's separate EcoPlots and DCAT shapes. For those two files, the page only says which classes they have rules for. Also left out are the contact details of TERN's staff, and the error messages in the shapes, which repeat the rules. The layout of the map is this page's own and has no meaning in the ontology.
