"""One-off generator: extend the OEP variant with all Silver/Gold/Platinum/Module badged OEMetadata fields.

Emits the XML fragments and patches the four variant XML files in place.
Run from the monorepo root:  python3 oep_extend_gen.py
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path("schema/source_models/pigeon/variants/oep")
URI = "https://kit.edu/terms"
DOM = f"{URI}/domain/project/dataset/oep"
Q = f"{URI}/questions"
IND = "    "

schema = json.load(open(BASE / "schema/schema.json"))


# ---------------------------------------------------------------- schema nav
def node_for(schema_path):
    """Schema node for a path like 'resources[].schema.fields[].isAbout[].name'."""
    node = schema
    for seg in schema_path.split("."):
        if seg.endswith("[]"):
            node = node["properties"][seg[:-2]]["items"]
        else:
            node = node["properties"][seg]
    return node


def has_enum(schema_path):
    return bool(node_for(schema_path).get("enum"))


def is_url(schema_path):
    return node_for(schema_path).get("format") == "uri"


def is_multi(schema_path):
    """True when the path addresses an array's items (repeatable flat value)."""
    return schema_path.endswith("[]")


def badge_of(schema_path):
    return node_for(schema_path).get("badge", "")


# ---------------------------------------------------------------- spec
# question: (schema_path, question_text, verbose_name, verbose_plural, kind)
# kind: 'text' | 'textarea' | 'url' | 'multi' | 'yesno' | 'enum'
# The attribute path is derived from the schema path (camelCase -> snake_case,
# @ -> at_); 'multi'/'yesno'/'enum' may also be given explicitly.

def attr_path(schema_path):
    p = schema_path.replace("[]", "").replace("@", "at_")
    segs = []
    for seg in p.split("."):
        out = []
        for ch in seg:
            if ch.isupper():
                out.append("_")
                out.append(ch.lower())
            else:
                out.append(ch)
        segs.append("".join(out))
    return "/".join(segs)


def q_key(schema_path):
    return "pigeon_oep_" + attr_path(schema_path).replace("/", "_")


CONTEXT_QS = [
    ("path", "What is the unique identifier (path) of the dataset on the OEP? (Bronze)",
     "dataset path", "dataset paths", "text"),
    ("databusId", "What is the identifier of this dataset on the Open Energy Databus? (Platinum)",
     "databus id", "databus ids", "url"),
    ("@context", "What is the @context URI of this metadata record? (Platinum)",
     "@context URI", "@context URIs", "url"),
    ("spatialCoverage.name", "Which area or region does the dataset cover (spatial coverage name)? (Silver)",
     "spatial coverage name", "spatial coverage names", "text"),
    ("spatialCoverage.id", "What is the ontology id of the covered area or region? (Platinum)",
     "spatial coverage id", "spatial coverage ids", "url"),
    ("referenceDate", "What is the reference date (base year, month or day) of the dataset? ISO 8601. (Silver)",
     "reference date", "reference dates", "text"),
    ("version", "What is the version string of the dataset? (Silver)",
     "version", "versions", "text"),
    ("image", "What is the URL of an image to use for this dataset? (Gold)",
     "image URL", "image URLs", "url"),
    ("languages[]", "Which language(s) are used within the data structures or metadata? (Gold)",
     "language", "languages", "multi"),
    ("keywords[]", "Which freely selectable keywords describe the dataset? (Silver)",
     "keyword", "keywords", "multi"),
]

PROJECT_QS = [
    ("projectContext.title", "What is the title of the project context? (Gold)",
     "project title", "project titles", "text"),
    ("projectContext.homepage", "What is the homepage of the project context? (Gold)",
     "homepage", "homepages", "url"),
    ("projectContext.documentation", "What is the documentation of the project context? (Gold)",
     "documentation", "documentations", "url"),
    ("projectContext.sourceCode", "Where is the source code of the project context? (Gold)",
     "source code", "source codes", "url"),
    ("projectContext.publisherLogo", "What is the URL of the publisher's logo? (Gold)",
     "publisher logo", "publisher logos", "url"),
    ("projectContext.contact", "Who is the contact of the project context? (Gold)",
     "contact", "contacts", "text"),
    ("projectContext.fundingAgency", "Which agency funds the project context? (Gold)",
     "funding agency", "funding agencies", "text"),
    ("projectContext.fundingAgencyLogo", "What is the URL of the funding agency's logo? (Gold)",
     "funding agency logo", "funding agency logos", "url"),
    ("projectContext.grantNo", "What is the grant number of the project context? (Gold)",
     "grant number", "grant numbers", "text"),
]

MODULE_TECH = [
    ("moduleEnergySystems.supplyTechnologies[]", "Supply Technology",
     "supply technology", "supply technologies", "pigeon_oep_supply_technology_set"),
    ("moduleEnergySystems.storageTechnologies[]", "Storage Technology",
     "storage technology", "storage technologies", "pigeon_oep_storage_technology_set"),
    ("moduleEnergySystems.supplyGrid[]", "Supply Grid",
     "supply grid", "supply grids", "pigeon_oep_supply_grid_set"),
    ("moduleEnergySystems.finalEnergyCarrier[]", "Final Energy Carrier",
     "final energy carrier", "final energy carriers", "pigeon_oep_final_energy_carrier_set"),
    ("moduleEnergySystems.demandSectors[]", "Demand Sector",
     "demand sector", "demand sectors", "pigeon_oep_demand_sector_set"),
]

RESOURCE_QS = [
    ("resources[].title", "What is the human-readable title of this resource? (Silver)",
     "resource title", "resource titles", "text"),
    ("resources[].description", "Please describe this resource. (Silver)",
     "resource description", "resource descriptions", "textarea"),
    ("resources[].databusId", "What is the identifier of this resource on the Open Energy Databus? (Platinum)",
     "databus id", "databus ids", "url"),
    ("resources[].type", "What is the type of this resource (e.g. table)? (Gold)",
     "resource type", "resource types", "text"),
    ("resources[].format", "In which file format is this resource distributed? (Gold)",
     "resource format", "resource formats", "text"),
    ("resources[].encoding", "Which character encoding does this resource use (e.g. UTF-8)? (Gold)",
     "resource encoding", "resource encodings", "text"),
    ("resources[].topics[]", "Which OEP topic(s) does this resource belong to? (Bronze)",
     "resource topic", "resource topics", "multi"),
    ("resources[].keywords[]", "Which freely selectable keywords describe this resource? (Silver)",
     "resource keyword", "resource keywords", "multi"),
    ("resources[].temporal.referenceDate", "What is the reference date of this resource's temporal extent? ISO 8601. (Silver)",
     "temporal reference date", "temporal reference dates", "text"),
    ("resources[].spatial.location.address", "Which address describes the location of this resource? (Silver)",
     "location address", "location addresses", "text"),
    ("resources[].spatial.location.id", "What is the ontology id of the location? (Platinum)",
     "location id", "location ids", "url"),
    ("resources[].spatial.location.latitude", "What is the latitude (WGS84) of the location? (Gold)",
     "latitude", "latitudes", "text"),
    ("resources[].spatial.location.longitude", "What is the longitude (WGS84) of the location? (Gold)",
     "longitude", "longitudes", "text"),
    ("resources[].spatial.extent.name", "What is the name of the spatial extent of this resource? (Silver)",
     "extent name", "extent names", "text"),
    ("resources[].spatial.extent.id", "What is the ontology id of the spatial extent? (Platinum)",
     "extent id", "extent ids", "url"),
    ("resources[].spatial.extent.resolutionValue", "What is the spatial resolution value of this resource? (Silver)",
     "spatial resolution value", "spatial resolution values", "text"),
    ("resources[].spatial.extent.resolutionUnit", "What is the spatial resolution unit (e.g. m, km)? (Silver)",
     "spatial resolution unit", "spatial resolution units", "text"),
    ("resources[].spatial.extent.boundingBox[]", "Which coordinates form the bounding box of the spatial extent? (Gold)",
     "bounding box coordinate", "bounding box coordinates", "multi"),
    ("resources[].spatial.extent.crs", "What is the coordinate reference system (CRS) of the bounding box? (Gold)",
     "CRS", "CRS", "text"),
    ("resources[].dialect.delimiter", "Which delimiter separates values in this resource (e.g. ',')? (Silver)",
     "delimiter", "delimiters", "text"),
    ("resources[].dialect.decimalSeparator", "Which decimal separator is used in this resource (e.g. '.')? (Silver)",
     "decimal separator", "decimal separators", "text"),
]

TIMESERIES_QS = [
    ("resources[].temporal.timeseries[].start", "When does this timeseries start? ISO 8601. (Silver)",
     "timeseries start", "timeseries starts", "text"),
    ("resources[].temporal.timeseries[].end", "When does this timeseries end? ISO 8601. (Silver)",
     "timeseries end", "timeseries ends", "text"),
    ("resources[].temporal.timeseries[].resolutionValue", "What is the temporal resolution value of this timeseries? (Silver)",
     "temporal resolution value", "temporal resolution values", "text"),
    ("resources[].temporal.timeseries[].resolutionUnit", "What is the temporal resolution unit (e.g. s, h)? (Silver)",
     "temporal resolution unit", "temporal resolution units", "text"),
    ("resources[].temporal.timeseries[].alignment", "What is the alignment of this timeseries (e.g. left, right, middle)? (Gold)",
     "alignment", "alignments", "text"),
    ("resources[].temporal.timeseries[].aggregationType", "What is the aggregation type of this timeseries (e.g. sum, mean)? (Gold)",
     "aggregation type", "aggregation types", "text"),
]

FIELD_QS = [
    ("resources[].schema.fields[].description", "Please describe this field. (Silver)",
     "field description", "field descriptions", "textarea"),
    ("resources[].schema.fields[].unit", "What is the unit of this field? (Silver)",
     "field unit", "field units", "text"),
]

SUBJECT_QS = [
    ("subject[].name", "What is the name of this subject in ontology terms? (Platinum)",
     "subject name", "subject names", "text"),
    ("subject[].id", "What is the id (IRI) of this subject in ontology terms? (Platinum)",
     "subject id", "subject ids", "url"),
]

RESOURCE_SUBJECT_QS = [
    ("resources[].subject[].name", "What is the name of this subject in ontology terms? (Platinum)",
     "subject name", "subject names", "text"),
    ("resources[].subject[].id", "What is the id (IRI) of this subject in ontology terms? (Platinum)",
     "subject id", "subject ids", "url"),
]

IS_ABOUT_QS = [
    ("resources[].schema.fields[].isAbout[].name", "What is the name of this isAbout concept? (Platinum)",
     "isAbout name", "isAbout names", "text"),
    ("resources[].schema.fields[].isAbout[].iri", "What is the IRI of this isAbout concept? (Platinum)",
     "isAbout IRI", "isAbout IRIs", "url"),
    ("resources[].schema.fields[].isAbout[].mappingRelation", "Which SKOS mapping relation applies to this isAbout concept? (Platinum)",
     "SKOS mapping relation", "SKOS mapping relations", "enum"),
]

VALUE_REFERENCE_QS = [
    ("resources[].schema.fields[].valueReference[].value", "Which value is referenced by this valueReference? (Platinum)",
     "referenced value", "referenced values", "text"),
    ("resources[].schema.fields[].valueReference[].name", "What is the name of this valueReference concept? (Platinum)",
     "valueReference name", "valueReference names", "text"),
    ("resources[].schema.fields[].valueReference[].iri", "What is the IRI of this valueReference concept? (Platinum)",
     "valueReference IRI", "valueReference IRIs", "url"),
    ("resources[].schema.fields[].valueReference[].mappingRelation", "Which SKOS mapping relation applies to this valueReference concept? (Platinum)",
     "SKOS mapping relation", "SKOS mapping relations", "enum"),
]

MEASUREMENT_QS = [
    ("moduleMeasurementData[].instrumentIdentifier", "What is the identifier of the measurement instrument? (Module)",
     "instrument identifier", "instrument identifiers", "text"),
    ("moduleMeasurementData[].instrumentPath", "What is the path of the measurement instrument? (Module)",
     "instrument path", "instrument paths", "text"),
    ("moduleMeasurementData[].instrumentName", "What is the name of the measurement instrument? (Module)",
     "instrument name", "instrument names", "text"),
    ("moduleMeasurementData[].instrumentOwner", "Who owns the measurement instrument? (Module)",
     "instrument owner", "instrument owners", "text"),
    ("moduleMeasurementData[].manufacturerName", "Who is the manufacturer of the measurement instrument? (Module)",
     "manufacturer name", "manufacturer names", "text"),
    ("moduleMeasurementData[].moduleDescription", "Please describe the measurement data module. (Module)",
     "module description", "module descriptions", "textarea"),
]

SOFTWARE_QS = [
    ("moduleDataTransformationSoftware[].softwareName", "What is the name of this transformation software? (Module)",
     "software name", "software names", "text"),
    ("moduleDataTransformationSoftware[].softwarePath", "What is the path of this transformation software? (Module)",
     "software path", "software paths", "text"),
    ("moduleDataTransformationSoftware[].softwareVersion", "What is the version of this transformation software? (Module)",
     "software version", "software versions", "text"),
    ("moduleDataTransformationSoftware[].softwareType", "What is the type of this transformation software? (Module)",
     "software type", "software types", "text"),
    ("moduleDataTransformationSoftware[].programmingLanguage", "In which programming language is this transformation software written? (Module)",
     "programming language", "programming languages", "text"),
    ("moduleDataTransformationSoftware[].moduleDescription", "Please describe the data transformation software module. (Module)",
     "module description", "module descriptions", "textarea"),
]

_mr = node_for("resources[].schema.fields[].isAbout[].mappingRelation")
SKOS_ENUM = [v for v in _mr.get("enum", []) if v]

OS_URI = f"{URI}/options/oep_skos_mapping_relations"
OS_OPT_PREFIX = "oep_skos_mapping_relations"

# ---------------------------------------------------------------- emitters


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def question_xml(schema_path, text, vn, vp, kind, member=False):
    """member=True: inside a repeatable questionset (is_collection True)."""
    ap = attr_path(schema_path)
    key = q_key(schema_path)
    if kind == "enum":
        coll = "False"
        wt, vt = "select", "option"
        opt = (f"{IND * 2}<optionsets>\n"
               f"{IND * 3}<optionset dc:uri=\"{OS_URI}\"/>\n"
               f"{IND * 2}</optionsets>\n")
    else:
        coll = "True" if (kind == "multi" or member) else "False"
        if kind == "url":
            wt, vt = "text", "url"
        elif kind == "textarea":
            wt, vt = "textarea", "text"
        else:
            wt, vt = "text", "text"
        opt = f"{IND * 2}<optionsets/>\n"
    return (
        f"{IND}<question dc:uri=\"{Q}/{key}\">\n"
        f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
        f"{IND * 2}<uri_path>{key}</uri_path>\n"
        f"{IND * 2}<attribute dc:uri=\"{DOM}/{ap}\"/>\n"
        f"{IND * 2}<is_collection>{coll}</is_collection>\n"
        f"{IND * 2}<is_optional>True</is_optional>\n"
        f"{IND * 2}<text lang=\"en\">{esc(text)}</text>\n"
        f"{IND * 2}<verbose_name lang=\"en\">{esc(vn)}</verbose_name>\n"
        f"{IND * 2}<verbose_name_plural lang=\"en\">{esc(vp)}</verbose_name_plural>\n"
        f"{IND * 2}<widget_type>{wt}</widget_type>\n"
        f"{IND * 2}<value_type>{vt}</value_type>\n"
        f"{IND * 2}<maximum/>\n"
        f"{IND * 2}<minimum/>\n"
        f"{IND * 2}<step/>\n"
        f"{IND * 2}<unit/>\n"
        f"{opt}"
        f"{IND * 2}<conditions/>\n"
        f"{IND}</question>\n"
    )


def questionset_xml(key, schema_path, title, vn, vp, members, help_=""):
    """Repeatable questionset; members = list of question spec tuples."""
    ap = attr_path(schema_path)
    body = "".join(question_xml(sp, t, n, p, k, member=True) for sp, t, n, p, k in members)
    return (
        f"{IND}<questionset dc:uri=\"{Q}/{key}\">\n"
        f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
        f"{IND * 2}<uri_path>{key}</uri_path>\n"
        f"{IND * 2}<key>{key}</key>\n"
        f"{IND * 2}<attribute dc:uri=\"{DOM}/{ap}\"/>\n"
        f"{IND * 2}<is_collection>True</is_collection>\n"
        f"{IND * 2}<title lang=\"en\">{esc(title)}</title>\n"
        f"{IND * 2}<verbose_name lang=\"en\">{esc(vn)}</verbose_name>\n"
        f"{IND * 2}<verbose_name_plural lang=\"en\">{esc(vp)}</verbose_name_plural>\n"
        f"{IND * 2}<conditions/>\n"
        f"{IND * 2}<questions>\n"
        + "".join(
            f"{IND * 3}<question dc:uri=\"{Q}/{q_key(sp)}\" order=\"{i}\"/>\n"
            for i, (sp, *_rest) in enumerate(members))
        + f"{IND * 2}</questions>\n"
        f"{IND * 2}<questionsets/>\n"
        f"{IND}</questionset>\n"
    ) + body


def page_xml(key, title, short, help_, question_refs, questionset_refs):
    qs = "".join(
        f"{IND * 3}<question dc:uri=\"{Q}/{u}\" order=\"{i}\"/>\n"
        for i, u in enumerate(question_refs))
    qss = "".join(
        f"{IND * 3}<questionset dc:uri=\"{Q}/{u}\" order=\"{i}\"/>\n"
        for i, u in enumerate(questionset_refs))
    return (
        f"{IND}<page dc:uri=\"{Q}/pages/{key}\">\n"
        f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
        f"{IND * 2}<uri_path>pages/{key}</uri_path>\n"
        f"{IND * 2}<is_collection>False</is_collection>\n"
        f"{IND * 2}<title lang=\"en\">{esc(title)}</title>\n"
        f"{IND * 2}<short_title lang=\"en\">{esc(short)}</short_title>\n"
        f"{IND * 2}<help lang=\"en\">{esc(help_)}</help>\n"
        f"{IND * 2}<questionsets>\n{qss}{IND * 2}</questionsets>\n"
        f"{IND * 2}<questions>\n{qs}{IND * 2}</questions>\n"
        f"{IND}</page>\n"
    )


def attribute_xml(ap):
    segs = ap.split("/")
    parent = "/".join(segs[:-1]) if len(segs) > 1 else ""
    parent_uri = f"{DOM}/{parent}" if parent else DOM
    return (
        f"{IND}<attribute dc:uri=\"{DOM}/{ap}\">\n"
        f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
        f"{IND * 2}<uri_path>domain/project/dataset/oep/{ap}</uri_path>\n"
        f"{IND * 2}<key>{segs[-1]}</key>\n"
        f"{IND * 2}<parent dc:uri=\"{parent_uri}\"/>\n"
        f"{IND}</attribute>\n"
    )


def optionset_xml():
    opts = []
    for i, val in enumerate(SKOS_ENUM):
        key = f"{OS_OPT_PREFIX}_{val.replace(':', '_')}"
        opts.append(
            f"{IND}<option dc:uri=\"{URI}/options/option/{key}\">\n"
            f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
            f"{IND * 2}<uri_path>option/{key}</uri_path>\n"
            f"{IND * 2}<key>{key}</key>\n"
            f"{IND * 2}<path>{key}</path>\n"
            f"{IND * 2}<order>{i}</order>\n"
            f"{IND * 2}<title lang=\"en\">{esc(val)}</title>\n"
            f"{IND * 2}<help lang=\"en\">SKOS mapping relation “{esc(val)}” (OEMetadata mappingRelation).</help>\n"
            f"{IND * 2}<text lang=\"en\">{esc(val)}</text>\n"
            f"{IND * 2}<additional_input/>\n"
            f"{IND}</option>\n"
        )
    listing = "".join(
        f"{IND * 3}<option dc:uri=\"{URI}/options/option/{OS_OPT_PREFIX}_{v.replace(':', '_')}\" order=\"{i}\"/>\n"
        for i, v in enumerate(SKOS_ENUM))
    return (
        f"{IND}<optionset dc:uri=\"{OS_URI}\">\n"
        f"{IND * 2}<uri_prefix>{URI}</uri_prefix>\n"
        f"{IND * 2}<uri_path>oep_skos_mapping_relations</uri_path>\n"
        f"{IND * 2}<key>oep_skos_mapping_relations</key>\n"
        f"{IND * 2}<title lang=\"en\">SKOS Mapping Relations</title>\n"
        f"{IND * 2}<dc:description xml:lang=\"en\">Controlled vocabulary of the OEMetadata isAbout/valueReference mappingRelation field (SKOS mapping properties).</dc:description>\n"
        f"{IND * 2}<provider_key></provider_key>\n"
        f"{IND * 2}<options>\n{listing}{IND * 2}</options>\n"
        f"{IND * 2}<conditions/>\n"
        f"{IND}</optionset>\n"
    ) + "".join(opts)


# ---------------------------------------------------------------- build
attr_paths = set()
sections_out = []

# page 4: context & coverage
for sp, *_ in CONTEXT_QS:
    attr_paths.add(attr_path(sp))
sections_out.append(page_xml(
    "pigeon_oep_context", "Context & Coverage", "Context",
    "General dataset context: identifier, databus id, @context, spatial "
    "coverage, reference date, version, image, languages, keywords and "
    "ontology subjects (Bronze/Silver/Gold/Platinum).",
    [q_key(sp) for sp, *_ in CONTEXT_QS],
    ["pigeon_oep_subject_set"]))
attr_paths.add("subject")
for sp in ("subject[].name", "subject[].id"):
    attr_paths.add(attr_path(sp))
sections_out.append(questionset_xml(
    "pigeon_oep_subject_set", "subject", "Subject", "subject", "subjects",
    SUBJECT_QS))

# page 5: project context
for sp, *_ in PROJECT_QS:
    attr_paths.add(attr_path(sp))
sections_out.append(page_xml(
    "pigeon_oep_project_context", "Project Context", "Project context",
    "The scientific/economic project context of the dataset (Gold; the "
    "publisher is asked on the Dataset page as a Bronze field).",
    [q_key(sp) for sp, *_ in PROJECT_QS],
    []))

# page 6: energy modules
attr_paths.add("module_energy_systems/module_description")
attr_paths.add("module_energy_systems")
sections_out.append(question_xml(
    "moduleEnergySystems.moduleDescription",
    "Please describe the energy system module. (Module)",
    "module description", "module descriptions", "textarea"))
mod_qs_refs = []
for sp, title, vn, vp, key in MODULE_TECH:
    attr_paths.add(attr_path(sp))
    attr_paths.add(attr_path(sp) + "/name")
    attr_paths.add(attr_path(sp) + "/at_id")
    mod_qs_refs.append(key)
    sections_out.append(questionset_xml(
        key, sp, title, vn, vp,
        [(sp + ".name", f"What is the name of this {vn.lower()}? (Module)",
          f"{vn.lower()} name", f"{vn.lower()} names", "text"),
         (sp + ".@id", f"What is the ontology id of this {vn.lower()}? (Module)",
          f"{vn.lower()} id", f"{vn.lower()} ids", "url")]))
for lst, title, vn, vp, key, members in [
    (None, "Measurement Data", "measurement data", "measurement data records",
     "pigeon_oep_measurement_data_set", MEASUREMENT_QS),
    (None, "Transformation Software", "transformation software",
     "transformation software records",
     "pigeon_oep_transformation_software_set", SOFTWARE_QS),
]:
    anchor = "module_measurement_data" if "measurement" in key else "module_data_transformation_software"
    attr_paths.add(anchor)
    for sp, *_ in members:
        attr_paths.add(attr_path(sp))
    mod_qs_refs.append(key)
    sections_out.append(questionset_xml(key, anchor, title, vn, vp, members))
sections_out.append(page_xml(
    "pigeon_oep_modules", "Energy Modules", "Modules",
    "The energy-domain module metadata of the OEMetadata: energy system "
    "technologies, measurement data and data transformation software "
    "(Module badge).",
    ["pigeon_oep_module_energy_systems_module_description"], mod_qs_refs))

# resource set extensions (page 3 stays; new members + nested questionsets)
for sp, *_ in RESOURCE_QS:
    attr_paths.add(attr_path(sp))
for sp, *_ in TIMESERIES_QS:
    attr_paths.add(attr_path(sp))
attr_paths.update({
    "resources/subject", "resources/subject/name", "resources/subject/id",
    "resources/temporal/timeseries",
    "resources/schema/fields/is_about",
    "resources/schema/fields/value_reference",
})
res_q_refs = [q_key(sp) for sp, *_ in RESOURCE_QS]
res_qs_refs = ["pigeon_oep_resource_subject_set", "pigeon_oep_timeseries_set"]
sections_out.append(questionset_xml(
    "pigeon_oep_resource_subject_set", "resources[].subject", "Subject",
    "subject", "subjects", RESOURCE_SUBJECT_QS))
sections_out.append(questionset_xml(
    "pigeon_oep_timeseries_set", "resources[].temporal.timeseries",
    "Timeseries", "timeseries", "timeseries", TIMESERIES_QS))

# field set extensions
for sp, *_ in FIELD_QS:
    attr_paths.add(attr_path(sp))
for sp, *_ in IS_ABOUT_QS:
    attr_paths.add(attr_path(sp))
for sp, *_ in VALUE_REFERENCE_QS:
    attr_paths.add(attr_path(sp))
sections_out.append(questionset_xml(
    "pigeon_oep_is_about_set", "resources[].schema.fields[].isAbout",
    "Is About", "isAbout concept", "isAbout concepts", IS_ABOUT_QS))
sections_out.append(questionset_xml(
    "pigeon_oep_value_reference_set",
    "resources[].schema.fields[].valueReference", "Value Reference",
    "valueReference concept", "valueReference concepts", VALUE_REFERENCE_QS))

# ---------------------------------------------------------------- patch files

# every intermediate path segment needs its own attribute element (parent
# chain convention — see embargo_period in the pre-existing subtree)
all_attr_paths = set(attr_paths)
for ap in attr_paths:
    segs = ap.split("/")
    for i in range(1, len(segs)):
        all_attr_paths.add("/".join(segs[:i]))

# do not re-emit attributes that already exist in the file
_existing = {
    a.get("{http://purl.org/dc/elements/1.1/}uri")
    for a in ET.parse(BASE / "xml/attributes.xml").getroot().iter("attribute")
}
all_attr_paths = {
    ap for ap in all_attr_paths if f"{DOM}/{ap}" not in _existing
}

# attributes.xml: append new attributes (parents first) before </rdmo>
attr_text = BASE.joinpath("xml/attributes.xml").read_text()
new_attrs = "".join(attribute_xml(ap) for ap in sorted(all_attr_paths))
attr_text = attr_text.replace("</rdmo>", new_attrs + "</rdmo>")
BASE.joinpath("xml/attributes.xml").write_text(attr_text)

# options.xml: append the SKOS optionset before </rdmo>
opt_text = BASE.joinpath("xml/options.xml").read_text()
opt_text = opt_text.replace("</rdmo>", optionset_xml() + "</rdmo>")
BASE.joinpath("xml/options.xml").write_text(opt_text)

# sections.xml: targeted patches
sec_path = BASE.joinpath("xml/sections.xml")
sec = sec_path.read_text()

# 1. section title
assert "OEP Metadata (Iron &amp; Bronze)" in sec
sec = sec.replace(
    "<title lang=\"en\">OEP Metadata (Iron &amp; Bronze)</title>",
    "<title lang=\"en\">OEP Metadata</title>")

# 2. section page list: add the three new pages after the resources page ref
old_pages = (
    "            <page dc:uri=\"https://kit.edu/terms/questions/pages/pigeon_oep_resources\" order=\"3\"/>\n"
    "        </pages>")
new_pages = (
    "            <page dc:uri=\"https://kit.edu/terms/questions/pages/pigeon_oep_resources\" order=\"3\"/>\n"
    "            <page dc:uri=\"https://kit.edu/terms/questions/pages/pigeon_oep_context\" order=\"4\"/>\n"
    "            <page dc:uri=\"https://kit.edu/terms/questions/pages/pigeon_oep_project_context\" order=\"5\"/>\n"
    "            <page dc:uri=\"https://kit.edu/terms/questions/pages/pigeon_oep_modules\" order=\"6\"/>\n"
    "        </pages>")
assert old_pages in sec
sec = sec.replace(old_pages, new_pages)

# 3. resource_set: extend questions + questionsets
old_res_q = (
    "            <question dc:uri=\"https://kit.edu/terms/questions/pigeon_oep_resource_primary_key\" order=\"6\"/>\n"
    "        </questions>")
new_res_q = old_res_q.replace("</questions>", "") + "".join(
    f"            <question dc:uri=\"{Q}/{u}\" order=\"{i + 7}\"/>\n"
    for i, u in enumerate(res_q_refs)) + "        </questions>"
assert old_res_q in sec
sec = sec.replace(old_res_q, new_res_q)

old_res_qs = (
    "            <questionset dc:uri=\"https://kit.edu/terms/questions/pigeon_oep_foreign_key_set\" order=\"3\"/>\n"
    "        </questionsets>")
new_res_qs = old_res_qs.replace("</questionsets>", "") + "".join(
    f"            <questionset dc:uri=\"{Q}/{u}\" order=\"{i + 4}\"/>\n"
    for i, u in enumerate(res_qs_refs)) + "        </questionsets>"
assert old_res_qs in sec
sec = sec.replace(old_res_qs, new_res_qs)

# 4. field_set: extend questions (currently ends at nullable order 2) + add nested sets
old_field_q = (
    "            <question dc:uri=\"https://kit.edu/terms/questions/pigeon_oep_field_nullable\" order=\"2\"/>\n"
    "        </questions>")
new_field_q = (
    "            <question dc:uri=\"https://kit.edu/terms/questions/pigeon_oep_field_nullable\" order=\"2\"/>\n"
    "            <question dc:uri=\"{Q}/pigeon_oep_resources_schema_fields_description\" order=\"3\"/>\n"
    "            <question dc:uri=\"{Q}/pigeon_oep_resources_schema_fields_unit\" order=\"4\"/>\n"
    "        </questions>").replace("{Q}", Q)
assert old_field_q in sec
sec = sec.replace(old_field_q, new_field_q)

old_field_qs = new_field_q  # the questions block we just wrote ends with </questions>
new_field_qs = (
    "        </questions>\n"
    "        <questionsets>\n"
    f"            <questionset dc:uri=\"{Q}/pigeon_oep_is_about_set\" order=\"0\"/>\n"
    f"            <questionset dc:uri=\"{Q}/pigeon_oep_value_reference_set\" order=\"1\"/>\n"
    "        </questionsets>")
assert old_field_qs in sec
sec = sec.replace(old_field_qs, new_field_qs, 1)

# 5. append all new definitions before </rdmo>
sec = sec.replace("</rdmo>", "".join(sections_out) + "</rdmo>")
sec_path.write_text(sec)

print("attributes added:", len(attr_paths))
print("questionsets added:", sum(s.count("<questionset dc:uri") - s.count("<questionset dc:uri=\"https://kit.edu/terms/questions/pages") for s in sections_out) // 1)
print("OK")
