The TERN ontology is a standard way to describe and share ecological survey data: what was studied, how, by whom, and what was found.
The thing being studied, such as a tree, is a `FeatureOfInterest`.
Fieldwork is organised as a `Survey`, and a survey that visits a `Site` is a `SiteVisit`.
During a survey, a `Sampling` creates one or more samples that stand for the feature.
A `Sample` can be something physical (a `MaterialSample`), a path to work along (a `Transect`) or the site itself.
An `Observation` works out the value of one `ObservableProperty` of the feature or its sample, such as the tree’s height.
Observations that have something in common, such as the same time, can be grouped in an `ObservationCollection`.
An `Intervention` is a human activity that can change the feature, such as a controlled burn.
Samplings, observations and interventions each follow a `Procedure`, a `Method` describes the steps in detail, and an `Association` can record who was responsible.
Samplings are made by a `Sampler` and observations by a `Sensor`, which can be a device, software or even a person.
Both are kinds of `System`.
A system can sit on a `Platform`, such as a flux tower or a satellite, a `Deployment` records when and where it is in use, and a `Calibration` keeps it accurate.
The outcome of a sampling or an observation is a `Result`.
For a sampling, that is the sample; for an observation, it is recorded as a `Value`, such as a number, a date or a taxon.
Extra details about most of these can be added as an `Attribute`.
Every survey, sampling, observation, intervention and result belongs to one `RDFDataset`, a set of data from one provider.
