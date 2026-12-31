import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/agent-progress-wiki/scripts/wiki_check.py"
HEADER = "| Artifact ID | Original | Evidence |\n| :--- | --- | ---: |\n"
ROW = "| `p` | [original](<../out/work one.txt>) | [proof](proof.md) |\n"
INDEX = {"schema_version": 1, "path_base": "..", "project": {"id": "fixture", "language": "en"},
         "entrypoints": {"human": "home", "directory": "home", "agent": "home", "artifacts": "cat"},
         "documents": {"home": {"path": "README.md"}, "cat": {"path": "docs/catalog.md"},
                       "e": {"path": "docs/proof.md"}},
         "routes": {"resume": ["home","cat"]}, "artifacts": {"p": {
             "path": "out/work one.txt", "evidence": ["e"]}}}


class Trial(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        self.root = Path(d.name) / "wiki"; self.root.mkdir()
        for rel in ("README.md", "out/work one.txt", "docs/proof.md", "docs/catalog.md", "agent/index.json"):
            p = self.root / rel; p.parent.mkdir(exist_ok=True); p.write_text("", encoding="utf8")
        self.cat = self.root / "docs/catalog.md"; self.data = copy.deepcopy(INDEX)

    def run_case(self, cat, expected):
        self.cat.write_text(cat, encoding="utf8")
        (self.root/"agent/index.json").write_text(json.dumps(self.data), encoding="utf8")
        def fingerprint():
            return {str(p.relative_to(self.root)): (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).digest())
                    for p in self.root.rglob("*") if p.is_file() and not p.is_symlink()}
        before = fingerprint()
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.root), "agent/index.json"],
                                capture_output=True, text=True)
        self.assertEqual(fingerprint(), before)
        self.assertEqual(result.returncode, int(not expected), result.stderr)

    def test_visible(self): self.run_case(HEADER+ROW, True)
    def test_table_requires_standalone_block(self):
        self.run_case("Artifact receipts follow.\n"+HEADER+ROW, False)
        self.run_case("Artifact receipts follow.\n\n"+HEADER+ROW, True)
        self.run_case("# Artifact receipts\n"+HEADER+ROW, True)
        self.run_case("Literal example: `\n"+HEADER+ROW+"`\n", False)

    def test_non_ascii_whitespace_is_not_a_markdown_block_break(self):
        for sep in ("\u00a0", "\u2003", "\x0b", "\x0c", "\u2028", "\u2029"):
            with self.subTest(sep=repr(sep)):
                self.run_case(sep+"\n"+HEADER+ROW, False)
                self.run_case("Literal example: `\n"+sep+"\n"+HEADER+ROW+"`\n", False)
                self.run_case(sep+HEADER+ROW, False)
                self.run_case("````\n````"+sep+"\n\n"+HEADER+ROW, False)
                self.run_case(HEADER+ROW.replace("`p`", sep+"`p`"), False)
                self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof][r]")
                              + "\n"+sep+"\n[r]: proof.md\n", False)

    def test_physical_line_breaks_and_ascii_blank_lines(self):
        for ending in ("\n", "\r\n", "\r"):
            self.run_case(("Receipts follow.\n \t\n"+HEADER+ROW).replace("\n", ending), True)
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof][r]")
                      + "\n \t\n[r]: proof.md\t\n", True)

    def test_definition(self): self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[trace][P]")+"\n[p]: proof.md\n", True)
    def test_encoded(self): self.run_case(HEADER+ROW.replace("<../out/work one.txt>", "../out/work%20one.txt"),True)
    def test_external(self):
        self.data["artifacts"]["p"]={"url":"https://fixture.invalid/demo","evidence":["e"]}
        self.run_case(HEADER+ROW.replace("<../out/work one.txt>","https://fixture.invalid/demo"),True)
    def test_fragment(self): self.run_case(HEADER+ROW.replace("proof.md","proof.md#pass"),True)
    def test_zh(self): self.run_case(HEADER.replace("Artifact ID","产物 ID")+ROW, True)
    def test_code(self): self.run_case(HEADER+ROW.replace("[proof](proof.md)","`[proof](proof.md)`"),False)
    def test_comment(self): self.run_case(HEADER+ROW.replace("[proof](proof.md)","<!-- [proof](proof.md) -->"),False)
    def test_escaped(self): self.run_case(HEADER+ROW.replace("[proof]","\\[proof]"),False)
    def test_indent(self): self.run_case("\n".join("    "+x for x in (HEADER+ROW).splitlines()),False)
    def test_contiguous_indented_pipe_rows_need_review(self):
        extra = "| extra | [other](../README.md) | |\n"
        for indent in ("    ", "\t", "        ", " \t", "  \t", "   \t"):
            with self.subTest(indent=repr(indent)):
                self.run_case(HEADER+ROW+indent+extra, False)
                self.run_case(HEADER+indent+ROW, False)
                self.run_case(HEADER+indent+ROW+ROW, False)
                self.run_case("\n".join(indent+x for x in (HEADER+ROW).splitlines()), False)
                self.run_case(HEADER+ROW+"\n"+indent+extra, True)
        for indent in (" ", "  ", "   "):
            self.run_case(HEADER+indent+ROW, True)

    def test_masked_structural_pipes_need_review(self):
        for text in ("`phantom | literal`", "<!-- phantom | literal -->", "`|phantom|ghost|`"):
            with self.subTest(text=text):
                self.run_case(HEADER+ROW+text+"\n", False)
                self.run_case(HEADER+ROW+"\n"+text+"\n", True)
        self.run_case(HEADER+ROW+"phantom \\| literal\n", True)

        header = "| Artifact ID | Notes | Original | Evidence |\n| --- | --- | --- | --- |\n"
        row = "| p | {} | [original](../out/work%20one.txt) | [proof](proof.md) |\n"
        for text in ("`x | y`", "<!-- x | y -->"):
            self.run_case(header+row.format(text), False)
            self.run_case(header.replace("Notes", text)+row.format("normal"), False)
        for text in ("`x \\| y`", "x \\| y"):
            self.run_case(header+row.format(text), True)

    def test_masked_header_cannot_hide_first_catalog(self):
        ambiguous = ("| Artifact ID | `x | y` | Original | Evidence |\n"
                     "| --- | --- | --- | --- | --- |\n"
                     "| phantom | x | y | [other](../README.md) | |\n\n")
        self.run_case(ambiguous + HEADER + ROW, False)
        # Ordinary text resembling a header, with no delimiter, isn't read as
        # a catalog; a separate legitimate indexed table remains supported.
        self.run_case("| Artifact ID | `x | y` | description |\n\n" + HEADER + ROW, True)
        # A header with no hidden pipe and unequal lengths isn't a table.
        no_table = "| Artifact ID | title | Original | Evidence |\n| --- | --- | --- |\n\n"
        self.run_case(no_table + HEADER + ROW, True)

    def test_no_separator(self): self.run_case(HEADER.splitlines()[0]+"\n"+ROW,False)
    def test_fence(self): self.run_case("~~~md\n"+HEADER+ROW+"~~~\n",False)
    def test_hidden(self): self.run_case("<div hidden>\n"+HEADER+ROW+"</div>\n",False)
    def test_drift(self): self.run_case(HEADER+ROW.replace("proof.md","../README.md"),False)
    def test_duplicate(self): self.run_case(HEADER+ROW+ROW,False)
    def test_extra(self): self.run_case(HEADER+ROW+ROW.replace("`p`","`other`"),False)
    def test_missing(self): (self.root/"docs/proof.md").unlink(); self.run_case(HEADER+ROW,False)
    def test_missing_entry(self): self.data["entrypoints"]["agent"]="absent";self.run_case(HEADER+ROW,False)
    def test_missing_route(self): self.data["routes"]["resume"].append("ghost");self.run_case(HEADER+ROW,False)
    def test_unknown_evidence(self): self.data["artifacts"]["p"]["evidence"]=["ghost"];self.run_case(HEADER+ROW,False)
    def test_escape(self): self.data["documents"]["e"]["path"]="../outside";self.run_case(HEADER+ROW,False)
    def test_symlink(self):
        p=self.root/"docs/proof.md";p.unlink(); outside=self.root.parent/"other";outside.write_text("sentinel")
        p.symlink_to(outside);self.run_case(HEADER+ROW,False);self.assertEqual(outside.read_text(),"sentinel")
    def test_unknown_definition(self): self.run_case(HEADER+ROW.replace("[proof](proof.md)","[proof][ghost]"),False)
    def test_moved_label(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)","plain")+"\n[elsewhere](proof.md)",False)

    def test_comment_does_not_join_link(self):
        self.run_case(HEADER+ROW.replace("[proof](", "[proof]<!-- note -->("), False)

    def test_html_attribute_is_not_a_link(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", '<span title="[proof](proof.md)">label</span>'), False)

    def test_definition_cannot_interrupt_paragraph(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof][r]")+"\nordinary paragraph\n[r]: proof.md\n", False)

    def test_definition_cannot_follow_indented_continuation_without_blank(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof][r]")+"\nordinary paragraph\n    continues\n[r]: proof.md\n", False)

    def test_definition_block_after_blank_with_angle_destination(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof][r]")+"\nordinary paragraph\n\n[x]: ../README.md\n[r]: <proof.md>\n", True)

    def test_ordinary_comment_does_not_hide_real_link(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "<!-- note --> [proof](proof.md)"), True)

    def test_angle_wrapped_extensionless_path(self):
        self.data["artifacts"]["p"]["path"]="docs/EVIDENCE"
        (self.root/"docs/EVIDENCE").write_text("contents", encoding="utf8")
        self.run_case(HEADER+ROW.replace("<../out/work one.txt>", "<EVIDENCE>"), True)

    def test_inline_link_inside_image_alt_is_not_visible_evidence(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "![[proof](proof.md)](thumb.png)"), False)

    def test_reference_link_inside_image_alt_is_not_visible_evidence(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "![[proof][r]](thumb.png)")+"\n[r]: proof.md\n", False)

    def test_simple_image_outside_catalog_table_does_not_hide_a_real_link(self):
        self.run_case("![Illustration](thumb.png)\n\n"+HEADER+ROW, True)

    def test_angle_autolink_is_not_internal_link(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "<https://fixture.invalid/[proof](proof.md)>"), False)

    def test_bare_url_is_not_internal_link(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "https://fixture.invalid/[proof](proof.md)"), False)

    def test_link_title_is_not_internal_link(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", '[A](x.md "[proof](proof.md)")'), False)

    def test_two_complete_evidence_links_in_one_cell(self):
        (self.root/"docs/check.md").write_text("another document", encoding="utf8")
        self.data["documents"]["second"]={"path":"docs/check.md"}
        self.data["artifacts"]["p"]["evidence"].append("second")
        for sep in [" ", ", ", ";", "、"]:
            self.run_case(HEADER+ROW.replace("[proof](proof.md)", "[proof](proof.md)"+sep+"[check][q]")+"\n[q]: check.md\n", True)

    def test_links_mixed_with_prose_need_manual_review(self):
        self.run_case(HEADER+ROW.replace("[proof](proof.md)", "Read [proof](proof.md) first"), False)

    def test_swapped_targets(self):
        self.run_case(HEADER + "| p | [original](proof.md) | [proof](<../out/work one.txt>) |\n", False)

    def test_bilingual_roles_are_order_independent(self):
        header = "| 产物 ID | 任务 | 证据 | 状态 | 原件 |\n| --- | --- | --- | --- | --- |\n"
        self.run_case(header + "| p | 报表 | [验收](proof.md) | 已生成 | [下载](../out/work%20one.txt) |\n", True)
        self.run_case(header + "| p | 报表 | [验收](../out/work%20one.txt) | 已生成 | [下载](proof.md) |\n", False)
        self.run_case(HEADER.upper() + ROW, True)

    def test_notes_cannot_substitute_for_either_role(self):
        header = "| Artifact ID | Original | Evidence | Notes |\n| --- | --- | --- | --- |\n"
        self.run_case(header + "| p | | [proof](proof.md) | [file](../out/work%20one.txt) |\n", False)
        self.run_case(header + "| p | [file](../out/work%20one.txt) | | [proof](proof.md) |\n", False)
        self.run_case(header + "| p | [file](../out/work%20one.txt) | [proof](proof.md) | [notes](../README.md) |\n", True)
        self.run_case(header + "| p | [file](../out/work%20one.txt) | [proof](proof.md) | [notes](missing.md) |\n", False)

    def test_missing_or_ambiguous_role_headers(self):
        for role in ("Original", "Evidence"):
            with self.subTest(role=role):
                self.run_case(HEADER.replace(role, "Notes") + ROW, False)
        header = "| Artifact ID | Original | 证据 | Evidence |\n| --- | --- | --- | --- |\n"
        self.run_case(header + "| p | [file](../out/work%20one.txt) | [proof](proof.md) | |\n", False)

    def test_role_target_sets_must_match(self):
        self.run_case(HEADER + ROW.replace(" | [proof]", " [second](../README.md) | [proof]"), False)
        self.run_case(HEADER + ROW.replace("[proof]", "[extra](../README.md) [proof]"), False)

    def test_external_original_and_local_evidence(self):
        self.data["artifacts"]["p"] = {"url":"https://fixture.invalid/demo", "evidence":["e"]}
        self.run_case(HEADER + "| p | [file](proof.md) | [proof](https://fixture.invalid/demo) |\n", False)

    def test_explicitly_empty_index_evidence(self):
        self.data["artifacts"]["p"]["evidence"] = []
        self.run_case(HEADER + ROW.replace("[proof](proof.md)", ""), True)
        self.run_case(HEADER + ROW, False)
        self.run_case(HEADER + ROW.replace("[proof](proof.md)", "See [proof](proof.md)"), False)

    def test_markdown_character_references_point_to_rendered_destination(self):
        real = self.root / "docs/proof&.md"
        literal = self.root / "docs/proof&amp;.md"
        real.write_text("actual reader receipt", encoding="utf8")
        literal.write_text("different receipt", encoding="utf8")
        for dest in ("proof&amp;.md", "proof&#38;.md", "proof&#x26;.md"):
            with self.subTest(dest=dest):
                self.data["documents"]["e"]["path"] = "docs/proof&.md"
                self.run_case(HEADER + ROW.replace("proof.md", dest), True)
                self.run_case(HEADER + ROW.replace("[proof](proof.md)", "[proof][r]")
                              + "\n[r]: " + dest + "\n", True)
                self.data["documents"]["e"]["path"] = "docs/proof&amp;.md"
                self.run_case(HEADER + ROW.replace("proof.md", dest), False)
        self.run_case(HEADER + ROW.replace("proof.md", "proof%26amp%3B.md"), True)

    def test_external_query_uses_rendered_link_not_markdown_source(self):
        self.data["artifacts"]["p"] = {"url": "https://fixture.invalid/?x=1&y=2",
                                           "evidence": ["e"]}
        row = ROW.replace("<../out/work one.txt>", "https://fixture.invalid/?x=1&amp;y=2")
        self.run_case(HEADER + row, True)
        self.data["artifacts"]["p"]["url"] = "https://fixture.invalid/?x=1&amp;y=2"
        self.run_case(HEADER + row, False)

    def test_unknown_named_reference_stays_literal_and_decode_is_not_recursive(self):
        for raw, decoded in (("proof&notanentity;.md", "proof&notanentity;.md"),
                             ("proof&amp;amp;.md", "proof&amp;.md")):
            (self.root / "docs" / decoded).write_text("proof", encoding="utf8")
            self.data["documents"]["e"]["path"] = "docs/" + decoded
            self.run_case(HEADER + ROW.replace("proof.md", raw), True)

    def test_character_reference_control_character_requires_review(self):
        self.run_case(HEADER + ROW.replace("proof.md", "pr&NewLine;oof.md"), False)
        self.run_case(HEADER + ROW.replace("proof.md", "pr&#10;oof.md"), False)
