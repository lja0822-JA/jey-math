# Embed looks/out/*.webp into jay-math.html as data URLs (replaces the line ending with //@looks).
import base64, json, pathlib, re

root = pathlib.Path(__file__).parent
html = root / "jay-math.html"
data = {p.stem: "data:image/webp;base64," + base64.b64encode(p.read_bytes()).decode()
        for p in sorted((root / "looks" / "out").glob("*.webp"))}
src = html.read_text(encoding="utf-8")
new, n = re.subn(r"const LOOK_IMG=.*?;//@looks", lambda m: f"const LOOK_IMG={json.dumps(data)};//@looks", src)
assert n == 1, "marker //@looks not found"
html.write_text(new, encoding="utf-8")
print(f"embedded {len(data)} looks, html {len(new)//1024} KB")
