#!/usr/bin/env python3
"""Generate the machine config field index, or check its notes.

    python3 scripts/generate_config_index.py --rdk <rdk clone> --app <viam-app clone>
    python3 scripts/generate_config_index.py --render
    python3 scripts/generate_config_index.py --check

Generate mode rewrites data/config_fields.json: every top-level machine config
key and every field of each config block, with its JSON shape and which source
declares it. Neither source is complete on its own:

  * rdk: the JSON-tagged Go structs viam-server unmarshals (config/config.go's
    configData, resource/config.go's configData, and the per-block structs in
    RDK_BLOCKS below).
  * app: the zod schema the Viam app validates a part config against on save
    (RawPartConfigSchema in ui/src/lib/robot-config/config-schemas.ts),
    exported as JSON Schema by scripts/config_index/app_schema.mjs. Needs the
    app clone's ui/node_modules (`pnpm install --filter ui`).

It then renders the page body (see --render).

Render mode needs no clones. It rewrites
static/include/reference/generated/machine-config-fields.md, the body of
docs/reference/machine-config-fields.md, from data/config_fields.json and the
hand-written data/config_field_notes.yaml. Run it after editing a note.

Generate mode also writes static/schemas/machine-config.schema.json, published
at /schemas/machine-config.schema.json: the app's JSON Schema with the keys
only RDK or the app's Go structs declare added, and each note's meaning and
link as a `description`. Render mode refreshes those descriptions in place.

Check mode needs no clones. It compares data/config_fields.json against the
hand-written data/config_field_notes.yaml and exits 1 when a block or field has
no note, a note matches nothing, a note links to a page that doesn't exist,
or the page body is out of date. A field is covered by a note keyed by its
path (`components[].ui_folder`, `network.bind_address`, or a top-level key such
as `network`) or by a `shared:` note for its name.

Render and check need PyYAML. Model-specific `attributes` are out of scope:
they live on model pages.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

DOCS_ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS_FILE = DOCS_ROOT / "data" / "config_fields.json"
SCHEMA_FILE = DOCS_ROOT / "static" / "schemas" / "machine-config.schema.json"
SITE_URL = "https://docs.viam.com"
SCHEMA_ID = f"{SITE_URL}/schemas/machine-config.schema.json"
NOTES_FILE = DOCS_ROOT / "data" / "config_field_notes.yaml"
APP_EXPORTER = DOCS_ROOT / "scripts" / "config_index" / "app_schema.mjs"
PAGE_FILE = DOCS_ROOT / "static" / "include" / "reference" / "generated" / "machine-config-fields.md"
CONTENT_DIR = DOCS_ROOT / "docs"

# RDK package directories that config structs are read from, by Go import name.
RDK_PACKAGES = {
    "config": "config",
    "resource": "resource",
    "logging": "logging",
    "referenceframe": "referenceframe",
}

# The struct viam-server unmarshals each top-level block into. Remote and Cloud
# unmarshal through private *Data structs, so these are named, not derived.
# A top-level key with a struct type that isn't listed here is reported, so a
# new RDK block isn't silently dropped.
RDK_TOP_LEVEL = ("config", "configData")
RDK_BLOCKS = {
    "cloud": ("config", "cloudData"),
    "modules": ("config", "Module"),
    "remotes": ("config", "remoteData"),
    "components": ("resource", "configData"),
    "services": ("resource", "configData"),
    "packages": ("config", "PackageConfig"),
    "network": ("config", "NetworkConfig"),
    "auth": ("config", "AuthConfig"),
    "log": ("logging", "LoggerPatternConfig"),
    "maintenance": ("config", "MaintenanceConfig"),
    "jobs": ("config", "JobConfig"),
    "tracing": ("config", "TracingConfig"),
}
# Fields RDK reads only through a custom UnmarshalJSON, so they have no struct
# tag: the legacy `namespace` + `type` form of a resource's `api`.
RDK_UNTAGGED_FIELDS = {
    "components": {"namespace": "string", "type": "string"},
    "services": {"namespace": "string", "type": "string"},
}
# Fields whose contents depend on the model. The app schema types a few known
# keys of a service's attributes, which would read as the whole shape.
MODEL_SPECIFIC = {"attributes"}
# Top-level keys the app reads from a part config outside its zod schema, as Go
# structs in the app repo. viam-server doesn't read these.
APP_GO_PACKAGES = {"data": "data"}
APP_GO_BLOCKS = {
    "access_policy": ("data", "AccessPolicy"),
}
# Top-level keys whose RDK type lives outside the RDK repo (processes are
# goutils' pexec.ProcessConfig). Their fields come from the app schema only.
RDK_EXTERNAL_BLOCKS = {"processes"}

GO_SCALARS = {
    "string": "string",
    "bool": "boolean",
    "float32": "number",
    "float64": "number",
    "any": "any",
    "interface{}": "any",
}
# Named Go types whose JSON form is simpler than their Go type.
GO_NAMED = {
    "goutils.Duration": "string (duration)",
    "time.Duration": "integer (nanoseconds)",
    "API": "string",
    "resource.API": "string",
    "Model": "string",
    "resource.Model": "string",
    "ModuleType": "string",
    "PackageType": "string",
    "utils.AttributeMap": "object",
    "rutils.AttributeMap": "object",
}


# ---------------------------------------------------------------- RDK structs

def _strip_comments(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def parse_go_structs(pkg_dir):
    """Return {struct name: [(json name or None if embedded, go type)]}."""
    structs = {}
    for path in sorted(pkg_dir.glob("*.go")):
        if path.name.endswith("_test.go"):
            continue
        src = _strip_comments(path.read_text(encoding="utf-8"))
        for m in re.finditer(r"^type (\w+) struct \{\n(.*?)^\}", src, flags=re.S | re.M):
            fields = []
            depth = 0
            for line in m.group(2).splitlines():
                line = line.strip()
                if not line:
                    continue
                # Skip the body of an inline anonymous struct.
                if depth or line.endswith("struct {"):
                    depth += line.count("{") - line.count("}")
                    continue
                tag = re.search(r"`[^`]*json:\"([^\"]*)\"[^`]*`", line)
                decl = re.sub(r"`.*`", "", line).strip()
                parts = decl.split(None, 1)
                if len(parts) == 1:
                    # Embedded struct: its fields are inlined unless tagged.
                    if not tag:
                        fields.append((None, parts[0].lstrip("*")))
                    continue
                if not tag:
                    continue
                json_name = tag.group(1).split(",")[0]
                if json_name in ("-", ""):
                    continue
                fields.append((json_name, parts[1].strip()))
            structs[m.group(1)] = fields
    return structs


class GoRepo:
    """JSON-tagged structs in one Go repo, by package directory."""

    def __init__(self, root, packages, label):
        self.root = pathlib.Path(root)
        self.packages = packages
        self.label = label
        self._pkgs = {}

    def structs(self, pkg):
        if pkg not in self._pkgs:
            pkg_dir = self.root / self.packages[pkg]
            if not pkg_dir.is_dir():
                sys.exit(f"error: {pkg_dir} not found; is --{self.label} a {self.label} clone?")
            self._pkgs[pkg] = parse_go_structs(pkg_dir)
        return self._pkgs[pkg]

    def fields(self, pkg, name):
        """Return [(json name, go type, pkg)] with embedded structs inlined."""
        structs = self.structs(pkg)
        if name not in structs:
            sys.exit(f"error: struct {pkg}.{name} not found in {self.label}; update the block map")
        out = []
        for json_name, go_type in structs[name]:
            if json_name is None:
                epkg, ename = self._qualify(pkg, go_type)
                if epkg:
                    out.extend(self.fields(epkg, ename))
                continue
            out.append((json_name, go_type, pkg))
        return out

    def _qualify(self, pkg, go_type):
        if "." in go_type:
            qual, name = go_type.split(".", 1)
            return (qual if qual in self.packages else None), name
        return pkg, go_type

    def shape(self, go_type, pkg, depth=0):
        t = go_type.strip()
        if t.startswith("*"):
            return self.shape(t[1:], pkg, depth)
        if t.startswith("[]"):
            return "array of " + self.shape(t[2:], pkg, depth)
        if t.startswith("map["):
            return "object"
        if t in GO_SCALARS:
            return GO_SCALARS[t]
        if re.fullmatch(r"u?int\d*", t):
            return "integer"
        if t in GO_NAMED:
            return GO_NAMED[t]
        qpkg, name = self._qualify(pkg, t)
        if qpkg and name in self.structs(qpkg):
            if depth > 0:
                return "object"
            keys = [f for f, _, _ in self.fields(qpkg, name)]
            return _object_shape(keys)
        return "object" if name[:1].isupper() else "any"


GO_NAMED_SCHEMA = {
    "goutils.Duration": {"type": "string", "description": "Go duration string, such as `10s`."},
    "time.Duration": {"type": "integer"},
    "API": {"type": "string"},
    "resource.API": {"type": "string"},
    "Model": {"type": "string"},
    "resource.Model": {"type": "string"},
    "ModuleType": {"type": "string"},
    "PackageType": {"type": "string"},
    "utils.AttributeMap": {"type": "object"},
    "rutils.AttributeMap": {"type": "object"},
}


def go_json_schema(repo, go_type, pkg, seen=()):
    """JSON Schema for a Go type. Permissive: unknown keys are allowed."""
    t = go_type.strip()
    if t.startswith("*"):
        return go_json_schema(repo, t[1:], pkg, seen)
    if t.startswith("[]"):
        return {"type": "array", "items": go_json_schema(repo, t[2:], pkg, seen)}
    if t.startswith("map["):
        return {"type": "object"}
    if t in ("string",):
        return {"type": "string"}
    if t == "bool":
        return {"type": "boolean"}
    if t in ("float32", "float64"):
        return {"type": "number"}
    if re.fullmatch(r"u?int\d*", t):
        return {"type": "integer"}
    if t in GO_NAMED_SCHEMA:
        return dict(GO_NAMED_SCHEMA[t])
    qpkg, name = repo._qualify(pkg, t)
    if qpkg and name in repo.structs(qpkg) and (qpkg, name) not in seen:
        return struct_json_schema(repo, qpkg, name, seen)
    return {}


def struct_json_schema(repo, pkg, name, seen=()):
    seen = seen + ((pkg, name),)
    return {
        "type": "object",
        "properties": {f: go_json_schema(repo, t, p, seen) for f, t, p in repo.fields(pkg, name)},
    }


def _object_shape(keys):
    if not keys:
        return "object"
    shown = keys[:6]
    more = ", ..." if len(keys) > len(shown) else ""
    return "{" + ", ".join(shown) + more + "}"


def rdk_config(rdk):
    """Return {"top_level": {key: shape}, "blocks": {block: {field: shape}}}."""
    top, blocks = {}, {}
    for key, go_type, pkg in rdk.fields(*RDK_TOP_LEVEL):
        top[key] = rdk.shape(go_type, pkg)
        if key in RDK_BLOCKS:
            bpkg, bname = RDK_BLOCKS[key]
            blocks[key] = {f: rdk.shape(t, p) for f, t, p in rdk.fields(bpkg, bname)}
            blocks[key].update(RDK_UNTAGGED_FIELDS.get(key, {}))
        elif key not in RDK_EXTERNAL_BLOCKS and top[key] not in (
            "string", "boolean", "integer", "number", "any"
        ) and not top[key].startswith("array of string"):
            print(f"warning: rdk top-level key {key!r} ({go_type}) is a struct "
                  "but isn't in RDK_BLOCKS; its fields are not indexed", file=sys.stderr)
    return {"top_level": top, "blocks": blocks}


def git_head(path):
    try:
        return subprocess.run(
            ["git", "-C", str(path), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


# ---------------------------------------------------------------- app schema

def app_schema(app_root):
    proc = subprocess.run(
        ["node", str(APP_EXPORTER), str(app_root)], capture_output=True, text=True
    )
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr)
        sys.exit("error: app schema export failed")
    return json.loads(proc.stdout)


def _alternatives(s):
    for k in ("anyOf", "oneOf"):
        if k in s:
            return s[k]
    return None


def _object_props(s):
    """Merge properties across union branches; required only if in every branch."""
    alts = _alternatives(s)
    if alts:
        objs = [a for a in alts if a.get("type") == "object" or "properties" in a or _alternatives(a)]
        merged, required = {}, None
        for a in objs:
            props, req = _object_props(a)
            for k, v in props.items():
                merged.setdefault(k, []).append(v)
            required = req if required is None else required & req
        # A field declared differently by two branches (a discriminator such as
        # a module's `type`) becomes a union of its declarations.
        merged = {k: v[0] if len(v) == 1 else {"anyOf": v} for k, v in merged.items()}
        return merged, required or set()
    return s.get("properties", {}), set(s.get("required", []))


def json_shape(s, depth=0):
    if not s:
        return "any"
    alts = _alternatives(s)
    if alts:
        shapes = []
        for a in alts:
            sh = json_shape(a, depth)
            if sh not in shapes:
                shapes.append(sh)
        if all(a.get("type") == "object" or "properties" in a for a in alts) and depth == 0:
            props, _ = _object_props(s)
            return _object_shape(list(props))
        return " or ".join(shapes)
    if "const" in s:
        return json.dumps(s["const"])
    if "enum" in s:
        vals = [json.dumps(v) for v in s["enum"]]
        return " | ".join(vals) if len(vals) <= 6 else f"{s.get('type', 'string')} (one of {len(vals)} values)"
    t = s.get("type")
    if isinstance(t, list):
        return " or ".join(t)
    if t == "array":
        return "array of " + json_shape(s.get("items", {}), depth + 1)
    if t == "object" or "properties" in s:
        props = list(s.get("properties", {}))
        if props and depth == 0:
            return _object_shape(props)
        return "object"
    return t or "any"


def app_config(schema, app_go):
    top, blocks, required = {}, {}, {}
    for key, (pkg, name) in APP_GO_BLOCKS.items():
        fields = {f: app_go.shape(t, p) for f, t, p in app_go.fields(pkg, name)}
        top[key] = _object_shape(list(fields))
        blocks[key] = fields
    for key, s in schema.get("properties", {}).items():
        top[key] = json_shape(s)
        item = s.get("items", s) if s.get("type") == "array" else s
        props, req = _object_props(item)
        if props:
            blocks[key] = {f: json_shape(v) for f, v in props.items()}
            required[key] = req
    return {"top_level": top, "blocks": blocks, "required": required}


# ---------------------------------------------------------------- merge

def merge(rdk, app):
    """Combine both sources. App shapes win: they describe the JSON directly."""
    top_keys = list(dict.fromkeys(list(rdk["top_level"]) + list(app["top_level"])))
    top_level = []
    for k in top_keys:
        sources = [n for n, src in (("app", app), ("rdk", rdk)) if k in src["top_level"]]
        shape = app["top_level"].get(k) or rdk["top_level"][k]
        top_level.append({"name": k, "shape": shape, "sources": sources})

    blocks = []
    for k in top_keys:
        r = rdk["blocks"].get(k, {})
        a = app["blocks"].get(k, {})
        if not r and not a:
            continue
        repeated = next(e["shape"] for e in top_level if e["name"] == k).startswith("array of")
        fields = []
        for f in list(dict.fromkeys(list(a) + list(r))):
            sources = [n for n, src in (("app", a), ("rdk", r)) if f in src]
            shape = "object" if f in MODEL_SPECIFIC else a.get(f) or r[f]
            entry = {"name": f, "shape": shape, "sources": sources}
            if f in app["required"].get(k, set()):
                entry["required_by_app"] = True
            fields.append(entry)
        blocks.append({"key": k, "repeated": repeated, "fields": fields})
    return top_level, blocks


def field_path(block, field):
    return f"{block['key']}[].{field}" if block["repeated"] else f"{block['key']}.{field}"


# ---------------------------------------------------------------- render
#
# The page body, static/include/reference/generated/machine-config-fields.md,
# is included into docs/reference/machine-config-fields.md with readfile. Each
# H2 section is kept short on purpose: docs search returns passages of at most
# 1,500 characters, so a field listed far down a long section is invisible to
# the in-app assistant. Fields many blocks share get their own H3s under "Fields
# many blocks accept"; block sections name them in one line instead.

STATUS_TAG = {"cloud": "set by Viam, don't edit", "deprecated": "deprecated", "legacy": "legacy form"}
BLOCK_STATUS = {
    "cloud": "Viam sets every field in this block. Don't set them by hand.",
    "deprecated": "This block is deprecated.",
    "legacy": "This block is a legacy form.",
}


def load_notes():
    import yaml  # render and check need PyYAML; nothing else does

    return yaml.safe_load(NOTES_FILE.read_text(encoding="utf-8")) or {}


def page_url(link):
    """Turn a note's link (a docs/ file path, optional #anchor) into the page's
    URL. Raises ValueError when the file doesn't exist, so a dead link fails
    render and check. Anchors aren't checked."""
    path, _, anchor = link.partition("#")
    f = CONTENT_DIR / path
    if not f.is_file():
        raise ValueError(f"link {link!r}: docs/{path} doesn't exist")
    head = f.read_text(encoding="utf-8").split("\n---", 1)[0]
    m = re.search(r"^url:\s*[\"']?([^\"'\s]+)", head, re.M)
    if m:
        url = m.group(1)
    else:
        rel = re.sub(r"(^|/)(_?index)\.md$", r"\1", path)
        rel = re.sub(r"\.md$", "/", rel)
        url = "/" + rel
    return url + (f"#{anchor}" if anchor else "")


def _details(link):
    return f" [Details]({page_url(link)})." if link else ""


def _line(field, note, block_status=None):
    tags = [f"`{field['shape']}`"]
    if field.get("required_by_app"):
        tags.append("required")
    if "rdk" not in field.get("sources", []) and (note.get("status") or block_status) != "deprecated":
        tags.append("not read by `viam-server`")
    if note.get("status"):
        tags.append(STATUS_TAG[note["status"]])
    meaning = note.get("meaning") or "Not yet described."
    return f"- `{field['name']}` ({'; '.join(tags)}): {meaning}{_details(note.get('link'))}"


def render(data, notes):
    field_notes = notes.get("fields") or {}
    shared = notes.get("shared") or {}
    block_notes = notes.get("blocks") or {}
    by_key = {b["key"]: b for b in data["blocks"]}
    order = [k for k in notes.get("order") or [] if k in by_key]
    order += [b["key"] for b in data["blocks"] if b["key"] not in order]

    shared_blocks = {}
    for k in order:
        for f in by_key[k]["fields"]:
            if f["name"] in shared:
                shared_blocks.setdefault(f["name"], []).append(k)

    out = [
        "<!-- Generated by scripts/generate_config_index.py from data/config_fields.json",
        "     and data/config_field_notes.yaml. Don't edit by hand: edit the notes and run",
        "     python3 scripts/generate_config_index.py --render -->",
        "",
        "## Fields many blocks accept",
        "",
        "These fields mean the same thing in every block that accepts them.",
        "",
    ]
    for name in sorted(shared):
        n = shared[name] or {}
        shape = next((f["shape"] for b in data["blocks"] for f in b["fields"] if f["name"] == name), "")
        accepted = ", ".join(f"`{k}`" for k in shared_blocks.get(name, []))
        out += [f"### `{name}`", "", f"Shape: `{shape}`. Accepted by: {accepted}.", "",
                f"{n.get('meaning') or 'Not yet described.'}{_details(n.get('link'))}", ""]

    out += ["## Top-level keys", "",
            "A machine part's config is a JSON object with these keys. "
            "Blocks with fields are described in their own sections.", ""]
    for e in data["top_level"]:
        if e["name"] in by_key:
            bn = block_notes.get(e["name"]) or {}
            title = (bn.get("title") or e["name"]).strip()
            f = dict(e, shape="object") if e["shape"].startswith("{") else e
            out.append(_line(f, {"meaning": f"See [{title}](#{e['name']}).", "status": bn.get("status")}))
        else:
            out.append(_line(e, field_notes.get(e["name"]) or {}))
    out.append("")

    for k in order:
        b = by_key[k]
        bn = block_notes.get(k) or {}
        status = bn.get("status")
        out += [f"## {bn.get('title') or k} (`{k}`) {{#{k}}}", ""]
        if bn.get("intro"):
            out += [f"{bn['intro']}{_details(bn.get('link'))}", ""]
        if status:
            out += [BLOCK_STATUS[status], ""]
        grouped = {f for g in bn.get("groups") or [] for f in g.get("fields") or []}
        own, lines, shared_here = [], {}, []
        for f in b["fields"]:
            n = field_notes.get(field_path(b, f["name"]))
            if f["name"] in shared and not n:
                shared_here.append(f"[`{f['name']}`](#{f['name']})")
                continue
            n = dict(n or {})
            if status and n.get("status") == status:
                n["status"] = None  # stated once for the whole block, above
            lines[f["name"]] = _line(f, n, status)
            if f["name"] not in grouped:
                own.append(lines[f["name"]])
        intro = f"Each entry in `{k}`" if b["repeated"] else f"The `{k}` object"
        out += [f"{intro} accepts:", ""] + own
        if shared_here:
            out += ["", f"Also accepts the shared fields {', '.join(shared_here)}."]
        out.append("")
        for g in bn.get("groups") or []:
            out += [f"### {g['title']}", ""]
            if g.get("intro"):
                out += [g["intro"], ""]
            out += [lines[f] for f in g.get("fields") or [] if f in lines]
            out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def write_page():
    data = json.loads(FIELDS_FILE.read_text(encoding="utf-8"))
    PAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    PAGE_FILE.write_text(render(data, load_notes()), encoding="utf-8")
    print(f"wrote {PAGE_FILE.relative_to(DOCS_ROOT)}")


def _schema_description(note):
    """A note as a JSON Schema description: its meaning, then its docs URL."""
    out = note.get("meaning") or ""
    if note.get("link"):
        out = f"{out} See {SITE_URL}{page_url(note['link'])}".strip()
    return out


def describe_schema(schema, data, notes):
    """Set the schema's top-level description and a description on every
    top-level key and block field, from the notes. Overwrites what's there, so
    running it again on its own output changes nothing."""
    field_notes = notes.get("fields") or {}
    shared = notes.get("shared") or {}
    block_notes = notes.get("blocks") or {}
    by_key = {b["key"]: b for b in data["blocks"]}
    schema["description"] = (
        f"Generated from the configuration code of viam-server and the Viam app; see "
        f"{SITE_URL}/reference/machine-config-fields/. Describes what the Viam app accepts when it "
        "saves a part config: keys it doesn't list are allowed, `attributes` depend on the model, "
        "and viam-server accepts some values the app rejects (for example a local module without `type`)."
    )
    props = schema.setdefault("properties", {})
    for e in data["top_level"]:
        key = e["name"]
        b = by_key.get(key)
        if b:
            bn = block_notes.get(key) or {}
            note = {"meaning": bn.get("intro"), "link": bn.get("link")}
        else:
            note = field_notes.get(key) or {}
        prop = props.setdefault(key, {})
        prop["description"] = _schema_description(note)
        if not b:
            continue
        target = prop.setdefault("items", {}) if b["repeated"] else prop
        fprops = target.setdefault("properties", {})
        for f in b["fields"]:
            n = field_notes.get(field_path(b, f["name"])) or shared.get(f["name"]) or {}
            fprops.setdefault(f["name"], {})["description"] = _schema_description(n)
    return schema


def schema_text(schema):
    return json.dumps(schema, indent=2) + "\n"


def write_schema(schema=None):
    """Write the published schema with descriptions from the notes. Without a
    schema, refresh the descriptions of the committed one."""
    if schema is None:
        schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
    data = json.loads(FIELDS_FILE.read_text(encoding="utf-8"))
    SCHEMA_FILE.parent.mkdir(parents=True, exist_ok=True)
    SCHEMA_FILE.write_text(schema_text(describe_schema(schema, data, load_notes())), encoding="utf-8")
    print(f"wrote {SCHEMA_FILE.relative_to(DOCS_ROOT)}")


# ---------------------------------------------------------------- check

def check():
    data = json.loads(FIELDS_FILE.read_text(encoding="utf-8"))
    notes = load_notes()
    shared = notes.get("shared") or {}
    fields = notes.get("fields") or {}
    block_notes = notes.get("blocks") or {}
    problems = []

    block_keys = {b["key"] for b in data["blocks"]}
    paths = set()
    for e in data["top_level"]:
        if e["name"] in block_keys:
            # A block's own section describes it, from its blocks: entry.
            if e["name"] in fields:
                problems.append(f"top-level key {e['name']!r} is a block: describe it in blocks:, not fields:")
            continue
        paths.add(e["name"])
        if e["name"] not in fields:
            problems.append(f"top-level key {e['name']!r} has no note in fields:")
    names = set()
    for b in data["blocks"]:
        if b["key"] not in block_notes:
            problems.append(f"block {b['key']!r} has no entry in blocks:")
        for f in b["fields"]:
            p = field_path(b, f["name"])
            paths.add(p)
            names.add(f["name"])
            if p not in fields and f["name"] not in shared:
                problems.append(f"field {p!r} has no note in fields: or shared:")
    for p in fields:
        if p not in paths:
            problems.append(f"note {p!r} in fields: matches no field")
    for n in shared:
        if n not in names:
            problems.append(f"note {n!r} in shared: matches no field name")
    for k, bn in block_notes.items():
        block = next((b for b in data["blocks"] if b["key"] == k), None)
        if block is None:
            problems.append(f"block note {k!r} matches no block")
            continue
        block_fields = {f["name"] for f in block["fields"]}
        for g in bn.get("groups") or []:
            for f in g.get("fields") or []:
                if f not in block_fields:
                    problems.append(f"group {g.get('title')!r} in block {k!r} names unknown field {f!r}")
    links = [n.get("link") for n in list(fields.values()) + list(shared.values()) + list(block_notes.values()) if n]
    for link in filter(None, links):
        try:
            page_url(link)
        except ValueError as e:
            problems.append(str(e))
    if not problems:
        current = PAGE_FILE.read_text(encoding="utf-8") if PAGE_FILE.exists() else ""
        if render(data, notes) != current:
            problems.append(f"{PAGE_FILE.relative_to(DOCS_ROOT)} is out of date: run with --render")
        committed = SCHEMA_FILE.read_text(encoding="utf-8") if SCHEMA_FILE.exists() else "{}"
        if schema_text(describe_schema(json.loads(committed), data, notes)) != committed:
            problems.append(f"{SCHEMA_FILE.relative_to(DOCS_ROOT)} descriptions are out of date: run with --render")
    for line in problems:
        print(line)
    if problems:
        print(f"{len(problems)} problem(s); edit {NOTES_FILE.relative_to(DOCS_ROOT)}", file=sys.stderr)
        return 1
    print("config field notes match data/config_fields.json")
    return 0


def build_schema(rdk, app_schema_doc, app_go):
    """The app's part config JSON Schema, plus what only RDK or app Go structs declare.

    Permissive like the app's schema: keys it doesn't list are allowed. For an
    array block whose items are a union (modules, fragment imports), every
    field is also listed in an outer `properties` so tools can describe it;
    that adds no constraint.
    """
    import copy

    schema = copy.deepcopy(app_schema_doc)
    props = schema.setdefault("properties", {})
    for key, go_type, pkg in rdk.fields(*RDK_TOP_LEVEL):
        if key in RDK_BLOCKS:
            bpkg, bname = RDK_BLOCKS[key]
            rdk_item = struct_json_schema(rdk, bpkg, bname)
            for f, sh in RDK_UNTAGGED_FIELDS.get(key, {}).items():
                rdk_item["properties"].setdefault(f, {"type": "string"})
        else:
            rdk_item = None
        if key not in props:
            if rdk_item is not None:
                props[key] = {"type": "array", "items": rdk_item} if go_type.startswith("[]") else rdk_item
            else:
                props[key] = go_json_schema(rdk, go_type, pkg)
            continue
        if rdk_item is None:
            continue
        target = props[key].get("items", props[key]) if props[key].get("type") == "array" else props[key]
        if _alternatives(target):
            outer = target.setdefault("properties", {})
            branch_props, _ = _object_props(target)
            for f in branch_props:
                outer.setdefault(f, {})
        else:
            outer = target.setdefault("properties", {})
        for f, sub in rdk_item["properties"].items():
            outer.setdefault(f, sub)
    for key, (pkg, name) in APP_GO_BLOCKS.items():
        props.setdefault(key, struct_json_schema(app_go, pkg, name))
    out = {
        "$schema": schema.pop("$schema", "https://json-schema.org/draft/2020-12/schema"),
        "$id": SCHEMA_ID,
        "title": "Viam machine part configuration",
    }
    out.update(schema)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rdk", help="path to a viamrobotics/rdk clone")
    ap.add_argument("--app", help="path to a viamrobotics/app clone with ui/node_modules installed")
    ap.add_argument("--render", action="store_true", help="rewrite the page body from the committed field index and notes")
    ap.add_argument("--check", action="store_true", help="check notes and the page body against the committed field index")
    args = ap.parse_args()

    if args.check:
        return check()
    if args.render:
        write_page()
        write_schema()
        return 0
    if not (args.rdk and args.app):
        ap.error("generate mode needs both --rdk and --app (or use --render or --check)")

    rdk = GoRepo(args.rdk, RDK_PACKAGES, "rdk")
    app_go = GoRepo(args.app, APP_GO_PACKAGES, "app")
    app_doc = app_schema(args.app)
    top_level, blocks = merge(rdk_config(rdk), app_config(app_doc, app_go))
    out = {
        "_generated_by": "scripts/generate_config_index.py; do not edit by hand",
        "sources": {"rdk": git_head(args.rdk), "app": git_head(args.app)},
        "top_level": top_level,
        "blocks": blocks,
    }
    FIELDS_FILE.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    n = sum(len(b["fields"]) for b in blocks)
    print(f"wrote {FIELDS_FILE.relative_to(DOCS_ROOT)}: {len(top_level)} top-level keys, "
          f"{len(blocks)} blocks, {n} block fields")
    write_page()
    write_schema(build_schema(rdk, app_doc, app_go))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as e:  # a note's dead link, raised by page_url
        sys.exit(f"error: {e}")
