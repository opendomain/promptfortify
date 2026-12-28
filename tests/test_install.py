"""Run the homepage's Mac/Linux install commands against the local ZIP, in a temporary home folder."""
import html, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LIVE = "https://promptfortify.com/downloads/promptfortify-skill.zip"

@unittest.skipIf(sys.platform == "win32", "Mac and Linux commands")
class InstallCommands(unittest.TestCase):
    def test_commands_install_the_skill(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        for name, folder in (("claude-unix", ".claude"), ("codex-unix", ".agents")):
            command = html.unescape(re.search(rf'<code id="{name}">(.*?)</code>', page).group(1))
            self.assertIn(LIVE, command)
            with self.subTest(name), tempfile.TemporaryDirectory() as home:
                command = command.replace(LIVE, (ROOT / "downloads/promptfortify-skill.zip").as_uri()).replace("/tmp/", home + "/")
                subprocess.run(["bash", "-c", command], env={**os.environ, "HOME": home}, check=True)
                self.assertTrue((Path(home) / folder / "skills/promptfortify/SKILL.md").is_file())

if __name__ == "__main__":
    unittest.main()
