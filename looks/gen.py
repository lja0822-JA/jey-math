# Generate dress-up looks with gpt-image-2. usage: python3 gen.py base | python3 gen.py variants [id ...]
import base64, sys, pathlib, concurrent.futures as cf
from openai import OpenAI
root = pathlib.Path(__file__).parent; raw = root / "raw"; client = OpenAI()
STYLE = ("Adorable 3D chibi character in the style of a soft vinyl toy figure: very big head and small round body (about 2 heads tall), "
  "huge sparkling glossy brown eyes with big white highlights, rosy round cheeks, tiny happy smile, smooth soft skin with gentle subsurface glow, "
  "pastel colors, high quality 3D render, soft studio lighting from the upper left. Full body, standing, facing the viewer, arms relaxed, "
  "centered with empty space around, feet fully visible. Background is one perfectly flat solid pure green color #00FF00 everywhere, "
  "no floor, no shadow on the background, no gradient, no text, no green anywhere on the character.")
KID = "A cute 7-year-old Korean girl named Jay with dark brown hair tied in two small round buns on top of her head and soft bangs. "
LOOKS = {
  "astro":  "She wears a puffy white and pastel-blue astronaut suit with a small round star badge on the chest and chunky white space boots.",
  "casual": "She wears a soft coral t-shirt with a small yellow star print, light blue denim shorts, and white sneakers.",
  "princess":"She wears a fluffy pastel lavender princess ball gown with tiny sparkles, a small golden tiara, and pink shoes.",
  "fairy":  "She wears a pastel pink fairy dress, small translucent glittering butterfly wings on her back, and holds a little star magic wand.",
  "cat":    "She wears a cozy pastel lilac hoodie with cat ears on the hood (hood up, buns hidden under it), matching pants, and paw-print slippers.",
  "hero":   "She wears a sky-blue superhero suit with a yellow star emblem, a flowing red cape, a small eye mask pushed up on her forehead, and red boots.",
  "wizard": "She wears a navy blue wizard robe covered in golden stars and moons, a tall pointy wizard hat with a star, and holds a tiny glowing book.",
  "chef":   "She wears a white baker's outfit with a pastel pink apron, a tall white chef hat, and holds a cupcake with pink frosting.",
  "bunny":  "She wears fluffy pastel yellow bunny pajamas with long bunny ears on the hood (hood up), and holds a small carrot plush.",
  "idol":   "She wears a sparkly pastel pink and silver stage idol outfit with a ruffled skirt, star hair clips, white boots, and holds a heart-shaped microphone.",
  "bear":   "She wears a fluffy brown teddy bear costume onesie with round bear ears on the hood (hood up, buns hidden), and bear paw mittens.",
  "dino":   "She wears a soft mint-green dinosaur costume onesie with rounded spikes on the hood and back (hood up, buns hidden), and a little dinosaur tail.",
  "unicorn":"She wears a pastel white unicorn costume onesie with a small golden horn and a rainbow mane on the hood (hood up, buns hidden).",
  "doctor": "She wears a little doctor's white coat over pastel blue scrubs, a toy stethoscope around her neck, and holds a small red first-aid kit.",
  "fire":   "She wears a little firefighter outfit: a red firefighter helmet, a tan firefighter coat and pants with yellow reflective stripes, black boots.",
  "science":"She wears a white lab coat over a pastel purple shirt, round safety goggles pushed up on her forehead, and holds a bubbling pastel pink flask.",
  "hanbok": "She wears a traditional Korean children's hanbok: a pastel pink jeogori jacket with rainbow striped saekdong sleeves, a full pastel blue skirt, a small flower hair pin.",
  "swim":   "She wears a pastel ruffled polka-dot one-piece swimsuit, a yellow duck-shaped swim ring around her waist, sandals, and heart sunglasses on her head.",
  "rain":   "She wears a shiny yellow raincoat with the hood down, yellow rain boots, and holds a small clear umbrella with star prints.",
  "mermaid":"She wears a sparkly mermaid princess costume: a modest pastel lavender t-shirt-style top that fully covers her tummy, with small shell decorations, a shimmering aqua fish-tail skirt with a fin at the hem, a pearl headband.",
  "pirate": "She wears a cute pirate outfit: a red and white striped shirt, a dark vest, a black tricorn pirate hat with a gold star, a toy wooden sword, brown boots.",
  "knight": "She wears shiny silver toy knight armor over a blue tunic with a gold star emblem, and holds a round toy shield. No helmet.",
}
# Boy version (prefix b_): python3 gen.py boy-base | python3 gen.py boy [id ...]
BOY_KID = "A cute 7-year-old Korean boy named Juhan with short fluffy dark brown hair and soft bangs. "
BOY_OVERRIDE = {
  "princess":"He wears a pastel lavender and navy prince outfit with gold buttons, a short sky-blue cape, a small golden crown, and white boots.",
  "fairy":  "He wears a pastel sky-blue fairy tunic with shorts, small translucent glittering butterfly wings on his back, and holds a little star magic wand.",
  "idol":   "He wears a sparkly pastel blue and silver stage idol jacket over a white t-shirt, white pants, white sneakers, and holds a star-shaped microphone.",
  "hanbok": "He wears a traditional Korean boys' hanbok: a pastel blue jeogori jacket with rainbow striped saekdong sleeves, a navy vest, loose light gray baji pants, a small bokgeon hat.",
  "swim":   "He wears pastel blue swim shorts with a short-sleeve rash guard top, a yellow duck-shaped swim ring around his waist, sandals, and sunglasses on his head.",
  "mermaid":"He wears a merman prince costume: a pastel aqua t-shirt-style top with small shell decorations, a shimmering aqua fish-tail with a fin at the hem, a small coral crown.",
}
def boy_text(k):
    if k in BOY_OVERRIDE: return BOY_OVERRIDE[k]
    return LOOKS[k].replace("She ", "He ").replace("her ", "his ").replace("buns hidden", "hair hidden").replace(", buns hidden under it", "")
def save(name, res): (raw / f"{name}.png").write_bytes(base64.b64decode(res.data[0].b64_json)); print("saved", name, flush=True)
def base():
    save("astro", client.images.generate(model="gpt-image-2", prompt=STYLE + " " + KID + LOOKS["astro"], size="1024x1536", quality="high"))
def variant(k):
    p = ("Keep exactly the same character as the reference image: same face, eyes, hair color, hairstyle, body proportions, 3D toy render style, "
         "lighting, pose, framing and size. Only change her outfit. " + LOOKS[k] + " " + STYLE)
    with open(raw / "astro.png", "rb") as f:
        save(k, client.images.edit(model="gpt-image-2", image=f, prompt=p, size="1024x1536", quality="high"))
def boy_base():
    save("b_astro", client.images.generate(model="gpt-image-2", prompt=STYLE + " " + BOY_KID + boy_text("astro"), size="1024x1536", quality="high"))
def boy_variant(k):
    p = ("Keep exactly the same character as the reference image: same face, eyes, hair color, hairstyle, body proportions, 3D toy render style, "
         "lighting, pose, framing and size. Only change his outfit. " + boy_text(k) + " " + STYLE)
    with open(raw / "b_astro.png", "rb") as f:
        save("b_" + k, client.images.edit(model="gpt-image-2", image=f, prompt=p, size="1024x1536", quality="high"))
if sys.argv[1] == "boy-base": boy_base()
elif sys.argv[1] == "boy":
    ks = sys.argv[2:] or [k for k in LOOKS if k != "astro"]
    with cf.ThreadPoolExecutor(5) as ex:
        futs = {ex.submit(boy_variant, k): k for k in ks}
        for f in cf.as_completed(futs):
            if f.exception(): print("FAIL", futs[f], f.exception(), flush=True)
elif sys.argv[1] == "base": base()
else:
    ks = sys.argv[2:] or [k for k in LOOKS if k != "astro"]
    with cf.ThreadPoolExecutor(5) as ex:
        for r in ex.map(lambda k: (k, ex and None), []): pass
        futs = {ex.submit(variant, k): k for k in ks}
        for f in cf.as_completed(futs):
            if f.exception(): print("FAIL", futs[f], f.exception(), flush=True)
