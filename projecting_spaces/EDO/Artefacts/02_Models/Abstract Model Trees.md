# Abstract Model Trees for EDO User Interface

*Generated: 2026-08-12*

This document defines the Abstract Model Trees for Model-Driven User Interface Development (MDUID) in EDO. The models describe the user interface structure required to realize user cases derived from the Core Functions (CF1-CF4), organized by FAIR Data Lifecycle phases and constrained by user roles.

---

## The EDO Model Landscape (MDUID planning basis)

![EDO model landscape](edo-models-overview.svg)

The picture (`edo-models-overview.svg`, drawn in the style of the EDO
architecture overview `stimage.jpeg` at the repo root) shows **where the
models live and how they feed the UI**. It is the shared map for planning the
next MDUID iteration; this document is its UI-models block.

### Reading the picture

| Block | Models | Contribution to MDUID |
|---|---|---|
| **Bounded Contexts & Ubiquitous Language** | [[Context Map]], [[DDD]] | Supplies the *names* — labels, menu entries, task wording in the UI come from the ubiquitous language, not from engineering terms. |
| **Schema Models** (`schema/`) | source (`pigeon` + variants), pivot (`rdmo`), targets (`maDMP`, `regimo` interlingua) | LinkML slots become **form fields**; class relationships become **steppers/wizards**; enumerations become **selects**. The schemas are the *data* contracts of every screen. |
| **Transformation Models** (`schema/transformations/`) | linkml-map specs, Pattern Catalogue, generic engines | The UI that edits mappings (`rdmo-steward transformations`, `PreviewTransformationScreen`) is itself model-driven: specs are data, patterns are offered choices. |
| **Communication Model** | message contract, pub/sub registry, bus topics | Screens are **subscribers** (live updates) and **publishers** (user actions) — the same model as services; no special UI data path. |
| **Projection & Persistence** (`core/sync`) | JSON-LD + graph index | Read models for catalog/browse screens; queries over regimo.ttl. |
| **UI Models — MDUID** (this document) | task models, AUI trees, RBAC matrix, FAIR phases | The abstraction chain (Cameleon): Task → AUI → CUI → FUI — seeded by the eight AUI trees below. |
| **Human Socket & UI Runtimes** | vue-frontend, steward TUIs, madmp-exporter, regimo.ttl view | The FUI targets — each abstraction level must be plannable *per runtime*. |

### What the picture means for the next MDUID iteration

1. **Task models first.** Each AUI model below needs an explicit task model
   traceable to a CF card (CF1–CF4) — the left box of the chain is the
   current gap.
2. **Bind AUI to schemas.** The AUI trees reference abstract widgets; the
   next step is binding them to concrete LinkML slots
   (`schema/source_models`, `schema/rdmo_model`, `schema/target_models`) so
   forms are *generated*, not hand-written.
3. **Bind AUI to the communication model.** Navigation and live sections
   subscribe to bus topics (`edo.*`); the pub/sub registry decides which
   screen sees which event.
4. **RBAC stays in the model.** The role matrix below is the single source
   for visibility/disabled logic in both vue-frontend and the TUIs.
5. **One chain, many runtimes.** Task/AUI levels are runtime-agnostic; only
   CUI/FUI differ per platform (web vs. Textual TUI). Plan accordingly.

### Mermaid equivalent (for quick edits)

```mermaid
graph TD
    BC["Bounded Contexts &amp; Ubiquitous Language<br/>(Context Map · DDD)"] --> F["UI Models — MDUID<br/>(task models · AUI trees · RBAC · FAIR)"]
    E["Schema Models<br/>source pigeon → pivot rdmo → targets maDMP · regimo"] -->|slots → forms| F
    B["Transformation Models<br/>(linkml-map specs · patterns · engines)"] -->|target models| C["Communication Model<br/>(message contract · pub/sub registry · bus)"]
    E -->|schemas| B
    C -->|projections| G["Projection &amp; Persistence<br/>(JSON-LD · graph index)"]
    C -->|events / RPC| D["Human Socket &amp; UI Runtimes<br/>(vue-frontend · steward TUIs · exporter)"]
    F -->|abstract models| I["MDUID chain (Cameleon)<br/>Task → AUI → CUI → FUI"]
    I -.->|rendered| D
```

---

## Modeling Approach

### Model-Driven User Interface Development (MDUID)

Following the Cameleon Reference Framework, EDO UIs are modeled at multiple abstraction levels:

```
┌────────────────────────────────────────────────────────────┐
│              MDUID ABSTRACTION LEVELS                      │
│                                                            │
│   Task Model → Abstract UI → Concrete UI → Final UI        │
│       ↓             ↓            ↓             ↓           │
│      WHAT       STRUCTURE      LOOK         RENDERED       │
│      TO DO      & FLOW         & FEEL       INTERFACE      │
└────────────────────────────────────────────────────────────┘
```

This document focuses on **Abstract UI Models** (AUI), which define:
- Interface structure independent of platform (web, mobile, desktop)
- Navigation flows between tasks
- Information presentation patterns
- Interaction primitives

### Integration with Other Models

| Source Document           | Contribution to Abstract Model Trees     |
| ------------------------- | ---------------------------------------- |
| [[core_functions_resume]] | Functional requirements per CF1-CF4      |
| [[edo_roles]]             | Access control per role                  |
| [[fair_data_lifecycle]]   | Workflow structure and phase transitions |

---

## Role-Based Access Control Matrix

Here is the Markdown table converted from your text:

| **Model**                    | **FAIR Phase**   | **Core Functions** | **Primary Roles**                           |
| ---------------------------- | ---------------- | ------------------ | ------------------------------------------- |
| **1. BrowseCatalog**         | SHARE/REUSE      | CF1, CF2, CF4      | guest_viewer, research_fellow, data_steward |
| **2. ViewDatasetDetail**     | REUSE            | CF1, CF2, CF4      | all roles (read-only for guests)            |
| **3. CreateMetadataWizard**  | PLAN/COLLECT     | CF1, CF2, CF3      | research_fellow, data_steward               |
| **4. EditMetadata**          | PROCESS/PRESERVE | CF1–CF4            | research_fellow, data_steward               |
| **5. ReviewDashboard**       | PRESERVE         | CF2–CF4            | data_steward                                |
| **6. ReviewDetail**          | PRESERVE         | CF2–CF4            | data_steward                                |
| **7. PlatformConfiguration** | SHARE            | CF2, CF4           | admin, data_steward (limited)               |
| **8. SystemAdministration**  | Infrastructure   | CF1, CF2, CF4      | admin                                       |

Access to Abstract UI Components is determined by user roles:

| AUI Component      | guest_viewer | research_fellow | data_steward | admin |
| ------------------ | ------------ | --------------- | ------------ | ----- |
| BrowseCatalog      | ✅            | ✅               | ✅            | ✅     |
| SearchDatasets     | ✅            | ✅               | ✅            | ✅     |
| CreateMetadata     | ❌            | ✅               | ✅            | ❌     |
| EditOwnMetadata    | ❌            | ✅               | ✅            | ❌     |
| ReviewMetadata     | ❌            | ❌               | ✅            | ❌     |
| ConfigurePlatforms | ❌            | ❌               | ⚠️ Select    | ✅     |
| ManagePlugins      | ❌            | ❌               | ❌            | ✅     |
| SystemConfig       | ❌            | ❌               | ❌            | ✅     |
| UserManagement     | ❌            | ❌               | ❌            | ✅     |

*⚠️ = Limited capability (selection only, no configuration)*

---

## Abstract Model Tree 1: Catalog Browsing (FAIR Phase: SHARE/REUSE)

**Supported Core Functions:** CF1, CF2, CF4  
**Primary Roles:** `guest_viewer`, `research_fellow`, `data_steward`

```
AbstractUI: BrowseCatalog
├── NavigationBar
│   ├── Logo [link: Home]
│   ├── SearchBox [action: SearchDatasets]
│   ├── BrowseMenu
│   │   ├── ByDomain
│   │   ├── ByInstitution
│   │   ├── ByAuthor
│   │   └── RecentlyPublished
│   └── AuthMenu
│       ├── Login [roles: research_fellow, data_steward, admin]
│       └── UserProfile [roles: authenticated]
│
├── MainContent
│   ├── FilterPanel
│   │   ├── DomainFilter [multi-select]
│   │   ├── DateRangeFilter [start, end]
│   │   ├── LicenseFilter [checkboxes]
│   │   └── AccessTypeFilter [open, embargoed, restricted]
│   │
│   ├── ResultsGrid
│   │   └── DatasetCard [repeater]
│   │       ├── Title [link: ViewDatasetDetail]
│   │       ├── Authors [list with ORCiD badges]
│   │       ├── Institution [ROR badge]
│   │       ├── PublicationDate
│   │       ├── DOI [link: resolver]
│   │       ├── License [badge]
│   │       └── ReuseCount [metric]
│   │
│   └── Pagination
│       ├── PageSizeSelector [10, 25, 50, 100]
│       └── PageNavigator [prev, next, jump]
│
└── Footer
    ├── AboutLink
    ├── API docsLink
    └── ContactLink
```

**Model Bindings (EDO landscape):**
- Reads: published records from the **regimo interlingua** (`schema/target_models/regimo`, rendered as `regimo.ttl`) via the graph store.
- Filter facets (domain, license, access type) are derived from regimo classes and slots — never from a platform-specific schema.
- Every displayed dataset is the end point of one transformation chain: source questionary → RDMO pivot → maDMP → regimo.

**Role Constraints:**
- `guest_viewer`: Full access to BrowseCatalog
- All authenticated roles: Additional personalized features (saved searches, alerts)

---

## Abstract Model Tree 2: Dataset Detail View (FAIR Phase: REUSE)

**Supported Core Functions:** CF1, CF2, CF4  
**Primary Roles:** `guest_viewer`, `research_fellow`, `data_steward`

```
AbstractUI: ViewDatasetDetail
├── BreadcrumbNav
│   └── Path: Home > Domain > Dataset Title
│
├── HeaderSection
│   ├── Title [h1]
│   ├── DOI [with copy button]
│   ├── BadgeCluster [domain, license, access-type]
│   └── ActionToolbar [role-dependent]
│       ├── CiteButton [all roles]
│       ├── ExportButton [all roles] → ExportFormatModal
│       ├── EditButton [roles: research_fellow (own), data_steward]
│       └── FlagButton [all roles] → ReportIssueModal
│
├── TabbedContent
│   ├── Tab: Overview
│   │   ├── Description [rich text]
│   │   ├── Keywords [linked tags]
│   │   ├── FundingInformation [grant IDs]
│   │   └── RelatedPublications [list with DOIs]
│   │
│   ├── Tab: Metadata
│   │   ├── SchemaInfo [name, version]
│   │   ├── MetadataTable [key-value pairs]
│   │   │   ├── Creator [ORCiD-linked]
│   │   │   ├── Contributor [list]
│   │   │   ├── Publisher
│   │   │   ├── PublicationYear
│   │   │   ├── Subject [controlled vocabulary]
│   │   │   ├── Instrument [PIDINST-linked]
│   │   │   └── CustomFields [schema-dependent]
│   │   └── ProvenanceGraph [visual]
│   │
│   ├── Tab: Files
│   │   ├── FileList [repeater]
│   │   │   ├── FileName [download link if accessible]
│   │   │   ├── FileType [icon + MIME]
│   │   │   ├── FileSize [human-readable]
│   │   │   └── Checksum [algorithm:value]
│   │   └── DownloadOptions
│   │       ├── DownloadAll [if accessible]
│   │       └── RequestAccess [if restricted] → AccessRequestModal
│   │
│   ├── Tab: Usage
│   │   ├── CitationRecommendation [multiple formats]
│   │   ├── MetricsDashboard
│   │   │   ├── ViewCount
│   │   │   ├── DownloadCount
│   │   │   └── CitationCount
│   │   └── ReuseExamples [list of citing works]
│   │
│   └── Tab: Similar Datasets [CF4 interactive search]
│       ├── SimilarityCriteria [selectable]
│       │   ├── SameAuthor
│       │   ├── SameDomain
│       │   ├── SameInstrument
│       │   └── SemanticSimilarity
│       │
│       └── SimilarResults [repeater of DatasetCard]
│           └── [link: ViewDatasetDetail] (recursive)
│
└── Sidebar
    ├── AuthorProfileCard
    │   ├── Name
    │   ├── ORCiD [link]
    │   ├── Institution [ROR link]
    │   └── OtherDatasets [count + link]
    │
    └── ShareWidget
        ├── SocialShareButtons
        └── EmbedCodeGenerator
```

**Model Bindings (EDO landscape):**
- Reads: a single regimo record; the metadata table is rendered from regimo slots.
- Provenance tab: the transformation chain that produced the record (source model → `schema/rdmo_model` pivot → maDMP → regimo) plus the event stream from `regimo_core` sync (skolemization included).
- Files tab: checksums and access conditions come from the repository layer referenced by regimo, not modeled here.

**Role Constraints:**
- `guest_viewer`: Read-only access; DownloadFiles only if open access
- `research_fellow`: Full access + EditButton for own datasets
- `data_steward`: Full access + EditButton for all datasets (review mode)

---

## Abstract Model Tree 3: Metadata Creation Wizard (FAIR Phase: PLAN/COLLECT)

**Supported Core Functions:** CF1, CF2, CF3  
**Primary Roles:** `research_fellow`, `data_steward`

```
AbstractUI: CreateMetadataWizard
├── WizardHeader
│   ├── Title: "Create New Dataset Metadata"
│   ├── ProgressIndicator [steps 1-6]
│   └── SaveDraftButton [all steps]
│
├── Step1: SelectTemplate
│   ├── TemplateGallery [grid]
│   │   └── TemplateCard [repeater]
│   │       ├── SchemaName [e.g., DataCite, DCAT, domain-specific]
│   │       ├── DomainBadge
│   │       ├── FieldCount
│   │       └── SelectButton [action: load template]
│   │
│   └── CustomSchemaOption [upload JSON schema]
│
├── Step2: BasicInformation [CF3 - context-aware UI]
│   ├── FormGroup: Identification
│   │   ├── Title [text, required]
│   │   ├── AlternateIdentifier [repeating group]
│   │   └── DOI [auto-generate option]
│   │
│   ├── FormGroup: Creators [CF1 - ORCiD integration]
│   │   └── CreatorRepeater
│   │       ├── Name [text]
│   │       ├── ORCiDLookup [search widget] → ORCiDSearchModal
│   │       ├── Affiliation [ROR lookup] → RORSearchModal
│   │       └── NameType [person | organization]
│   │
│   └── FormGroup: Descriptions
│       ├── Abstract [textarea, min 50 chars]
│       └── AdditionalDescriptions [repeating, type-selector]
│
├── Step3: ScientificContext [CF1, CF3 - recommendations]
│   ├── FormGroup: DomainClassification
│   │   ├── DisciplinePicker [hierarchical tree]
│   │   └── SubjectKeywords [tag input with vocabulary suggestions]
│   │
│   ├── FormGroup: ProjectContext
│   │   ├── GrantInformation [funder lookup]
│   │   ├── ProjectTitle [text]
│   │   └── ProjectWebsite [URL]
│   │
│   ├── FormGroup: Methodology
│   │   ├── InstrumentSelection [PIDINST lookup] → InstrumentSearchModal
│   │   ├── MethodDescription [textarea]
│   │   └── StandardOperatingProcedure [file upload or URL]
│   │
│   └── RecommendationPanel [CF3 - from iKG]
│       ├── SuggestedVocabularies [click-to-apply]
│       ├── SimilarDatasets [for reference]
│       └── MissingContextAlerts [validation-driven]
│
├── Step4: TechnicalMetadata [CF1 - ELN/SMS integration]
│   ├── DataSourceSelector
│   │   ├── ManualEntry [default]
│   │   ├── ImportFromELN [button] → ELNConnectionModal
│   │   ├── ImportFrommaDMP [button] → DMPImportModal
│   │   └── ImportFromSMS [button] → SMSConnectionModal
│   │
│   ├── FormGroup: DataCharacteristics
│   │   ├── DataTypes [checkboxes: numerical, textual, images, etc.]
│   │   ├── DataVolume [size + unit]
│   │   ├── FileFormats [list with version]
│   │   └── TemporalCoverage [start, end]
│   │
│   └── FormGroup: SpatialCoverage
│       ├── GeoLocationPicker [map widget]
│       ├── PlaceName [geonames lookup]
│       └── Coordinates [lat/lon input]
│
├── Step5: AccessAndReuse [CF2 - transformation prep]
│   ├── FormGroup: AccessConditions
│   │   ├── AccessType [radio: open | embargoed | restricted | closed]
│   │   ├── EmbargoDate [date picker, shown if embargoed]
│   │   ├── AccessRequestProcedure [textarea, shown if restricted]
│   │   └── AuthenticationRequirement [dropdown]
│   │
│   ├── FormGroup: Licensing
│   │   ├── LicenseSelector [Creative Commons wizard]
│   │   ├── CustomLicenseTerms [textarea]
│   │   └── RightsHolder [text]
│   │
│   └── FormGroup: ReuseSupport
│       ├── CitationGuidance [textarea]
│       ├── AcknowledgementRequirements [textarea]
│       └── DocumentationLinks [repeating URL]
│
├── Step6: TargetPlatforms [CF4 - publication config]
│   ├── PlatformSelector [multi-select with plugin status]
│   │   └── PlatformCheckbox [repeater]
│   │       ├── PlatformName
│   │       ├── PluginStatus [installed | missing → InstallButton]
│   │       ├── SchemaCompatibility [compatible | requires mapping]
│   │       └── PreviewMappingButton → MappingPreviewModal
│   │
│   ├── MappingConfiguration [per selected platform]
│   │   ├── FieldMappingTable [source → target]
│   │   ├── TransformationRules [editable]
│   │   └── ValidationPreview [errors/warnings]
│   │
│   └── PublicationSchedule
│       ├── PublishNow [radio]
│       ├── SchedulePublication [datetime picker]
│       └── SaveAsDraft [radio]
│
└── WizardFooter
    ├── BackButton [disabled on step 1]
    ├── NextButton [enabled if step valid]
    ├── SubmitButton [step 6 only]
    └── CancelButton [with unsaved warning]
```

**Model Bindings (EDO landscape):**
- Step1 template gallery: **source models** under `schema/source_models` — the pigeon canonical questionary and its variant families (dc-core, kit-open, zenodo, oep).
- Steps2–4: questionary rendering is delegated to `components/socket-rdmo/rdmo-questionary`; answers are RDMO attribute values (pivot model `schema/rdmo_model`).
- ImportFrommaDMP: lifts a normalized maDMP record (`schema/target_models/madmp`) back into answers.
- Steps5–6: mapping configuration selects a declarative **linkml-map** transformation (`schema/transformations/<source>__to__<target>/`); PreviewMappingButton renders that map — no bespoke transformation code.

**Role Constraints:**
- `research_fellow`: Full wizard access for own datasets
- `data_steward`: Full wizard access + ability to create on behalf of researchers
- `guest_viewer`, `admin`: No access

**Validation Rules:**
- Required fields enforced per schema
- Cross-field validation (e.g., embargo date must be future)
- PID format validation (ORCiD, DOI, ROR, PIDINST)

---

## Abstract Model Tree 4: Metadata Editor (FAIR Phase: PROCESS/PRESERVE)

**Supported Core Functions:** CF1, CF2, CF3, CF4  
**Primary Roles:** `research_fellow`, `data_steward`

```
AbstractUI: EditMetadata
├── EditorHeader
│   ├── DatasetTitle [editable inline]
│   ├── StatusBadge [draft | published | under-review]
│   ├── VersionInfo [v1.2 | compare versions link]
│   └── ActionToolbar
│       ├── PreviewButton
│       ├── ValidateButton → ValidationResultPanel
│       ├── SaveButton
│       ├── PublishButton [if not published]
│       └── DiscardChangesButton
│
├── TwoColumnLayout
│   ├── LeftPanel: FormEditor [CF3 - RO-Crate based]
│   │   ├── SectionTabs [grouped by schema]
│   │   │   ├── Identification
│   │   │   ├── Creators
│   │   │   ├── Content
│   │   │   ├── Context
│   │   │   ├── Technical
│   │   │   ├── Access
│   │   │   └── Distribution
│   │   │
│   │   ├── DynamicFormFields [schema-driven]
│   │   │   ├── TextField
│   │   │   ├── TextArea
│   │   │   ├── Dropdown [with vocabulary lookup]
│   │   │   ├── MultiSelect [tags]
│   │   │   ├── DatePicker
│   │   │   ├── URLInput
│   │   │   ├── FileUpload
│   │   │   └── RepeatingGroup [add/remove items]
│   │   │
│   │   └── InlineValidation
│   │       ├── RequiredFieldMarkers [*]
│   │       ├── FormatValidationMessages
│   │       └── SuggestionHints [from iKG]
│   │
│   └── RightPanel: AssistanceTools [CF1, CF3, CF4]
│       ├── RecommendationsWidget [CF3]
│       │   ├── SuggestedKeywords [click-to-add]
│       │   ├── RecommendedVocabularies
│       │   └── CompletenessScore [progress ring]
│       │
│       ├── SimilarDatasetsWidget [CF4]
│       │   ├── SearchCriteriaSummary
│       │   ├── SimilarResults [mini cards]
│       │   └── CompareButton → ComparisonModal
│       │
│       ├── ExternalSourcesWidget [CF1]
│       │   ├── ORCiDLookup [quick search]
│       │   ├── RORLookup
│       │   ├── PIDINSTLookup
│       │   └── PublicationImporter [DOI search]
│       │
│       └── ChangeHistoryWidget
│           ├── RecentChanges [timeline]
│           └── CompareVersionsButton
│
└── BottomPanel: RO-CratePreview
    ├── JSON-LDView [collapsible code editor]
    ├── GraphVisualization [nodes: entities, edges: relationships]
    └── ExportOptions [download RO-Crate package]
```

**Model Bindings (EDO landscape):**
- Edits: RDMO attribute answers (pivot `schema/rdmo_model`) and the resulting maDMP record (`schema/target_models/madmp`).
- Validation: LinkML validation against the maDMP master model; errors are shown per section.
- BottomPanel preview: a dry-run projection of the record into the regimo interlingua via the selected linkml-map transformation.

**Role Constraints:**
- `research_fellow`: Edit own datasets only
- `data_steward`: Edit all datasets (review/correction mode)
- `guest_viewer`, `admin`: No access

**Interaction Patterns:**
- Auto-save every 30 seconds
- Conflict detection for concurrent edits
- Undo/redo stack (last 20 actions)

---

## Abstract Model Tree 5: Metadata Review Dashboard (FAIR Phase: PRESERVE)

**Supported Core Functions:** CF2, CF3, CF4  
**Primary Roles:** `data_steward`

```
AbstractUI: ReviewDashboard
├── DashboardHeader
│   ├── Title: "Metadata Review Queue"
│   ├── FilterBar
│   │   ├── StatusFilter [pending | in-review | approved | revisions-requested]
│   │   ├── DateRangeFilter
│   │   ├── DomainFilter
│   │   └── ResearcherFilter [search]
│   │
│   └── StatsWidgets [row]
│       ├── PendingCount
│       ├── AvgReviewTime
│       ├── ApprovalRate
│       └── MyQueueCount
│
├── ReviewQueueTable
│   ├── TableHeaders
│   │   ├── DatasetTitle [sortable]
│   │   ├── Submitter [sortable]
│   │   ├── SubmissionDate [sortable]
│   │   ├── Domain [sortable]
│   │   ├── CompletenessScore [sortable]
│   │   ├── Status [sortable]
│   │   └── Actions
│   │
│   └── QueueRows [repeater]
│       ├── TitleCell [link: ReviewDetail]
│       ├── SubmitterCell [with ORCiD]
│       ├── DateCell
│       ├── DomainCell [badge]
│       ├── ScoreCell [progress bar]
│       ├── StatusCell [badge with color]
│       └── ActionsCell
│           ├── ReviewButton [primary]
│           └── QuickPreviewButton
│
└── BulkActionsBar [shown when items selected]
    ├── SelectAllCheckbox
    ├── AssignToMeButton
    ├── BatchApproveButton [if all pass validation]
    ├── BatchRequestRevisionsButton
    └── ExportSelectionButton
```

**Model Bindings (EDO landscape):**
- Reads: submitted maDMP records (`schema/target_models/madmp`); queue is the set of records awaiting steward review.
- CompletenessScore: coverage of required maDMP slots (LinkML `required: true`), computed by validation.
- DomainFilter: source-model families (pigeon variants) carried through the RDMO pivot as provenance metadata.

**Role Constraints:**
- `data_steward`: Full queue access

---

## Abstract Model Tree 6: Review Detail View (FAIR Phase: PRESERVE)

**Supported Core Functions:** CF2, CF3, CF4  
**Primary Roles:** `data_steward`

```
AbstractUI: ReviewDetail
├── ReviewHeader
│   ├── DatasetTitle
│   ├── SubmitterInfo [name, ORCiD, contact]
│   ├── SubmissionDate
│   └── ReviewAssignment
│       ├── AssignedTo [current reviewer]
│       └── ReassignButton → ReviewerSelectorModal
│
├── SplitView
│   ├── LeftPanel: MetadataReadOnly
│   │   └── [Same structure as ViewDatasetDetail]
│   │
│   └── RightPanel: ReviewTools
│       ├── ValidationReport
│       │   ├── SchemaValidation [pass/fail per section]
│       │   ├── FAIRnessScore [F,A,I,R subscores]
│       │   └── QualityChecks [warnings, errors]
│       │
│       ├── ReviewChecklist
│       │   ├── CompletenessCheck [checkbox]
│       │   ├── AccuracyCheck [checkbox]
│       │   ├── StandardsComplianceCheck [checkbox]
│       │   └── NotesField [textarea per item]
│       │
│       ├── CommunicationPanel
│       │   ├── MessageToSubmitter [textarea]
│       │   ├── InternalNotes [private textarea]
│       │   └── PreviousCorrespondence [accordion]
│       │
│       └── DecisionActions
│           ├── ApproveButton → ApproveConfirmationModal
│           ├── RequestRevisionsButton → RevisionRequestModal
│           │   ├── RevisionReason [required textarea]
│           │   ├── SpecificIssues [repeating]
│           │   │   ├── FieldReference [dropdown]
│           │   │   ├── IssueDescription [textarea]
│           │   │   └── SuggestedFix [optional textarea]
│           │   └── DueDate [datepicker]
│           │
│           └── EscalateButton [to senior steward]
│
└── TimelinePanel
    └── ActivityStream [chronological]
        ├── Submitted event
        ├── Assigned event
        ├── ReviewStarted event
        ├── Correspondence events
        └── Decision events
```

**Model Bindings (EDO landscape):**
- ValidationReport: LinkML validation against the maDMP model plus linkml-map diagnostics for the maDMP → regimo transformation.
- Approve & Publish: triggers the declarative maDMP → regimo transformation and writes the resulting record to the graph store (with sync events from `regimo_core`).
- TimelinePanel: events emitted along the transformation chain, not an ad-hoc audit log.

**Role Constraints:**
- `data_steward`: Full review authority

---

## Abstract Model Tree 7: Platform Configuration (FAIR Phase: SHARE)

**Supported Core Functions:** CF2, CF4  
**Primary Roles:** `admin`, `data_steward` (limited)

```
AbstractUI: PlatformConfiguration
├── ConfigHeader
│   ├── Title: "Target Platform Management"
│   └── AddPlatformButton → PlatformSelectorModal
│
├── PlatformList
│   └── PlatformCard [repeater]
│       ├── PlatformInfo
│       │   ├── PlatformName
│       │   ├── DomainBadge
│       │   ├── PluginVersion
│       │   └── ConnectionStatus [connected | error | not-configured]
│       │
│       ├── ConfigurationSection [collapsible]
│       │   ├── APIEndpoint [URL input]
│       │   ├── AuthenticationConfig
│       │   │   ├── AuthType [dropdown: OAuth2 | API-Key | Basic]
│       │   │   ├── CredentialsManager → CredentialVaultModal
│       │   │   └── TestConnectionButton
│       │   │
│       │   ├── SchemaMapping
│       │   │   ├── SourceSchema [EDO internal]
│       │   │   ├── TargetSchema [platform-specific]
│       │   │   ├── MappingEditor → MappingMatrixWidget
│       │   │   └── ValidationRules [editable list]
│       │   │
│       │   └── PublicationDefaults
│       │       ├── DefaultLicense [dropdown]
│       │       ├── DefaultAccessType [dropdown]
│       │       └── AutoPublishToggle [checkbox]
│       │
│       └── CardActions
│           ├── EditButton
│           ├── TestPublicationButton → TestPublicationModal
│           ├── DisableButton
│           └── DeleteButton [with confirmation]
│
└── PluginManagement [admin only]
    ├── InstalledPlugins [table]
    ├── AvailablePlugins [catalog browser] → PluginCatalogModal
    └── InstallPluginButton
```

**Model Bindings (EDO landscape):**
- SchemaMapping: source and target schemas are LinkML models; the mapping editor edits `map.linkml-map.yaml` under `schema/transformations/<source>__to__<target>/`.
- TestPublicationButton: a dry-run of the selected linkml-map transformation followed by the target adapter — no hidden transformation logic.
- Invariant: no transformation knowledge may live outside LinkML/linkml-map files (see `schema/ontology/README.md` and `[[Context Map]]`).

**Role Constraints:**
- `admin`: Full access including plugin installation
- `data_steward`: Can configure existing platforms, cannot install plugins
- `research_fellow`: Can select from configured platforms during metadata creation (see CreateMetadataWizard Step6)
- `guest_viewer`: No access

---

## Abstract Model Tree 8: System Administration (FAIR Phase: Infrastructure)

**Supported Core Functions:** CF1, CF2, CF4  
**Primary Roles:** `admin`

```
AbstractUI: SystemAdministration
├── AdminNav
│   ├── UsersAndRoles
│   ├── InformationSources
│   ├── KnowledgeGraph
│   ├── PluginsAndIntegrations
│   ├── SystemMonitoring
│   └── BackupAndRecovery
│
├── Panel: UsersAndRoles
│   ├── UserTable [searchable, sortable]
│   │   └── UserRow
│   │       ├── Username
│   │       ├── Email
│   │       ├── Role [dropdown: change role]
│   │       ├── Status [active | suspended]
│   │       └── Actions [edit, suspend, delete]
│   │
│   ├── AddUserButton → CreateUserModal
│   └── BulkRoleAssignmentTool
│
├── Panel: InformationSources [CF1 configuration]
│   ├── SourceConnectorList
│   │   └── ConnectorCard [type: maDMP | ELN | SMS | IdentityProvider]
│   │       ├── ConnectorName
│   │       ├── ConnectionStatus
│   │       ├── LastSyncTime
│   │       ├── ConfigurationButton → ConnectorConfigModal
│   │       └── TestConnectionButton
│   │
│   └── SyncScheduleConfig
│       ├── FrequencySelector [hourly | daily | weekly | manual]
│       └── RunNowButton
│
├── Panel: KnowledgeGraph [CF2 infrastructure]
│   ├── KGStats
│   │   ├── EntityCount
│   │   ├── RelationshipCount
│   │   └── LastUpdateTime
│   │
│   ├── OntologyManagement
│   │   ├── LoadedOntologies [list]
│   │   ├── UploadOntologyButton
│   │   └── VocabularyEditor
│   │
│   └── ReasoningConfig
│       ├── InferenceRules [editable list]
│       └── EnableSemanticMatching [toggle]
│
├── Panel: SystemMonitoring
│   ├── HealthDashboard
│   │   ├── ServiceStatus [API | Database | Search | Queue]
│   │   ├── ResourceUsage [CPU, Memory, Disk]
│   │   └── ActiveUsers [real-time count]
│   │
│   ├── LogViewer
│   │   ├── LogLevelFilter
│   │   ├── TimeRangeFilter
│   │   └── LogStream [scrolling]
│   │
│   └── AlertConfiguration
│       ├── AlertRules [list]
│       └── NotificationChannels [email | slack | pagerduty]
│
└── Panel: BackupAndRecovery
    ├── BackupSchedule
    ├── LastBackupInfo
    ├── RestorePointSelector
    └── RunBackupNowButton
```

**Model Bindings (EDO landscape):**
- InformationSources: connectors for source models — pigeon variant questionaries and RDMO instance sync (`components/socket-rdmo/rdmo-questionary` / rdmo-steward).
- KnowledgeGraph: the regimo interlingua plus the graph store; monitoring covers `regimo_core` sync, skolemization and event emission.
- BackupAndRecovery: covers the graph store and the transformation definitions under `schema/transformations/` (they are the replayable source of truth for regeneration).

**Role Constraints:**
- `admin`: Full access

---

## Workflow Integration: FAIR Lifecycle Navigation

The Abstract UI models are connected through workflow transitions that mirror the FAIR Data Lifecycle:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FAIR WORKFLOW NAVIGATION                         │
│                                                                     │
│  PLAN                        COLLECT/PROCESS                        │
│  ┌──────────────┐            ┌──────────────┐                       │
│  │CreateMetadata│───────────▶│ EditMetadata │                       │
│  │   Wizard     │            │   (ELN/      │                       │
│  └──────────────┘            │    SMS)      │                       │
│                              └──────────────┘                       │
│                                     │                               │
│                                     ▼                               │
│  PRESERVE                      ANALYZE                              │
│  ┌───────────────┐            ┌───────────────┐                     │
│  │ReviewDashboard│◀───────────│EditMetadata   │                     │
│  │   (steward)   │            │(analysis link)│                     │
│  └───────────────┘            └───────────────┘                     │
│         │                                                           │
│         ▼                                                           │
│  SHARE                         REUSE                                │
│  ┌───────────────┐            ┌──────────────┐                      │
│  │PlatformConfig │───────────▶│BrowseCatalog │                      │
│  └───────────────┘            └──────────────┘                      │
│                                     │                               │
│                                     ▼                               │
│                              ┌─────────────────┐                    │
│                              │ViewDatasetDetail│                    │
│                              └─────────────────┘                    │
│                                     │                               │
│                                     └──────────────┐                │
│                                                    ▼                │
│                                             ┌───────────────┐       │
│                                             │CreateMetadata │       │
│                                             │(new iteration)│       │
│                                             └───────────────┘       │
└─────────────────────────────────────────────────────────────────────┘
```

### Transition Rules

| From UI | To UI | Trigger | Role Constraint |
|---------|-------|---------|-----------------|
| CreateMetadataWizard | EditMetadata | Save Draft | research_fellow, data_steward |
| EditMetadata | ReviewDashboard | Submit for Review | research_fellow |
| ReviewDashboard | ReviewDetail | Click Review | data_steward |
| ReviewDetail | EditMetadata | Request Revisions | data_steward → research_fellow |
| ReviewDetail | ViewDatasetDetail | Approve & Publish | data_steward |
| ViewDatasetDetail | CreateMetadataWizard | Create Similar Dataset | research_fellow |
| BrowseCatalog | ViewDatasetDetail | Click Dataset Card | all roles |
| PlatformConfiguration | CreateMetadataWizard | Select during creation | research_fellow (select), admin (configure) |

---

## Accessibility Considerations

All Abstract UI models must satisfy:

- **WCAG 2.1 Level AA** compliance
- Keyboard navigation support
- Screen reader compatibility (ARIA labels)
- Color contrast ratios ≥ 4.5:1
- Focus indicators on all interactive elements
- Error messages linked to form fields

---

## Internationalization Support

All text content in Abstract UI models:

- Externalized in resource bundles
- Support for RTL languages
- Date/time format localization
- Number format localization
- Pluralization rules per locale

---

## Next Steps: Concretization

These Abstract UI models will be transformed into:

1. **Concrete UI Models:** Platform-specific implementations (React web app, iOS app, etc.)
2. **Final UI:** Rendered interfaces with actual styling and branding
3. **Interaction Logic:** Event handlers, state management, API integrations

---

*This document serves as the authoritative Abstract UI model specification for EDO, linking core functions, user roles, and FAIR lifecycle phases to concrete interface designs.*
