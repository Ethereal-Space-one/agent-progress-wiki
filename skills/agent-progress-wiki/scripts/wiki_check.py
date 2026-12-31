#!/usr/bin/env python3
"""Read-only check for the documented version-1 index and visible catalog table."""
import argparse
from html.entities import html5
from pathlib import Path, PurePosixPath
import json
import re
import sys
from urllib.parse import unquote, urlsplit

ID_HEADERS = {"id", "artifact id", "产物 id", "产物id"}
LINK = re.compile(r'(?<!!)\[([^\[\]]+)\](?:\((?:<([^>]+)>|([^\s()]+))\)|\[([^\[\]]*)\])')
DEF = re.compile(r'^ {0,3}\[([^\[\]]+)\]:[ \t]*(?:<([^>]+)>|(\S+))[ \t]*$')
RAW_HTML = re.compile(r"<(?:[!?]|/?[A-Za-z][A-Za-z0-9-]*(?=[\s/>]|$))")
MASK = "\x00"
CODE_ID = "\x01"
RULE = re.compile(r':?-{3,}:?')
ENTITY = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]*);")
INDENTED = re.compile(r"^(?: {4}| {0,3}\t)")
UNESCAPED_PIPE = re.compile(r"(?<!\\)(?:\\\\)*\|")
LINK_SEPARATOR = re.compile(r"[ \t]*(?:[,;，；、][ \t]*|[ \t]+)")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def mapping(x, name):
    require(isinstance(x, dict), name + " must be an object")
    return x


def unique(items):
    out = {}
    for key, value in items:
        require(key not in out, "duplicate JSON field: " + key)
        out[key] = value
    return out


def text(path):
    require(path.is_file(), "missing file: " + path.name)
    require(path.stat().st_size <= 4 * 1024 * 1024, "index/catalog exceeds 4 MiB")
    body = path.read_text(encoding="utf-8-sig")
    require(MASK not in body and CODE_ID not in body, "unexpected control character")
    return body


def local(root, parent, value):
    require(isinstance(value, str) and value and not any(x in value for x in (MASK, CODE_ID, "\\"))
            and not PurePosixPath(value).is_absolute(), "expected a relative path: " + repr(value))
    path = (parent / value).resolve()
    require(path == root or root in path.parents, "path leaves wiki root: " + value)
    return path


def target(root, parent, url):
    require(isinstance(url, str) and url and MASK not in url and CODE_ID not in url, "invalid link")
    u = urlsplit(url)
    if u.scheme in ("http", "https") and u.netloc:
        return ("url", url)
    require(not u.scheme and not u.netloc and u.path and not u.query, "unsupported link: " + url)
    return ("path", local(root, parent, unquote(u.path)))


def physical_lines(md):
    # Markdown physical lines end only at CRLF, CR, or LF. Unicode space
    # characters (including VT/FF) are not invisible paragraph separators.
    return re.split(r"\r\n|\r|\n", md)


def visible_lines(md):
    # Mask comments, fences and indented examples before looking for real tables/definitions.
    result, fence, comment = [], None, False
    for line in physical_lines(md):
        if fence:
            if re.fullmatch(r' {0,3}' + re.escape(fence[0]) + '{' + str(len(fence)) + r',}[ \t]*', line):
                fence = None
            result.append(""); continue
        if not comment:
            if INDENTED.match(line):
                result.append(""); continue
            match = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
            if match:
                fence = match[1]; result.append(""); continue
        # Code spans cannot open HTML comments; replace escaped punctuation with inert characters.
        i, chars = 0, [MASK] if comment else []
        while i < len(line):
            if comment:
                end = line.find("-->", i)
                if end < 0: break
                i, comment = end + 3, False
            elif line.startswith("<!--", i):
                # Discard comment content, but never join tokens across its boundary.
                chars.append(MASK)
                i, comment = i + 4, True
            elif line[i] == "\\" and i + 1 < len(line):
                chars.append(MASK); i += 2
            elif line[i] == "`":
                end = i + 1
                while end < len(line) and line[end] == "`": end += 1
                ticks = line[i:end]
                endmatch = re.search(r'(?<!`)' + ticks + r'(?!`)', line[end:])
                if not endmatch:
                    chars.append(ticks); i = end; continue
                value = line[end:end+endmatch.start()]
                chars.append(CODE_ID + value + CODE_ID if re.fullmatch(r'[\w.-]+', value) else MASK)
                i = end + endmatch.end()
            else:
                chars.append(line[i]); i += 1
        result.append("".join(chars))
    return result


def cells(line):
    line = line.strip(" \t")
    if "|" not in line: return []
    return [c.strip(" \t") for c in line.removeprefix("|").removesuffix("|").split("|")]


def normal_label(label):
    require(MASK not in label and CODE_ID not in label, "unsupported reference label")
    return " ".join(label.split()).casefold()


def markdown_destination(dest):
    """Decode complete CommonMark character references, once, before URL parsing."""
    def decode(match):
        ref = match[0][1:]
        if not ref.startswith("#"):
            return html5.get(ref, match[0])
        digits = ref[1:-1]
        value = int(digits[1:], 16) if digits.startswith(("x", "X")) else int(digits)
        # Invalid or non-printable references require manual review rather than
        # comparing a path that a Markdown renderer may replace differently.
        require(0x20 <= value <= 0x10FFFF and not (0x7F <= value <= 0x9F)
                and not (0xD800 <= value <= 0xDFFF),
                "unsupported numeric character reference in link")
        return chr(value)
    result = ENTITY.sub(decode, dest)
    require(not any(ord(c) < 32 or 0x7F <= ord(c) <= 0x9F for c in result),
            "unsupported control character in link")
    return result


def cell_links(cell, defs):
    """Consume the entire cell; never search for links inside another token."""
    src = cell.strip(" \t" + MASK)
    if not src: return []
    require("![" not in src and not re.search(r"\[[^\]\n]*\[", src),
            "image or nested brackets need manual review")
    links, i = [], 0
    while i < len(src):
        link = LINK.match(src, i)
        if not link:
            return []
        links.append(link)
        i = link.end()
        if i == len(src):
            break
        sep = LINK_SEPARATOR.match(src, i)
        if not sep or sep.end() == len(src):
            return []
        i = sep.end()
    refs = []
    for link in links:
        dest = link[2] or link[3]
        if dest is None:
            label = normal_label(link[4] or link[1])
            require(label in defs, "undefined reference: " + label)
            dest = defs[label]
        refs.append(markdown_destination(dest))
    return refs


def role_column(headers, english, chinese):
    matches = [i for i, header in enumerate(headers)
               if header.casefold() in (english.casefold(), chinese)]
    require(len(matches) == 1,
            f"expected one {english}/{chinese} column; custom tables need manual review")
    return matches[0]


def check_pipe_shape(line, original):
    # A GFM table splits unescaped pipes before interpreting inline code or
    # comments. Never silently remove a structural separator when masking
    # examples. Escaped pipes are literal text and need not form a cell.
    require(line.count("|") == len(UNESCAPED_PIPE.findall(original)),
            "masked or indented pipe in catalog; escape literal pipes or insert a blank line before separate examples")


def visible_rows(lines, original):
    defs, last_definition = {}, -2
    for i, line in enumerate(lines):
        match = DEF.fullmatch(line)
        at_block_start = i == 0 or not original[i-1].strip(" \t") or last_definition == i - 1
        if match and at_block_start and MASK not in line and CODE_ID not in line:
            defs.setdefault(normal_label(match[1]), match[2] or match[3])
            last_definition = i
        # Angle-wrapped destinations are plain Markdown, not HTML. Mask just
        # those captures; inspect all remaining text, including table cells.
        angles = [link.span(2) for link in LINK.finditer(line) if link[2] is not None]
        if match and match[2] is not None and at_block_start:
            angles.append(match.span(2))
        for left, right in sorted(set(angles), reverse=True):
            line = line[:left-1] + MASK + line[right+1:]
        require(not RAW_HTML.search(line), "raw HTML needs manual review")
    found, rows, i = False, {}, 0
    while i + 1 < len(lines):
        headers, div = cells(lines[i]), cells(lines[i+1])
        start = i
        i += 1
        if (not headers or headers[0].casefold() not in ID_HEADERS
                or not div or not all(RULE.fullmatch(x) for x in div)):
            continue
        # A masked separator can make a real table look like a malformed
        # header with too few columns. Reject ambiguous catalog syntax before
        # skipping unequal shapes, even if another catalog appears later.
        check_pipe_shape(lines[start], original[start])
        check_pipe_shape(lines[start+1], original[start+1])
        if len(headers) != len(div):
            continue
        # A pipe table cannot interrupt an ordinary paragraph. In particular,
        # a multi-line inline code span can contain a whole fake catalog whose
        # links are not clickable. Keep ordinary standalone tables and ATX
        # headings; require a blank line for other preceding block syntax.
        require(start == 0 or not original[start-1].strip(" \t")
                or re.fullmatch(r" {0,3}#{1,6}(?:[ \t]+.*)?", lines[start-1]),
                "artifact table needs a standalone block; insert a blank line before it or review manually")
        original_col = role_column(headers, "Original", "原件")
        evidence_col = role_column(headers, "Evidence", "证据")
        found = True; i += 1
        while i < len(lines):
            check_pipe_shape(lines[i], original[i])
            row = cells(lines[i])
            if not row: break
            i += 1
            require(len(row) == len(headers), "unsupported catalog row shape")
            key = row[0]
            if key.startswith(CODE_ID) and key.endswith(CODE_ID):
                key = key[1:-1]
            require(MASK not in key and CODE_ID not in key, "unsupported catalog ID")
            require(key and key not in rows, "empty/duplicate human artifact ID: " + key)
            # Retain roles: links in status or notes cannot satisfy an empty role.
            refs = {j: cell_links(row[j], defs) for j in range(1, len(row))}
            require(refs[evidence_col] or not row[evidence_col].strip(" \t" + MASK),
                    key + ": unsupported Evidence/证据 cell; review manually")
            original_links = refs.pop(original_col)
            evidence_links = refs.pop(evidence_col)
            rows[key] = original_links, evidence_links, [u for links in refs.values() for u in links]
    require(found, "no supported visible artifact table with an ID column and delimiter")
    return rows


def inspect(root, index):
    root = root.resolve()
    index = local(root, root, index)
    data = mapping(json.loads(text(index), object_pairs_hook=unique), "index")
    require(type(data.get("schema_version")) is int and data["schema_version"] == 1, "expected schema_version 1")
    base = local(root, index.parent, data["path_base"])
    docs, entries = {}, mapping(data["entrypoints"], "entrypoints")
    for key, doc in mapping(data["documents"], "documents").items():
        p = local(root, base, mapping(doc, key)["path"])
        require(p.is_file(), "document missing: " + key)
        docs[key] = ("path", p)
    for role in ("human", "agent", "directory", "artifacts"):
        require(role in entries, "missing entrypoint: " + role)
    for doc in entries.values():
        require(isinstance(doc,str) and doc in docs, "unknown entrypoint")
    for key, route in mapping(data["routes"], "routes").items():
        require(isinstance(route,list) and all(isinstance(v,str) and v in docs for v in route), "unknown route document: " + key)
    cat = docs[entries["artifacts"]][1]
    markdown = text(cat)
    rows = visible_rows(visible_lines(markdown), physical_lines(markdown))
    arts = mapping(data["artifacts"], "artifacts")
    require(set(rows) == set(arts), "human/machine artifact IDs differ")
    for key, art in arts.items():
        art = mapping(art, key)
        require(("path" in art) != ("url" in art), key + ": specify one path or url")
        if "path" in art:
            item = ("path", local(root, base, art["path"]))
            require(item[1].is_file(), key + ": original missing")
        else:
            item = target(root, base, art["url"])
            require(item[0] == "url", "expected external artifact URL")
        evidence = art["evidence"]
        require(isinstance(evidence,list) and all(isinstance(v,str) and v in docs for v in evidence), key + ": invalid evidence ID")
        originals, proofs, others = (
            {target(root, cat.parent, url) for url in urls} for urls in rows[key]
        )
        for kind, loc in originals | proofs | others:
            if kind == "path": require(loc.is_file(), key + ": visible link points to missing file")
        require(originals == {item}, key + ": Original/原件 links differ from the index")
        require(proofs == {docs[v] for v in evidence}, key + ": Evidence/证据 links differ from the index")
    return len(arts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("index", help="path to index.json, relative to wiki root")
    args = ap.parse_args()
    try: n = inspect(args.root, args.index)
    except (OSError, RuntimeError, KeyError, TypeError, ValueError) as exc:
        print("CHECK FAILED:", exc, file=sys.stderr); return 1
    print("OK: %d artifact rows; Original and Evidence targets checked separately. External URLs compared, not visited." % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
