"""Offline checks for the public guide and the source ZIP."""
from pathlib import Path
import re
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from archive import FILES, NS


class GuideTests(unittest.TestCase):
    def test_local_links_in_archive(self):
        for file in FILES:
            self.assertTrue((ROOT / file).is_file(), file)
            if not file.endswith(".md"):
                continue
            page = ROOT / file
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if link.startswith(("https://", "#")):
                    continue
                path = (page.parent / link.split("#")[0]).resolve()
                self.assertIn(path.relative_to(ROOT).as_posix(), FILES, file)

    def test_downloads_match_manifest(self):
        version = ET.parse(ROOT / "app/AndroidManifest.xml").getroot().attrib[NS+"versionName"]
        for file in ("README.md", "docs/English.md"):
            text = (ROOT / file).read_text(encoding="utf-8")
            for suffix in (".apk", "-source.zip"):
                self.assertIn(f"/releases/download/v{version}/AssistKeep-v{version}{suffix}", text)
        release = (ROOT / "docs/ReleaseNotes.md").read_text(encoding="utf-8")
        self.assertIn(f"AssistKeep-v{version}.apk", release)
        self.assertIn(f"AssistKeep-v{version}-source.zip", release)

    def test_diagrams_are_local_and_have_labels(self):
        page = (ROOT / "README.md").read_text(encoding="utf-8")
        images = re.findall(r"!\[([^\]]+)\]\(([^)]+)\)", page)
        self.assertGreaterEqual(len(images), 2)
        for alt, name in images:
            self.assertTrue(alt.strip())
            self.assertIn(name, FILES)
            root = ET.parse(ROOT / name).getroot()
            self.assertTrue(root.tag.endswith("}svg"))
            self.assertIsNotNone(root.find("{http://www.w3.org/2000/svg}title"))
            for element in root.iter():
                self.assertNotIn(element.tag.split("}")[-1], ("script", "image", "foreignObject"))
                self.assertFalse(any(k.endswith("href") for k in element.attrib))
