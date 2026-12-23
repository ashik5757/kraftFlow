"""Every skill's frontmatter is YAML a strict parser accepts.

The platform reads a frontmatter value that breaks YAML leniently when the file's lines end in
LF, and drops the whole frontmatter when they end in CRLF - which is how a checkout writes them
on a machine whose git converts line endings. A skill read that way loads with no description,
and nothing reports it. The standard library has no YAML parser, so this checks the class of
value that breaks: an unquoted value may not carry a YAML indicator.

One list a skill restates is held here too: the front-page files bootstrap never copies, which
`references/bootstrap.md` owns.
"""

import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILLS = os.path.join(ROOT, "skills")

KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?: (.*))?$")
BLOCK_SCALAR = re.compile(r"^[|>][-+]?[0-9]?$")
LEADING = "[]{}&*!|>%@`#,"


def frontmatter(path):
    """The frontmatter's lines, or None when the file does not open with one."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().replace("\r\n", "\n").split("\n")
    if lines[0] != "---" or "---" not in lines[1:]:
        return None
    return lines[1:lines.index("---", 1)]


def problems(value):
    """What makes an unquoted frontmatter value something other than a plain YAML scalar."""
    if not value:
        return []
    if value[0] in "'\"":
        if len(value) < 2 or value[-1] != value[0]:
            return ["a quote opened and never closed"]
        return []
    found = []
    if value[0] in LEADING or value[:2] in ("- ", "? ", ": "):
        found.append("a leading %r, which YAML reads as syntax" % value[0])
    if ": " in value or value.endswith(":"):
        found.append("a colon and a space inside an unquoted value")
    if " #" in value:
        found.append("a space and '#', which starts a comment")
    return found


def findings(lines):
    """(key, problem) for every value in one frontmatter block."""
    out, in_block = [], False
    for line in lines:
        if in_block and (line.startswith((" ", "\t")) or not line.strip()):
            continue
        in_block = False
        m = KEY.match(line)
        if not m:
            out.append((line, "a line that is not `key: value`"))
            continue
        value = (m.group(2) or "").strip()
        if BLOCK_SCALAR.match(value):
            in_block = True
            continue
        out.extend((m.group(1), p) for p in problems(value))
    return out


def skill_files():
    return sorted(os.path.join(SKILLS, d, "SKILL.md") for d in os.listdir(SKILLS)
                  if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))


class SkillFrontmatterTest(unittest.TestCase):
    def test_every_skill_opens_with_frontmatter(self):
        files = skill_files()
        self.assertTrue(files, "no skill found - an empty scan proves nothing")
        missing = [os.path.relpath(p, ROOT) for p in files if frontmatter(p) is None]
        self.assertEqual(missing, [])

    def test_no_frontmatter_value_carries_a_yaml_indicator(self):
        bad = []
        for path in skill_files():
            lines = frontmatter(path) or []
            bad += ["%s: %s - %s" % (os.path.relpath(path, ROOT).replace(os.sep, "/"), key, why)
                    for key, why in findings(lines)]
        self.assertEqual(bad, [], "a value the platform drops when the file's lines end in CRLF")

    def test_the_check_tells_the_broken_shape_from_the_safe_ones(self):
        self.assertTrue(problems("work done through a skill: never answer silently"))
        self.assertTrue(problems("ends with a colon:"))
        self.assertTrue(problems("a value # with a comment"))
        self.assertTrue(problems("[--phase N] [--all]"))
        self.assertTrue(problems('"opened and never closed'))
        self.assertEqual(problems("Plain prose — with a dash, commas, and a 10:30 time"), [])
        self.assertEqual(problems('"[<ids>] [--phase N]"'), [])
        self.assertEqual(problems("Write, NotebookEdit"), [])
        self.assertEqual(findings(["description: >-", "  folded: text with a colon", "name: x"]), [])


def front_page_files(text):
    """The names in the list a bold clause naming the front-page files opens, up
    to where it says how a name is matched. Read across line and quote breaks."""
    flat = re.sub(r"\n(?:> ?)?", " ", text)
    m = re.search(r"\*\*[^*]*front-page files\b(.*?)\bin any case\b", flat)
    return re.findall(r"`([A-Z_]+)`", m.group(1)) if m else []


class FrontPageFilesTest(unittest.TestCase):
    """The skill restates the reference's list, so an agent reading the skill alone proposes no
    security policy as a plan input. A name in one and not the other is a file that is copied or
    left alone depending on which was read."""

    def test_the_skills_list_is_the_references_name_for_name(self):
        lists = []
        for rel in (("references", "bootstrap.md"), ("skills", "bootstrap", "SKILL.md")):
            with open(os.path.join(ROOT, *rel), encoding="utf-8") as f:
                lists.append(front_page_files(f.read()))
        self.assertIn("README", lists[0], "no list found - two empty ones would agree")
        self.assertEqual(len(lists[0]), len(set(lists[0])))
        self.assertEqual(lists[1], lists[0])


if __name__ == "__main__":
    unittest.main()
