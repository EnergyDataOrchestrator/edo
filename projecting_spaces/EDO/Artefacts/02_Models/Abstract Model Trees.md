# Abstract Model Trees for EDO User Interface

*Generated: 2026-08-12 · adapted to the EDO model landscape and ubiquitous language: 2026-12-06*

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
| **Projection & Persistence** (`core/sync`) | JSON-LD + graph index | Read model backing the **Facade** (browse + detail screens); queries over regimo.ttl. |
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

| **Model**                    | **FAIR Phase**   | **Core Functions** | **Primary Roles**                           |
| ---------------------------- | ---------------- | ------------------ | ------------------------------------------- |
| **1. BrowseFacade**          | SHARE/REUSE      | CF1, CF2, CF4      | guest_viewer, research_fellow, data_steward |
| **2. ViewRecordDetail**      | REUSE            | CF1, CF2, CF4      | all roles (read-only for guests)            |
| **3. QuestionaryWizard**     | PLAN/COLLECT     | CF1, CF2, CF3      | research_fellow, data_steward               |
| **4. EditNotification**      | PROCESS/PRESERVE | CF1–CF4            | research_fellow, data_steward               |
| **5. ReviewDashboard**       | PRESERVE         | CF2–CF4            | data_steward                                |
| **6. ReviewDetail**          | PRESERVE         | CF2–CF4            | data_steward                                |
| **7. ConfigureSockets**      | SHARE            | CF2, CF4           | admin, data_steward (limited)               |
| **8. SystemAdministration**  | Infrastructure   | CF1, CF2, CF4      | admin                                       |

Access to Abstract UI Components is determined by user roles:

| AUI Component      | guest_viewer | research_fellow | data_steward | admin |
| ------------------ | ------------ | --------------- | ------------ | ----- |
| BrowseFacade       | ✅            | ✅               | ✅            | ✅     |
| SearchRecords      | ✅            | ✅               | ✅            | ✅     |
| CaptureQuestionary | ❌            | ✅               | ✅            | ❌     |
| EditOwnNotification | ❌           | ✅               | ✅            | ❌     |
| ReviewRecords      | ❌            | ❌               | ✅            | ❌     |
| ConfigureSockets   | ❌            | ❌               | ⚠️ Select    | ✅     |
| ManageSockets      | ❌            | ❌               | ❌            | ✅     |
| SystemConfig       | ❌            | ❌               | ❌            | ✅     |
| UserManagement     | ❌            | ❌               | ❌            | ✅     |

*⚠️ = Limited capability (selection only, no configuration)*

---

## Abstract Model Tree 1: Facade Browsing (FAIR Phase: SHARE/REUSE)

**Supported Core Functions:** CF1, CF2, CF4  
**Primary Roles:** `guest_viewer`, `research_fellow`, `data_steward`

```
AbstractUI: BrowseFacade
├── NavigationBar
│   ├── Logo [link: Home]
│   ├── SearchBox [action: SearchRecords]
│   ├── BrowseMenu
│   │   ├── ByActivity
│   │   ├── ByInstitution
│   │   ├── ByAuthor
│   │   └── RecentlyPublished
│   └── AuthMenu
│       ├── Login [roles: research_fellow, data_steward, admin]
│       └── UserProfile [roles: authenticated]
│
├── MainContent
│   ├── FilterPanel
│   │   ├── ActivityFilter [ResearchActivity, multi-select]
│   │   ├── DateRangeFilter [start, end]
│   │   ├── LicenseFilter [checkboxes]
│   │   └── AccessTypeFilter [open, embargoed, restricted]
│   │
│   ├── ResultsGrid
│   │       └── RecordCard [repeater]
│   │       ├── Title [link: ViewRecordDetail]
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
- Reads: published Records from the **regimo interlingua** (`schema/target_models/regimo`, rendered as `regimo.ttl`) via the graph store — this screen and ViewRecordDetail together form the **Facade**, the read-only socket-ux projection over published Records.
- Filter facets (activity, license, access type) are derived from regimo classes and slots — never from a platform-specific schema.
- Every displayed record is the end point of one transformation chain: source questionary → RDMO pivot → maDMP → regimo.

**Role Constraints:**
- `guest_viewer`: Full access to BrowseFacade
- All authenticated roles: Additional personalized features (saved searches, alerts)

---

## Abstract Model Tree 2: Record Detail View (FAIR Phase: REUSE)

**Supported Core Functions:** CF1, CF2, CF4  
**Primary Roles:** `guest_viewer`, `research_fellow`, `data_steward`

```
AbstractUI: ViewRecordDetail
├── BreadcrumbNav
│   └── Path: Home > Activity > Record Title
│
├── HeaderSection
│   ├── Title [h1]
│   ├── DOI [with copy button]
│   ├── BadgeCluster [source family, license, access type]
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
│   │   ├── InterlinguaInfo [regimo class, schema version]
│   │   ├── MetadataTable [key-value pairs]
│   │   │   ├── Creator [ORCiD-linked]
│   │   │   ├── Contributor [list]
│   │   │   ├── Publisher
│   │   │   ├── PublicationYear
│   │   │   ├── Subject [controlled vocabulary]
│   │   │   ├── Instrument [PIDINST-linked]
│   │   │   └── CustomFields [schema-dependent]
│   │   └── ProvenanceGraph [transformation chain + bus events]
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
│   └── Tab: Similar Records [CF4 interactive search]
│       ├── SimilarityCriteria [selectable]
│       │   ├── SameAuthor
│       │   ├── SameDomain
│       │   ├── SameInstrument
│       │   └── SemanticSimilarity
│       │
│       └── SimilarResults [repeater of RecordCard]
│           └── [link: ViewRecordDetail] (recursive)
│
└── Sidebar
    ├── AuthorProfileCard
    │   ├── Name
    │   ├── ORCiD [link]
    │   ├── Institution [ROR link]
    │   └── OtherRecords [count + link]
    │
    └── ShareWidget
        ├── SocialShareButtons
        └── EmbedCodeGenerator
```

**Model Bindings (EDO landscape):**
- Reads: a single regimo record — **persisted Statements** rendered through regimo slots; the metadata table is generated from those slots. Part of the **Facade**.
- Provenance tab: the transformation chain that produced the record (source model → `schema/rdmo_model` pivot → maDMP → regimo) plus the event stream from `regimo_core` sync (skolemization included).
- Files tab: checksums and access conditions come from the repository layer referenced by regimo, not modeled here.

**Role Constraints:**
- `guest_viewer`: Read-only access; DownloadFiles only if open access
- `research_fellow`: Full access + EditButton for own records
- `data_steward`: Full access + EditButton for all records (review mode)

---

## Abstract Model Tree 3: Questionary Wizard (FAIR Phase: PLAN/COLLECT)

**Supported Core Functions:** CF1, CF2, CF3  
**Primary Roles:** `research_fellow`, `data_steward`

```
AbstractUI: QuestionaryWizard
├── WizardHeader
│   ├── Title: "Questionary — capture answers or review answers stored in RDMO"
│   ├── ProgressIndicator [steps 1-6]
│   └── SaveDraftButton [all steps]
│
├── Step1: SelectVariant
│   ├── VariantGallery [grid]
│   │   └── VariantCard [repeater]
│   │       ├── VariantFamily [dc-core | kit-open | zenodo | oep]
│   │       ├── VariantBadge
│   │       ├── FieldCount
│   │       └── SelectButton [action: load template]
│   │
│   └── CustomVariantOption [register a new pigeon variant]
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
│   └── RecommendationPanel [CF3 - enrichment suggestions]
│       ├── SuggestedVocabularies [click-to-apply]
│       ├── SimilarRecords [for reference]
│       └── MissingContextAlerts [validation-driven]
│
├── Step4: TechnicalMetadata [CF1 - socket integration]
│   ├── DataSourceSelector
│   │   ├── ManualEntry [default]
│   │   ├── ImportFromELN [button, future socket] → SocketConnectionModal
│   │   ├── ImportFrommaDMP [button] → DMPImportModal
│   │   └── ImportFromSMS [button, future socket] → SocketConnectionModal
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
├── Step6: PublicationTargets [CF4 - publication config]
│   ├── SocketSelector [multi-select of emit-capable sockets]
│   │   └── SocketEntry [repeater]
│   │       ├── SocketName
│   │       ├── SocketStatus [registered | declared | missing → RegisterButton]
│   │       ├── MapCompatibility [direct | requires transformation]
│   │       └── PreviewTransformationButton → TransformationPreviewModal
│   ├── EmitMapConfiguration [per selected socket]
│   │   ├── FieldMappingTable [source slots → regimo slots]
│   │   ├── TransformationRules [linkml-map spec — edited in rdmo-steward]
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
- Step1 variant gallery: **source models** under `schema/source_models` — the pigeon canonical questionary and its variant families (dc-core, kit-open, zenodo, oep); each variant is one selectable family of attributes; when installed into RDMO, a variant renders as a **Catalog** (RDMO's term for the questionary structure).
- Steps2–4: questionary rendering is delegated to the rdmo-steward (`components/socket-rdmo/rdmo-steward`); answers are RDMO attribute values (pivot model `schema/rdmo_model`). The wizard either captures new answers or displays answers already stored in the RDMO instance.
- ImportFrommaDMP: lifts a normalized maDMP record (`schema/target_models/madmp`) back into answers.
- Steps5–6: publication selects a registered **socket** and its **emit map** — a declarative linkml-map transformation (`schema/transformations/<source>__to__<target>/`); PreviewTransformationButton renders that map as a dry-run — no bespoke transformation code.
- SubmitButton (Step6) is the **event**: the core emits the DMP **Notification** on the bus; the selected socket consumes it and its emit map triggers the transformation toward regimo.

**Role Constraints:**
- `research_fellow`: Full wizard access for own datasets
- `data_steward`: Full wizard access + ability to create on behalf of researchers
- `guest_viewer`, `admin`: No access

**Validation Rules:**
- Required fields enforced per schema
- Cross-field validation (e.g., embargo date must be future)
- PID format validation (ORCiD, DOI, ROR, PIDINST)

---

## Abstract Model Tree 4: Notification Editor (FAIR Phase: PROCESS/PRESERVE)

**Supported Core Functions:** CF1, CF2, CF3, CF4  
**Primary Roles:** `research_fellow`, `data_steward`

```
AbstractUI: EditNotification
├── EditorHeader
│   ├── RecordTitle [editable inline]
│   ├── StatusBadge [draft | under-review | published]
│   ├── VersionInfo [v1.2 | compare versions link]
│   └── ActionToolbar
│       ├── PreviewButton
│       ├── ValidateButton → ValidationResultPanel
│       ├── SaveButton
│       ├── PublishButton [if not published]
│       └── DiscardChangesButton
│
├── TwoColumnLayout
│   ├── LeftPanel: FormEditor [CF3 - LinkML-driven]
│   │   ├── SectionTabs [grouped by madmp-edo sections]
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
│   │       └── SuggestionHints [from enrichment]
│   │
│   └── RightPanel: AssistanceTools [CF1, CF3, CF4]
│       ├── RecommendationsWidget [CF3]
│       │   ├── SuggestedKeywords [click-to-add]
│       │   ├── RecommendedVocabularies
│       │   └── CompletenessScore [progress ring]
│       │
│       ├── SimilarRecordsWidget [CF4]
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
└── BottomPanel: InterlinguaPreview
    ├── JSON-LDView [regimo JSON-LD, collapsible]
    ├── GraphVisualization [nodes: entities, edges: relationships]
    └── ExportOptions [round-trip crate: provenance + parity evidence]
```

**Model Bindings (EDO landscape):**
- Edits: RDMO attribute answers (pivot `schema/rdmo_model`) and the resulting DMP statement collection (madmp-edo model, `schema/target_models/madmp`).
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

## Abstract Model Tree 5: Notification Review Dashboard (FAIR Phase: PRESERVE)

**Supported Core Functions:** CF2, CF3, CF4  
**Primary Roles:** `data_steward`

```
AbstractUI: ReviewDashboard
├── DashboardHeader
│   ├── Title: "Notification Review Queue"
│   ├── FilterBar
│   │   ├── StatusFilter [pending | in-review | approved | revisions-requested]
│   │   ├── DateRangeFilter
│   │   ├── SourceFamilyFilter [pigeon variant]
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
│       ├── SourceFamilyCell [badge]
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
- Reads: submitted DMP notifications (madmp-edo, `schema/target_models/madmp`); the queue is the set of notifications awaiting steward review — persistence is not gated: consumed statements become Records immediately, and the verdict decides whether they are released (visible in the Facade, emitted onward) or sent back.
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
│   │   └── [Same structure as ViewRecordDetail]
│   │
│   └── RightPanel: ReviewTools
│       ├── ValidationReport
│       │   ├── SchemaValidation [LinkML vs madmp-edo, pass/fail per section]
│       │   ├── FAIRnessScore [F,A,I,R subscores]
│       │   ├── ParityStatus [transformation parity: verified | unverified]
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
- ValidationReport: LinkML validation against the madmp-edo model plus linkml-map diagnostics for the madmp → regimo transformation.
- Approve & Publish: the **verdict** is the event — the core emits the release Notification on the bus; subscribed sockets react (e.g., an emit map publishes the record onward). The Records themselves were written immediately when the madmp Notification was consumed — the verdict gates release, not persistence.
- TimelinePanel: events emitted along the transformation chain, not an ad-hoc audit log.

**Role Constraints:**
- `data_steward`: Full review authority

---

## Abstract Model Tree 7: Socket Configuration (FAIR Phase: SHARE)

**Supported Core Functions:** CF2, CF4  
**Primary Roles:** `admin`, `data_steward` (limited)

```
AbstractUI: ConfigureSockets
├── ConfigHeader
│   ├── Title: "Target Socket Management"
│   └── AddSocketButton → SocketSelectorModal
│
├── SocketList
│   └── SocketCard [repeater]
│       ├── SocketInfo
│       │   ├── SocketName
│       │   ├── SourceModelBadge [pigeon | rdmo | madmp]
│       │   ├── SocketStatus [registered | declared]
│       │   └── ConnectionStatus [connected | error | not-configured]
│       │
│       ├── ConfigurationSection [collapsible]
│       │   ├── APIEndpoint [URL input]
│       │   ├── AuthenticationConfig
│       │   │   ├── AuthType [dropdown: OAuth2 | API-Key | Basic]
│       │   │   ├── CredentialsManager → CredentialVaultModal
│       │   │   └── TestConnectionButton
│       │   │
│       │   ├── DeclarativeMaps
│       │   │   ├── IngestMap [linkml-map spec path]
│       │   │   ├── EmitMap [linkml-map spec path]
│       │   │   ├── TransformationDryRunButton → TransformationPreviewModal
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
└── SocketManagement [admin only]
    ├── RegisteredSockets [table]
    │   ├── AvailableSocketDeclarations [declaration browser] → SocketDeclarationsModal
    └── RegisterSocketButton
```

**Model Bindings (EDO landscape):**
- DeclarativeMaps: source and target schemas are LinkML models; the UI edits `map.linkml-map.yaml` under `schema/transformations/<source>__to__<target>/` (or defers to the rdmo-steward).
- Dry-run: executes the selected linkml-map transformation against sample data before anything is published — no hidden transformation logic.
- Invariant: no transformation knowledge may live outside LinkML/linkml-map files (see `schema/README.md` and `[[Context Map]]`).

**Role Constraints:**
- `admin`: Full access including plugin installation
- `data_steward`: Can configure existing platforms, cannot install plugins
- `research_fellow`: Can select from configured sockets during questionary capture (see QuestionaryWizard Step6)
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
│   ├── InterlinguaRegistry
│   ├── SocketsAndIntegrations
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
├── Panel: Sockets [CF1 configuration]
│   ├── SocketList
│   │   └── SocketCard [type: rdmo | sms | orcid | alex | orkg]
│   │       ├── SocketName
│   │       ├── ConnectionStatus
│   │       ├── LastSyncTime
│   │       ├── ConfigurationButton → SocketConfigModal
│   │       └── TestConnectionButton
│   │
│   └── SyncScheduleConfig
│       ├── FrequencySelector [hourly | daily | weekly | manual]
│       └── RunNowButton
│
├── Panel: InterlinguaRegistry [CF2 infrastructure]
│   ├── KGStats
│   │   ├── EntityCount
│   │   ├── RelationshipCount
│   │   └── LastUpdateTime
│   │
│   ├── InterlinguaManagement
│   │   ├── LoadedSchemaVersions [regimo schema versions]
│   │   ├── UpdateSchemaButton
│   │   └── VocabularyEditor
│   │
│   └── ReasoningConfig
│       ├── InferenceRules [editable list]
│       └── EnableSemanticMatching [toggle]
│
├── Panel: CommunicationModel [pub/sub registry]
│   ├── TopicTable [topic, schema_id, publishers, subscribers]
│   ├── UndeclaredTopicAlerts [loud on undeclared topics]
│   └── PublishTestEventButton
│
├── Panel: SystemMonitoring
│   ├── HealthDashboard
│   │   ├── ServiceStatus [API | Graph Store | Bus | Search]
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
- Sockets: adapters for the external systems (rdmo, sms, orcid, alex, orkg); the rdmo-steward (`components/socket-rdmo/rdmo-steward`) wires the RDMO instance and questionary capture.
- InterlinguaRegistry: the regimo interlingua plus the graph store; monitoring covers `regimo_core` sync, skolemization and event emission.
- CommunicationModel: the pub/sub registry (`core/src/regimo_core/registry.py`) — who publishes what where, loud on undeclared topics.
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
│  │Questionary   │───────────▶│ Notification │                       │
│  │   Wizard     │            │   (via       │                       │
│  └──────────────┘            │   sockets)   │                       │
│                              └──────────────┘                       │
│                                     │                               │
│                                     ▼                               │
│  PRESERVE                      ANALYZE                              │
│  ┌───────────────┐            ┌───────────────┐                     │
│  │ReviewDashboard│◀───────────│Notification   │                     │
│  │   (steward)   │            │(socket emit)  │                     │
│  └───────────────┘            └───────────────┘                     │
│         │                                                           │
│         ▼                                                           │
│  SHARE                         REUSE                                │
│  ┌───────────────┐            ┌──────────────┐                      │
│  │SocketConfig   │───────────▶│BrowseFacade  │                      │
│  └───────────────┘            └──────────────┘                      │
│                                     │                               │
│                                     ▼                               │
│                              ┌────────────────┐                    │
│                              │ViewRecordDetail │                    │
│                              └────────────────┘                    │
│                                     │                               │
│                                     └──────────────┐                │
│                                                    ▼                │
│                                             ┌───────────────┐       │
│                                             │Questionary    │       │
│                                             │(new iteration)│       │
│                                             └───────────────┘       │
└─────────────────────────────────────────────────────────────────────┘
```

### Transition Rules

| From UI | To UI | Trigger | Role Constraint |
|---------|-------|---------|-----------------|
| QuestionaryWizard | EditNotification | Save Draft | research_fellow, data_steward |
| EditNotification | ReviewDashboard | Submit for Review | research_fellow |
| ReviewDashboard | ReviewDetail | Click Review | data_steward |
| ReviewDetail | EditNotification | Request Revisions | data_steward → research_fellow |
| ReviewDetail | ViewRecordDetail | Approve & Publish | data_steward |
| ViewRecordDetail | QuestionaryWizard | Create Similar Dataset | research_fellow |
| BrowseFacade | ViewRecordDetail | Click Record Card | all roles |
| ConfigureSockets | QuestionaryWizard | Select during capture | research_fellow (select), admin (configure) |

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

1. **Concrete UI Models:** Per-runtime implementations (vue-frontend web app, steward TUIs)
2. **Final UI:** Rendered interfaces with actual styling and branding
3. **Interaction Logic:** Event handlers, state management, bus subscriptions — every screen is a subscriber and a publisher in the Communication Model; the human participates via socket-ux

---

*This document is the authoritative Abstract UI model specification for EDO: core functions, roles and FAIR phases bound to the model landscape, expressed in the ubiquitous language of [[Context Map]].*
