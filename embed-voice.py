# Embed voice/v0.mp3 .. vN.mp3 into jay-math.html as base64 (replaces the line ending with //@voice).
import base64, json, pathlib, re

root = pathlib.Path(__file__).parent
html = root / "jay-math.html"
files = sorted(root.glob("voice/v*.mp3"), key=lambda p: int(p.stem[1:]))
data = [base64.b64encode(p.read_bytes()).decode() for p in files]
src = html.read_text(encoding="utf-8")
new, n = re.subn(r"const VOICE_B64=.*?;//@voice", lambda m: f"const VOICE_B64={json.dumps(data)};//@voice", src)
assert n == 1, "marker //@voice not found"
html.write_text(new, encoding="utf-8")
print(f"embedded {len(data)} clips, html {len(new)//1024} KB")
