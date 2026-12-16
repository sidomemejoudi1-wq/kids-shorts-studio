# Source of truth for both CuriousCub8 productions. Writes storyboard.json,
# script.md, storyboard.md, runway-prompts.md and quellen.md per production.
import json, os, re

HERO = ("a cheerful 6-year-old kid scientist with fluffy curly brown hair, big round black glasses, "
        "big warm brown eyes, rosy cheeks and freckles, white lab coat over a grey-green collared shirt")
STYLE = "Pixar-style 3D cartoon animation, soft cinematic lighting, rich detailed background, smooth motion, no text, nothing scary"

PRODUCTIONS = {
 "01-igel-herz": {
  "title": "Wie schnell schlägt ein Igel-Herz im Winter?",
  "message": "Im Winterschlaf schlägt das Igel-Herz ganz langsam, und der Igel wird kalt. So spart er Kraft, bis der Frühling kommt.",
  "look": "cozy winter garden at dusk, warm golden lantern light against cool blue snow, falling snowflakes, leaf piles under a hedge",
  "hedgehog": "a cute round European hedgehog with soft brown spines, tiny black nose and shiny black eyes",
  "scenes": [
   (0.0, 3.0, "Hook", "Wie schnell schlägt ein Igel-Herz im Winter?",
    "Extreme close-up of a sleeping hedgehog curled in leaves; a glowing red heart symbol pulses very slowly through its spines.",
    "Slow push-in to the glowing heart", "soft heartbeat thump, wind chime", "IGEL-HERZ?",
    "Hard cut on the beat"),
   (3.0, 6.5, "Thema", "Im Herbst frisst der Igel ganz viel und wird rund.",
    "Autumn garden: hedgehog happily munches a beetle, its body puffs up round and plump.",
    "Low ground-level tracking shot beside the hedgehog", "crunchy leaves, happy munch", "Herbst: viel fressen",
    "Leaves blow across the frame"),
   (6.5, 10.0, "Thema", "Dann baut er sich ein Nest aus Laub.",
    "Hedgehog pushes leaves into a cozy dome nest under a hedge, first snowflakes start to fall.",
    "Gentle crane up as snow begins", "rustling leaves, soft whoosh", "Nest aus Laub",
    "Snowflakes fill the screen"),
   (10.0, 15.0, "Erklären", "Im Sommer klopft sein Herz superschnell: etwa zweihundert Mal in einer Minute!",
    "Summer meadow: the kid scientist listens with a big toy stethoscope to an awake hedgehog; a big bouncing heart graphic beats very fast above it.",
    "Orbit around kid and hedgehog", "fast drum heartbeat", "ca. 200 pro Minute",
    "Season wipe from summer to winter"),
   (15.0, 20.0, "Erklären", "Im Winterschlaf wird es ganz langsam.",
    "Same heart graphic over the sleeping hedgehog in its snowy nest now beats slowly, glow fading in and out.",
    "Slow dolly in through the nest opening", "slow deep heartbeat", "ganz langsam",
    "Match cut on the heart"),
   (20.0, 25.0, "Erklären", "Manchmal nur fünf Schläge in einer Minute!",
    "The kid scientist counts on five fingers beside the nest while five glowing heart beats appear one by one.",
    "Medium shot, gentle rack focus from fingers to nest", "five soft thumps, sparkle", "nur 5!",
    "Frost spreads across frame"),
   (25.0, 30.0, "Aha", "Und weißt du was? Der Igel wird dabei richtig kalt,",
    "Thermometer next to the sleeping hedgehog drops from 36 degrees warm red to blue; frost sparkles on spines.",
    "Tilt down along the thermometer", "descending xylophone glide", "36° → kalt",
    "Cut to fridge comparison"),
   (30.0, 35.0, "Aha", "fast so kalt wie dein Kühlschrank! So spart er Kraft bis zum Frühling.",
    "Split-screen-like composition: a friendly cartoon fridge with a snowflake icon next to the sleeping hedgehog; then a little battery icon fills slowly.",
    "Whip pan from fridge to hedgehog", "fridge hum, battery charge blip", "Kraft sparen",
    "Spring light sweeps in"),
   (35.0, 42.0, "Merksatz", "Im Winterschlaf schlägt das Igel-Herz ganz langsam. So kommt der Igel durch den Winter.",
    "Spring morning: hedgehog wakes up, stretches and yawns out of the nest, flowers pop up, the kid scientist waves.",
    "Wide crane-down establishing the garden", "birds, gentle music swell", "Herz ganz langsam",
    "Soft zoom toward the kid"),
   (42.0, 45.0, "Abschluss", "Wie schnell schlägt dein Herz gerade?",
    "The kid scientist puts a hand on own chest, smiles and looks at the camera; a small heart glows in the hand.",
    "Close-up, slight push-in", "single heartbeat, sparkle chime", "Und dein Herz?",
    "End"),
  ],
  "sources": [
   ("NABU: Igel im Winterschlaf (ca. 5 Herzschläge/min im Winterschlaf)", "https://www.nabu.de/tiere-und-pflanzen/saeugetiere/02722.html"),
   ("Bundestierärztekammer, DTBl 03/2024: Igel-Winterschlaf (2–12 Herzschläge/min, Körpertemperatur stark gesenkt)", "https://www.bundestieraerztekammer.de/btk/dtbl/archiv/2024/artikel/DTBl_03_2024_Igel-Winterschlaf.pdf"),
   ("wissenschaft.de: Tierische Auszeit (Körpertemperatur im Winterschlaf wenige Grad)", "https://www.wissenschaft.de/erde-umwelt/tierische-auszeit-2/"),
   ("wetter.com: So überwintern Igel (normal ca. 36 °C, im Winterschlaf ca. 1–8 °C)", "https://www.wetter.com/news/winterschlaf-winterruhe-oder-winterstarre-so-ueberwintern-igel_aid_5ba20dfa38f7880d2111d492.html"),
  ],
  "factcheck": [
   ("Igel fressen sich im Herbst Fettreserven an", "richtig", "NABU"),
   ("Igel bauen Winternester aus Laub", "richtig", "NABU"),
   ("Wach etwa 200 Herzschläge pro Minute", "richtig (Durchschnittswert, „etwa“)", "Suchergebnisse NABU/wetter.com"),
   ("Im Winterschlaf manchmal nur fünf Schläge pro Minute", "richtig, vereinfacht: Quellen nennen 2–12, NABU 5", "NABU, DTBl"),
   ("Wird fast so kalt wie ein Kühlschrank", "richtig, vereinfacht: Körper ca. 1–8 °C, Kühlschrank ca. 4–7 °C", "wetter.com, wissenschaft.de"),
   ("So spart er Kraft (Energie) bis zum Frühling", "richtig", "wissenschaft.de"),
  ],
 },
 "02-schneeflocke": {
  "title": "Warum hat jede Schneeflocke sechs Arme?",
  "message": "Schneeflocken haben sechs Arme, weil sich Wasserteilchen beim Gefrieren zu Sechsecken ordnen.",
  "look": "magical sparkling winter sky and a shrinking micro-journey into ice, cool blue and violet light with warm golden accents, glittering particles",
  "scenes": [
   (0.0, 3.0, "Hook", "Zähl mal die Zacken dieser Schneeflocke!",
    "A giant sparkling snowflake spins toward the camera and stops, filling the frame.",
    "Fast push-in, flake stops center", "crystal shimmer whoosh", "Zähl mit!",
    "Arms light up one by one"),
   (3.0, 6.5, "Thema", "Eins, zwei, drei, vier, fünf, sechs!",
    "The six arms of the snowflake light up one after another in rainbow colors as the kid scientist points and counts.",
    "Slow rotation around the flake", "six ascending bell plinks", "1 2 3 4 5 6",
    "Kid looks up puzzled"),
   (6.5, 10.0, "Thema", "Fast jede Schneeflocke hat sechs Arme. Aber warum?",
    "Many different snowflakes fall around the kid scientist on a snowy rooftop lab; each one has six arms; the kid tilts head curiously.",
    "Low angle looking up into falling snow", "soft wind, curious 'hmm' music sting", "Warum 6?",
    "Kid shrinks with a magic magnifying glass"),
   (10.0, 15.0, "Erklären", "Hoch oben in der Wolke wird Wasser ganz kalt.",
    "Inside a fluffy cloud: tiny glowing water droplets float and shiver as frost creeps in, color shifts from warm to icy blue.",
    "Fly-through inside the cloud", "airy pad, light frost crackle", "In der Wolke: kalt",
    "Zoom into one droplet"),
   (15.0, 20.0, "Erklären", "Winzig kleine Wasserteilchen halten sich an den Händen.",
    "Micro world: cute round water-molecule characters (one big blue oxygen ball with two small white hydrogen ears) join hands in a dance.",
    "Orbit around the dancing molecules", "playful pizzicato", "Wasserteilchen",
    "Camera rises above the dance"),
   (20.0, 25.0, "Erklären", "Immer sechs zusammen bilden einen Ring, ein Sechseck!",
    "Top view: six molecule characters form a perfect glowing hexagon ring; more hexagons click into place around it like a honeycomb.",
    "Top-down crane, slow rotation", "click-click-click, magic chime", "Sechseck!",
    "Pull back fast"),
   (25.0, 30.0, "Aha", "Aus diesem winzigen Sechseck wächst die Schneeflocke.",
    "The glowing hexagon grows into a tiny ice crystal plate, frost spreading outward evenly.",
    "Pull back from micro to macro", "rising shimmer", "wächst!",
    "Corners sparkle"),
   (30.0, 35.0, "Aha", "An jeder Ecke wächst ein Arm. Darum hat sie sechs!",
    "From each of the six corners an icy arm sprouts and branches, forming a beautiful snowflake; the kid scientist (back to normal size) gasps with delight.",
    "Spiral camera around the growing flake", "six sparkling pops, 'wow' music hit", "6 Ecken = 6 Arme",
    "Flake drifts down"),
   (35.0, 42.0, "Merksatz", "Schneeflocken haben sechs Arme, weil sich Wasser beim Gefrieren im Sechseck ordnet.",
    "The finished snowflake lands on the kid's mitten; a ghost hexagon glows at its center as a reminder.",
    "Close-up on the mitten, gentle push-in", "soft chime, warm music", "Wasser → Sechseck",
    "Snow sparkles across frame"),
   (42.0, 45.0, "Abschluss", "Findest du noch etwas mit sechs Ecken?",
    "The kid scientist smiles at the camera holding up a magnifying glass; a honeycomb pattern sparkles faintly in the glass.",
    "Close-up, slight push-in", "sparkle chime", "Was hat 6 Ecken?",
    "End"),
  ],
  "sources": [
   ("University at Buffalo: The chemistry of snowflakes", "https://www.buffalo.edu/ubnow/stories/2018/01/benedict-snowflakes.html"),
   ("Met Office: How are snowflakes formed?", "https://www.metoffice.gov.uk/learning/snow/snowflake"),
   ("Scientific American: Why are snowflakes symmetrical?", "https://www.scientificamerican.com/article/why-are-snowflakes-symmet/"),
   ("Smithsonian: Snowflakes always have six sides", "https://www.smithsonianmag.com/smart-news/snowflakes-may-have-different-designs-but-they-always-have-six-sides-172052136/"),
  ],
  "factcheck": [
   ("Fast jede Schneeflocke hat sechs Arme", "richtig, vereinfacht: Grundform ist immer sechseckig, auch Plättchen und Säulen", "Smithsonian, Met Office"),
   ("In der Wolke wird Wasser kalt und gefriert", "richtig", "Met Office"),
   ("Wasserteilchen ordnen sich beim Gefrieren in Sechseck-Ringen", "richtig: hexagonales Eisgitter", "Buffalo, Scientific American"),
   ("„halten sich an den Händen“", "Bild für Wasserstoffbrücken, kindgerecht, kein Fehler", "Buffalo"),
   ("An den Ecken wachsen die Arme", "richtig: Wachstum bevorzugt an den Ecken", "Scientific American"),
  ],
 },
}

def words(s): return len(re.findall(r"[A-Za-zÄÖÜäöüß]+", s))

for slug, p in PRODUCTIONS.items():
    os.makedirs(slug, exist_ok=True)
    sc = p["scenes"]
    assert abs(sc[-1][1] - 45.0) < 1e-6 and all(abs(sc[i][1] - sc[i+1][0]) < 1e-6 for i in range(len(sc)-1))
    vo = " ".join(s[3] for s in sc)
    n = words(vo)
    hog = p.get("hedgehog")
    prompts = []
    for i, (a, b, sec, txt, vis, cam, sfx, ov, tr) in enumerate(sc, 1):
        cast = HERO if "kid" in vis.lower() else ""
        subj = vis.replace("the kid scientist", f"the kid scientist ({HERO})").replace("The kid scientist", f"The kid scientist ({HERO})")
        if hog: subj = subj.replace("hedgehog", "hedgehog", 1)
        prompts.append({
            "scene": i, "start": a, "end": b, "clipSeconds": 5 if b - a <= 5 else 10,
            "keyframePrompt": f"{subj} Setting: {p['look']}." + (f" The hedgehog: {hog}." if hog and "hedgehog" in vis.lower() else "") + f" {STYLE}. Vertical 9:16 composition.",
            "motionPrompt": f"{cam}. {vis} Smooth natural motion, expressive faces. {STYLE}.",
            "useCharacterReference": "kid" in vis.lower(),
        })
    json.dump({"title": p["title"], "message": p["message"], "mood": "warm" if "igel" in slug else "sparkle", "voiceover": vo, "wordCount": n,
               "scenes": [dict(zip(["start","end","section","voiceover","visual","camera","sound","textOverlay","transition"], s)) for s in sc],
               "runway": prompts, "sources": p["sources"], "factcheck": p["factcheck"]},
              open(f"{slug}/storyboard.json", "w"), ensure_ascii=False, indent=1)
    with open(f"{slug}/script.md", "w") as f:
        f.write(f"# {p['title']}\n\n**Lernbotschaft:** {p['message']}\n\n**Voice-over ({n} Wörter, 45,0 s):**\n\n")
        for s in sc: f.write(f"- `{s[0]:05.2f}–{s[1]:05.2f}` ({s[2]}) {s[3]}\n")
    with open(f"{slug}/storyboard.md", "w") as f:
        f.write(f"# Storyboard: {p['title']}\n\nLook: {p['look']}\n\n")
        for i, s in enumerate(sc, 1):
            f.write(f"## Szene {i}: {s[2]} ({s[0]:.1f}–{s[1]:.1f} s, Frames {round(s[0]*30)}–{round(s[1]*30)-1})\n"
                    f"- **Gesprochen:** {s[3]}\n- **Bild:** {s[4]}\n- **Kamera:** {s[5]}\n- **Ton:** {s[6]}\n"
                    f"- **Einblendung:** {s[7]}\n- **Übergang:** {s[8]}\n\n")
    with open(f"{slug}/runway-prompts.md", "w") as f:
        f.write(f"# Runway-Prompts: {p['title']}\n\nPipeline pro Szene: gen4_image (Startbild, bei Szenen mit der Hauptfigur mit Referenzbild `brand/hauptfigur-referenz.jpg`), dann gen4_turbo image_to_video (5 oder 10 s, 720:1280).\n\n")
        for r in prompts:
            f.write(f"## Szene {r['scene']} ({r['start']}–{r['end']} s, Clip {r['clipSeconds']} s)\n**Startbild:** {r['keyframePrompt']}\n\n**Bewegung:** {r['motionPrompt']}\n\n")
    with open(f"{slug}/quellen.md", "w") as f:
        f.write(f"# Quellen und Faktencheck: {p['title']}\n\n| Aussage | Urteil | Quelle |\n|---|---|---|\n")
        for c in p["factcheck"]: f.write(f"| {c[0]} | {c[1]} | {c[2]} |\n")
        f.write("\n## Quellen\n" + "".join(f"- [{t}]({u})\n" for t, u in p["sources"]))
    print(slug, n, "Wörter", len(sc), "Szenen")
