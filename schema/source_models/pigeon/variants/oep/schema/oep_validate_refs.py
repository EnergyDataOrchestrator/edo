"""One-off validation: every attribute/optionset reference in oep sections.xml resolves."""
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path("schema/source_models/pigeon/variants/oep/xml")
DC = "{http://purl.org/dc/elements/1.1/}"

attrs = {
    a.get(DC + "uri")
    for a in ET.parse(BASE / "attributes.xml").getroot().iter("attribute")
}
opts = {
    o.get(DC + "uri")
    for o in ET.parse(BASE / "options.xml").getroot().iter("optionset")
}
opts_opt = {
    o.get(DC + "uri")
    for o in ET.parse(BASE / "options.xml").getroot().iter("option")
}

root = ET.parse(BASE / "sections.xml").getroot()
missing_attr, missing_opt = [], []
seen_q, seen_qs, seen_page = set(), set(), set()
dup = []
for el in root.iter():
    if el.tag == "question":
        u = el.get(DC + "uri")
        (dup if u in seen_q else seen_q).add(u) if False else None
        if u in seen_q:
            dup.append(u)
        seen_q.add(u)
        a = el.find("attribute")
        if a is not None and a.get(DC + "uri") not in attrs:
            missing_attr.append(a.get(DC + "uri"))
        for os_ in el.findall("optionsets/optionset"):
            r = os_.get(DC + "uri")
            if r not in opts:
                missing_opt.append(r)
    elif el.tag == "questionset":
        u = el.get(DC + "uri")
        if u in seen_qs:
            dup.append(u)
        seen_qs.add(u)
        a = el.find("attribute")
        if a is not None and a.get(DC + "uri") not in attrs:
            missing_attr.append(a.get(DC + "uri"))
    elif el.tag == "page":
        u = el.get(DC + "uri")
        if u in seen_page:
            dup.append(u)
        seen_page.add(u)
    elif el.tag in ("question", "optionset"):
        pass

# references inside section/page/questionset lists must resolve to definitions
defs = seen_q | seen_qs | seen_page
missing_def = []
for el in root.iter():
    if el.tag in ("question", "questionset", "page") and el.tag != "rdmo":
        pass
for sec in root.iter("section"):
    for pg in sec.findall("pages/page"):
        if pg.get(DC + "uri") not in seen_page:
            missing_def.append("page " + pg.get(DC + "uri"))
for el in root.iter("page"):
    for q in el.findall("questions/question"):
        if q.get(DC + "uri") not in seen_q:
            missing_def.append("question " + q.get(DC + "uri"))
    for qs in el.findall("questionsets/questionset"):
        if qs.get(DC + "uri") not in seen_qs:
            missing_def.append("questionset " + qs.get(DC + "uri"))
for el in root.iter("questionset"):
    for q in el.findall("questions/question"):
        if q.get(DC + "uri") not in seen_q:
            missing_def.append("question " + q.get(DC + "uri"))
    for qs in el.findall("questionsets/questionset"):
        if qs.get(DC + "uri") not in seen_qs:
            missing_def.append("questionset " + qs.get(DC + "uri"))

# optionset listing in options.xml must resolve to option elements
missing_opt_children = []
for os_ in ET.parse(BASE / "options.xml").getroot().iter("optionset"):
    for o in os_.findall("options/option"):
        if o.get(DC + "uri") not in opts_opt:
            missing_opt_children.append(o.get(DC + "uri"))

print("duplicates:", dup or "none")
print("missing attribute defs:", missing_attr or "none")
print("missing optionsets:", missing_opt or "none")
print("missing question/page/questionset defs:", missing_def or "none")
print("optionset->option refs unresolved:", missing_opt_children or "none")
