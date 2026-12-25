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
        base = "https://github.com/zaoyichi-wq/AssistKeep/releases/"
        for file in ("README.md", "docs/English.md"):
            text = (ROOT / file).read_text(encoding="utf-8")
            for asset in ("AssistKeep.apk", "AssistKeep.zip"):
                self.assertIn(base+"latest/download/"+asset, text)
        release = (ROOT / "docs/ReleaseNotes.md").read_text(encoding="utf-8")
        for asset in ("AssistKeep.apk", "AssistKeep.zip"):
            self.assertIn(base+f"download/v{version}/"+asset, release)
        view = (ROOT / "app/src/dev/assistkeep/guard/StatusActivity.java").read_text(encoding="utf-8")
        self.assertIn(version, view)

    def test_source_has_no_repository_metadata(self):
        for rel in FILES:
            self.assertFalse(Path(rel).is_absolute())
            self.assertFalse(any(p.startswith(".") for p in Path(rel).parts), rel)
            if rel.endswith(".md"):
                self.assertNotIn("issues/new?template=", (ROOT/rel).read_text(encoding="utf-8"))

    def test_coloros_entry_and_version_match_the_download(self):
        xml=ET.parse(ROOT/"app/AndroidManifest.xml").getroot()
        cli=(ROOT/"tools/assistkeep.py").read_text(encoding="utf-8")
        self.assertIn("versionCode:"+xml.attrib[NS+"versionCode"],cli)
        self.assertIn("AssistKeep "+xml.attrib[NS+"versionName"]+" APK",cli)
        entries=[a for a in xml.findall("application/activity")
                 if a.attrib.get(NS+"name")==".LongPressActivity"]
        self.assertEqual(len(entries),1)
        self.assertEqual(entries[0].attrib[NS+"permission"],"android.permission.DUMP")
        self.assertFalse(entries[0].findall("intent-filter"))
        permissions={x.attrib[NS+"name"] for x in xml.findall("uses-permission")}
        self.assertNotIn("android.permission.INTERNET",permissions)
        self.assertIn("moe.shizuku.manager.permission.API_V23",permissions)
        for name in ("DUMP","READ_LOGS","RECORD_AUDIO","SYSTEM_ALERT_WINDOW"):
            self.assertNotIn("android.permission."+name,permissions)
        self.assertFalse(any(x.attrib.get(NS+"name")=="android.intent.category.LAUNCHER"
                             for x in xml.iter("category")))
        for path in ("docs/OPPO.md","tools/coloros.sh","app/src/dev/assistkeep/guard/LongPressActivity.java"):
            self.assertIn(path,FILES)

    def test_readme_commands(self):
        readme = (ROOT/"README.md").read_text(encoding="utf-8")
        self.assertIn("python3 tools/assistkeep.py check",readme)
        self.assertIn("./tools/build.sh",readme)
        self.assertNotIn("--apply", readme)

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
