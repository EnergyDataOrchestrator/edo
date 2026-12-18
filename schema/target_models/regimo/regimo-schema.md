# regimo schema

![regimo schema class diagram](regimo-schema.png)

```mermaid
flowchart LR
    %% Core / Top-Level & Provenance Classes
    Project["Project<br/>(edo:Project / prov:Entity)"]
    Dataset["Dataset<br/>(dcat:Dataset)"]
    Distribution["Distribution<br/>(dcat:Distribution)"]
    Software["Software<br/>(edo:Software / prov:SoftwareAgent)"]
    Publication["Publication<br/>(edo:Publication / dcterms:BibliographicResource)"]

    %% Agents, Organisations & Funding
    Person["Person<br/>(foaf:Person)"]
    Contribution["Contribution<br/>(edo:Contribution / prov:Attribution)"]
    Organization["Organization<br/>(foaf:Organization / prov:Organization)"]
    Funder["Funder<br/>(edo:Funder)"]
    Funding["Funding<br/>(edo:Funding)"]
    Cost["Cost<br/>(edo:Cost)"]
    Host["Host<br/>(edo:Host)"]
    License["License<br/>(dcterms:LicenseDocument)"]

    %% Sensing, Samples & Data Structure
    Sensor["Sensor<br/>(sosa:Sensor)"]
    MeasuredProperty["MeasuredProperty<br/>(sosa:ObservableProperty)"]
    MeasurementSeries["MeasurementSeries<br/>(edo:MeasurementSeries / sosa:Observation)"]
    SamplingPlan["SamplingPlan<br/>(edo:SamplingPlan)"]
    PhysicalSample["PhysicalSample<br/>(edo:PhysicalSample)"]
    Column["Column<br/>(csvw:Column)"]
    Interval["Interval<br/>(time:Interval)"]

    %% Identifiers & Controlled Vocabularies
    Identifier["Identifier<br/>(edo:Identifier)"]
    VocabularyTerm["VocabularyTerm<br/>(skos:Concept)"]

    %% Project relationships
    Project -->|dmp_id| Identifier
    Project -->|has_contact| Person
    Project -->|has_contribution| Contribution
    Project -->|has_cost| Cost
    Project -->|has_dataset| Dataset
    Project -->|has_funding| Funding
    Project -->|interval| Interval

    %% Funding, Cost & Person relationships
    Funding -->|funder| Funder
    Funding -->|grant_id| Identifier
    Funder -->|identifier| Identifier
    Contribution -->|agent| Person
    Person -->|affiliated_with| Organization
    Person -->|identifier| Identifier
    Organization -->|identifier| Identifier

    %% Dataset relationships
    Dataset -->|identifier| Identifier
    Dataset -->|has_distribution| Distribution
    Dataset -->|has_column| Column
    Dataset -->|realized_as| MeasurementSeries
    Dataset -->|was_generated_by| Sensor
    Dataset -->|observes| MeasuredProperty
    Dataset -->|is_derived_from| Dataset
    Dataset -->|conforms_to| VocabularyTerm
    Dataset -->|temporal_coverage| Interval

    %% Distribution, Host & License relationships
    Distribution -->|hosted_by| Host
    Distribution -->|license| License
    Distribution -->|license_start_date| License

    %% Measurement, Sensor & Sample relationships
    MeasurementSeries -->|was_generated_by| Sensor
    MeasurementSeries -->|has_sampling_plan| SamplingPlan
    MeasurementSeries -->|interval| Interval
    SamplingPlan -->|sampling_media| MeasuredProperty
    Sensor -->|identifier| Identifier
    Sensor -->|operated_by| Organization
    Sensor -->|observes| MeasuredProperty
    MeasuredProperty -->|sampling_media| SamplingPlan
    PhysicalSample -->|identifier| Identifier
    PhysicalSample -->|has_material_type| VocabularyTerm

    %% Software & Publication relationships
    Software -->|identifier| Identifier
    Publication -->|identifier| Identifier
```