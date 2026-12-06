"""One-off: enumerate every badged node in the OEP schema.json and diff against the current oep attribute subtree."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path("schema/source_models/pigeon/variants/oep")
RDMO_NS = "{http://rdmorganiser.org/ns/0.11}"


def local(tag):
    return tag.split("}")[-1]


schema = json.load(open(BASE / "schema/schema.json"))

props = []


def walk(node, path):
    if not isinstance(node, dict):
        return
    badge = node.get("badge")
    typ = node.get("type")
    typ = typ if isinstance(typ, str) else (",".join(typ) if isinstance(typ, list) else "")
    has_vocab = bool(node.get("enum")) or bool(node.get("const"))
    if badge and path:
        props.append((path, badge, typ, has_vocab))
    for key, val in node.items():
        if key == "properties" and isinstance(val, dict):
            for k, v in val.items():
                walk(v, f"{path}.{k}" if path else k)
        elif key == "items":
            walk(val, f"{path}[]")
        elif key in ("oneOf", "anyOf"):
            for v in val:
                walk(v, path)
        elif key in ("$defs", "definitions"):
            if isinstance(val, dict):
                for k, v in val.items():
                    walk(v, f"{path}$def:{k}" if path else f"$def:{k}")


walk(schema, "")
print(f"total badged nodes: {len(props)}")
from collections import Counter
print(Counter(b for _, b, _, _ in props))

# current oep attribute keys (strip the shared prefix)
cur = set()
for a in ET.parse(BASE / "xml/attributes.xml").getroot().iter("attribute"):
    up = a.findtext("uri_path") or ""
    prefix = "domain/project/dataset/oep/"
    if up.startswith(prefix):
        cur.add(up[len(prefix):])
print(f"current oep attribute paths: {len(cur)}")

# map schema path -> snake_case attribute key (same rule the variant used)
def to_key(p):
    p = p.replace("[]", "")
    p = p.replace("@", "at_")
    out = []
    for seg in p.split("."):
        # camelCase -> snake_case
        s = "".join(("_" + c.lower()) if c.isupper() else c for c in seg)
        s = s.replace("__", "_").strip("_")
        out.append(s)
    return "/".join(out)


print()
print("=== schema fields NOT in attributes.xml ===")
missing = []
for p, b, t, v in props:
    k = to_key(p)
    if k not in cur:
        missing.append((k, p, b, t, v))
print(f"{len(missing)} missing")
for k, p, b, t, v in missing:
    print(f"{b:9} {t:14} vocab={v} {p}  ->  {k}")
print()
print("=== attributes.xml paths not matched by schema (check) ===")
schema_keys = {to_key(p) for p, _, _, _ in props}
extra = sorted(cur - schema_keys)
for e in extra:
    print("  ", e)
