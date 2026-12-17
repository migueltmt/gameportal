"""Parse and edit game config files generically: key=value, shell vars (LinuxGSM), XML <property>, JSON.
Every key that exists in the real file can be listed and edited; edits keep comments and layout where the format allows."""
import html
import json
import re

FORMATS = ("keyvalue", "shellvars", "xmlprops", "json")
_KV = re.compile(r"^[ \t]*([A-Za-z0-9_.\-\[\]]+)[ \t]*=[ \t]*(.*?)[ \t]*$")
_SH = re.compile(r"""^([A-Za-z_][A-Za-z0-9_]*)=("([^"\n]*)"|'([^'\n]*)'|([^\s#"']*))[ \t]*(#.*)?$""")
_XP = re.compile(r'<property\s+name="([^"]+)"\s+value="([^"]*)"')
_CM = re.compile(r"<!--.*?-->", re.S)
_NUM = re.compile(r"^-?\d+(\.\d+)?$")
SECRET = re.compile(r"pass|secret|token|rcon_?pw|private", re.I)


class SettingsError(ValueError):
    pass


def _flatten(d, prefix=""):
    for k, v in d.items():
        p = f"{prefix}{k}"
        if isinstance(v, dict):
            yield from _flatten(v, p + ".")
        elif isinstance(v, bool):
            yield p, "true" if v else "false"
        elif isinstance(v, (int, float, str)):
            yield p, str(v)


def parse(text: str, fmt: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if fmt == "json":
        try:
            data = json.loads(text)
        except ValueError as e:
            raise SettingsError("invalid json") from e
        if isinstance(data, dict):
            out.update(_flatten(data))
    elif fmt == "xmlprops":
        for m in _XP.finditer(_CM.sub("", text)):
            out.setdefault(m.group(1), html.unescape(m.group(2)))
    elif fmt == "shellvars":
        for line in text.splitlines():
            m = _SH.match(line)
            if m and "$" not in m.group(2) and m.group(1) not in out:
                out[m.group(1)] = next(g for g in (m.group(3), m.group(4), m.group(5), "") if g is not None)
    else:
        for line in text.splitlines():
            s = line.strip()
            if not s or s[0] in "#;":
                continue
            m = _KV.match(line)
            if m:
                out.setdefault(m.group(1), m.group(2))
    return out


def infer_type(key: str, value: str) -> str:
    if SECRET.search(key):
        return "password"
    if value.lower() in ("true", "false"):
        return "bool"
    if _NUM.match(value):
        return "number"
    return "text"


def _case(orig: str, new: str) -> str:
    if orig in ("True", "False"):
        return new.capitalize()
    if orig in ("TRUE", "FALSE"):
        return new.upper()
    return new


def _validate(key: str, value: str, typ: str, spec: dict | None) -> None:
    if "\n" in value or "\r" in value:
        raise SettingsError(f"bad value for {key}")
    if typ == "number":
        try:
            n = float(value)
        except ValueError:
            raise SettingsError(f"bad number for {key}")
        if spec and ((spec.get("min") is not None and n < spec["min"]) or (spec.get("max") is not None and n > spec["max"])):
            raise SettingsError(f"{key} out of range")
    elif typ == "bool" and value.lower() not in ("true", "false"):
        raise SettingsError(f"bad boolean for {key}")
    elif typ == "select" and spec and value not in [str(o) for o in spec["options"]]:
        raise SettingsError(f"bad option for {key}")


def _sub_outside_comments(text: str, rx: re.Pattern, repl) -> tuple[str, int]:
    parts, pos, n = [], 0, 0
    for c in _CM.finditer(text):
        seg, k = rx.subn(repl, text[pos:c.start()], count=1 if n == 0 else 0)
        parts += [seg, c.group(0)]
        n += k
        pos = c.end()
    seg, k = rx.subn(repl, text[pos:], count=1 if n == 0 else 0)
    return "".join(parts) + seg, n + k


def apply(text: str, fmt: str, changes: dict[str, str], specs: dict[str, dict]) -> str:
    """changes: key -> new string value. specs: curated field specs by key (type/min/max/options)."""
    current = parse(text, fmt)
    for key, raw in changes.items():
        value = str(raw).strip()
        spec = specs.get(key)
        if key not in current and not spec:
            raise SettingsError(f"unknown key {key}")
        typ = spec["type"] if spec else infer_type(key, current[key])
        if typ == "password" and value == "********":
            continue
        _validate(key, value, typ, spec)
        orig = current.get(key, "")
        if typ == "bool":
            value = _case(orig, value.lower())
        if fmt == "json":
            text = _json_set(text, key, value, typ)
            current = parse(text, fmt)
        elif fmt == "xmlprops":
            rx = re.compile(rf'(<property\s+name="{re.escape(key)}"\s+value=")[^"]*(")')
            esc = html.escape(value, quote=True)
            new, n = _sub_outside_comments(text, rx, lambda m: m.group(1) + esc + m.group(2))
            if not n:
                raise SettingsError(f"{key} not present in file")
            text = new
        elif fmt == "shellvars":
            if '"' in value or "'" in value or "$" in value or "`" in value or "\\" in value:
                raise SettingsError(f"unsupported characters in {key}")
            rx = re.compile(rf"""^{re.escape(key)}=("[^"\n]*"|'[^'\n]*'|[^\s#"']*)""", re.M)
            if not rx.search(text):
                raise SettingsError(f"{key} not present in file")
            quote = "'" if rx.search(text).group(1).startswith("'") else '"'
            text = rx.sub(lambda m: f"{key}={quote}{value}{quote}", text, count=1)
        else:
            line = f"{key}={value}"
            rx = re.compile(rf"^[ \t]*{re.escape(key)}[ \t]*=.*$", re.M)
            text = rx.sub(lambda _: line, text, count=1) if rx.search(text) else text.rstrip("\n") + "\n" + line + "\n"
    return text


def _json_set(text: str, path: str, value: str, typ: str) -> str:
    data = json.loads(text)
    node = data
    parts = path.split(".")
    for p in parts[:-1]:
        node = node.setdefault(p, {})
        if not isinstance(node, dict):
            raise SettingsError(f"cannot set {path}")
    last = parts[-1]
    old = node.get(last)
    if isinstance(old, bool) or (old is None and typ == "bool"):
        node[last] = value.lower() == "true"
    elif isinstance(old, (int, float)) or (old is None and typ == "number"):
        f = float(value)
        node[last] = int(f) if (isinstance(old, int) or old is None) and f == int(f) and "." not in value else f
    else:
        node[last] = value
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
