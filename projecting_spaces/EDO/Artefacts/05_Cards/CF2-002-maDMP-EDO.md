---
id: Create an internal data model [[maDMP-lightmodel]] for a project based on [[maDMP]]
type: user-story
epic: "[[CF2]]"
status: backlog
priority: high
assignee: "@me"
created: 2026-06-10
due: 12.02.2027
tags:
  - priority/victory
---

## Business Context
> **As a** User role
> **I want to** create a LinkML from a schema definition (json-schema)
> **So that** The schema is usable as a model for visualisation and translation.

---

## Acceptance Criteria
- [ ] **Scenario:** A new version of a relevant schema is released
	- **Given:** An new version of a relevant schema
	- **When:** The version is to be used
	- **Then:** The system should seamlessly issue a new LinkML

---

## Technical Context & Resources
### Core Transformations

- **OneOf Normalization**: Simplifies complex `OneOf` unions into standard array types, ensuring a deterministic `multivalued: true` translation in the resulting LinkML model.
    
- **Definition Registry (`$defs`) Cleanup**: The script performs a deep-traversal discovery, ensuring that all entities—regardless of their nesting depth—are registered as top-level definitions in `$defs`. This creates a flat, clean registry for the generator.
    
- **Reification of Array Containers**: The script identifies _wrapper_ structures (like Costs or Datasets) that are defined as raw arrays in the original schema. It transforms these into explicit object classes with an items property.
    
    - **Result**: This forces the LinkML generator to treat these containers as formal Classes rather than primitive types, enabling the generation of explicit composition relationships (e.g., `Costs *--> Cost`).
## Activity Log / Notes
- *2026-06-10:* Definition.
- *2026-06-17:* The introduction of **LinkML** acts as a "decoupling layer" that actually makes your choice between Jena and Neo4j less about the database's native language and more about your **execution strategy**.
- *2026-06-17*: An Ontology describing a project in maDMP is the following:
```turtle
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix schema: <https://schema.org/> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix : <http://example.org/research-project-ontology/> .

<http://example.org/research-project-ontology> a owl:Ontology .

# Base Classes
schema:Organization a owl:Class .

schema:ResearchOrganization a owl:Class ;
    rdfs:subClassOf schema:Organization .

schema:Project a owl:Class ;
    rdfs:subClassOf schema:Organization .

schema:Grant a owl:Class ;
    rdfs:label "Grant" .

# Properties
schema:funding a owl:ObjectProperty ;
    rdfs:domain schema:Project ;
    rdfs:range schema:Grant .

dct:identifier a owl:DatatypeProperty ;
    rdfs:domain schema:Grant ;
    rdfs:range <http://www.w3.org/2001/XMLSchema#string> .
```

## General Remarks
Because LinkML is designed to be "storage-agnostic," it does not force you into one camp. Instead, it allows you to define your data model once in YAML and then "compile" it into the format that best suits your target database.

### How LinkML Influences the Decision

1. **The "Single Source of Truth":** Regardless of whether you pick Jena or Neo4j, LinkML becomes your central schema definition. You no longer need to worry about "Jena-specific" or "Neo4j-specific" modelling. You define your `Project`, `Dataset`, and `Software` in LinkML, and the LinkML generators do the heavy lifting for the database-specific requirements.
    
2. **Jena (RDF/SPARQL) Path:** If you use Jena, you leverage LinkML's `gen-owl` or `gen-shacl` tools. LinkML essentially "speaks" RDF natively, making this the most semantically "pure" path. The translation from your schema to RDF is direct, and your validation happens via SHACL.
    
3. **Neo4j (LPG) Path:** If you use Neo4j, you use LinkML as a **mapping layer**. You can use `linkml-store` or custom Python scripts to translate your LinkML-validated objects into the Labeled Property Graph (LPG) nodes and edges. While Neo4j doesn't "speak" LinkML natively, the LinkML schema serves as your data dictionary, which you can enforce before or during the load process.
    

### Does it make Neo4j more attractive?

**Yes.** LinkML actually lowers the barrier to entry for Neo4j. One of the main criticisms of using Neo4j for scientific data is the lack of "schema governance"—anyone can add any property to any node at any time. LinkML solves this by providing the external validation and schema standardisation that Neo4j lacks natively.

### Recommended Architecture (The "Best of Both Worlds")

Given your role at KIT and your interest in didactics, this is a modern, robust architecture:

- **Model Layer (LinkML):** Define your RDA maDMP mappings and RDMO domain paths in one central YAML file. Use this for documentation, student teaching, and as the "master" schema.
    
- **Storage/Query Layer (Neo4j):** Use Neo4j as your primary database. It provides the performance and ease of use you need for your software tools (RegiMO/EDO).
    
- **Validation/Bridge Layer:** Use LinkML in your Java/Python backend as an **ORM (Object-Relational Mapper)**.
    
    - Your service receives JSON.
        
    - You use the LinkML Python library to validate the incoming JSON against your schema.
        
    - Once validated, your service pushes that data into Neo4j.
        
- **Semantic Interoperability (RDF/Jena):** When you need to publish your DMP to a repository or a portal that expects RDF, you don't use Jena for storage. Instead, you use LinkML to export your Neo4j graph as JSON-LD or RDF.
    

### Summary Verdict

LinkML makes **Neo4j** a much stronger contender for your stack because it mitigates the "semantic weakness" of property graphs. You get the developer-friendly, high-performance nature of Neo4j, while keeping your data strictly compliant with FAIR principles and the RDA maDMP standard via your LinkML schema.

Does this "LinkML-as-gatekeeper" approach feel like it aligns with how you want to manage the data pipeline for the Energy Data Orchestrator?

## Activity Log / Notes
- *2026-12-19 — Status reconciliation:* the maDMP target model and its generation pipeline exist (`schema/target_models/madmp/`: `maDMP-model-1.2.yaml`, `madmp-edo.yaml` canonical subset, `Translation-Bindings/maDMP-pre-process.py`; pipeline documented in `projecting_spaces/EDO/Artefacts/03_Methods/maDMP-LinkML-Pipeline.md`). The AC scenario (a newly released schema version automatically issues a new LinkML) is not yet exercised as a repeatable/release-triggered step, so status remains `backlog`.
