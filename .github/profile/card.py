"""Picks and draws a picture from what a project is ABOUT, not from its name alone.

Clues come from the title, description, topics, README and the names of its tables and classes.
To choose yourself, write "picture": "hospital" (any name from THEMES) for that project in settings.json.
"""
import hashlib, math, random, re

# theme: words that point to it. Longer, more exact words come first only for reading; order does not matter.
THEMES = {
    "hospital": "hospital|doctor|patient|clinic|medical|medicine|health|healthcare|appointment|diagnos\\w+|disease|ecg|nurse|pharmacy|treatment",
    "security": "security|secure|attack\\w*|malware|phishing|firewall|vulnerab\\w+|encrypt\\w*|threat|injection|taint\\w*|guard|password manager|intrusion",
    "assistant": "ai agent|agent|agents|chatbot|assistant|llm|gpt|rag|copilot|prompt\\w*|mcp|conversational",
    "study": "study|learn\\w*|student|course|exam|syllabus|lecture|topic|curriculum|gate|tutor\\w*|education|flashcard|subject|school|lesson",
    "parking": "parking|parked|vehicle|car|garage|parking lot|parkinglot|spot",
    "music": "music|audio|song|genre|sound|spotify|playlist|speech|podcast|melody",
    "theatre": "drama|theatre|theater|stage|play|actor|performance|performer",
    "jobs": "placement\\w*|job|jobs|recruit\\w*|resume|career|hiring|internship|interview|company|applicant|candidate",
    "campus": "college|campus|club|clubs|society|university|member|treasury|committee|alumni|hostel",
    "shop": "shop\\w*|store|ecommerce|e-commerce|cart|product|checkout|seller|inventory|marketplace",
    "home": "property|house|home|hotel|rent\\w*|airbnb|apartment|real estate|listing|room|stay|homely\\w*",
    "money": "finance|bank\\w*|expense|budget|payment|stock|trading|invoice|wallet|loan|fraud|money|ledger",
    "algorithms": "dsa|algorithm\\w*|leetcode|data structure\\w*|competitive|codeforces|sorting|graph theory|binary tree|dynamic programming",
    "charts": "analytics|dashboard|visuali[sz]\\w+|eda|analysis|statistics|forecast\\w*|regression|kaggle|dataset|prediction",
    "quiz": "quiz|mcq|question answering|multiple.choice|trivia|puzzle",
    "people": "mentor\\w*|community|volunteer|social|friend|counsel\\w*|guidance|matching|mentee|team",
    "chat": "chat|messag\\w+|messenger|whatsapp|email|inbox|notification",
    "camera": "image|vision|camera|photo|face|detection|segmentation|opencv|ocr|video|yolo",
    "food": "food|recipe|restaurant|kitchen|meal|delivery|cook\\w*|menu",
    "game": "game|gaming|chess|tic.tac.toe|sudoku|snake|arcade|player",
    "map": "map|travel|trip|route|location|tour\\w*|gps|flight|navigation|traffic",
    "tasks": "todo|to-do|task manager|planner|calendar|schedul\\w+|reminder|habit|kanban|tracker",
}
FALLBACK = {"AI and machine learning": "charts", "Data": "charts"}


def theme(title, text="", topics=(), readme="", nouns=(), area="", chosen=""):
    if chosen in DRAW:
        return chosen
    score = dict.fromkeys(THEMES, 0.0)
    words = lambda s: " " + re.sub(r"[^a-z0-9]+", " ", re.sub(r"([a-z])([A-Z])", r"\1 \2", s or "").lower()) + " "
    for name, rule in THEMES.items():
        rule = r"(?<= )(?:%s)(?= )" % rule
        for source, weight, most in ((words(title), 4, 4), (words(" ".join(topics)), 4, 8), (words(text), 3, 9), (words(" ".join(nouns)), 1, 4), (words(readme), 0.5, 3)):
            score[name] += min(most, weight * len(set(re.findall(rule, source))))
    best = max(score, key=score.get)
    return best if score[best] >= 1.5 else FALLBACK.get(area, "code")


INK, CREAM, GOLD, RED, TEAL, PLUM = "#15133a", "#fff3d6", "#ffc766", "#e5604e", "#4fb8b4", "#3b2560"
box = lambda x, y, w, h, c, r=0, more="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"{more}/>'
dot = lambda x, y, r, c, more="": f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"{more}/>'
line = lambda d, c, w, more="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{more}/>'
shape = lambda d, c, more="": f'<path d="{d}" fill="{c}"{more}/>'
glow = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lamp)"/>'
late = lambda s: f' style="animation-delay:{s:.1f}s"'


def cross(x, y, s, c):
    return shape(f"M{x - s / 3} {y - s}h{s / 1.5}v{s / 1.5}h{s / 1.5}v{s / 1.5}h-{s / 1.5}v{s / 1.5}h-{s / 1.5}v-{s / 1.5}h-{s / 1.5}v-{s / 1.5}h{s / 1.5}z", c)


def person(x, y, c, s=1, skin="#f0b58c"):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-22 0v-44q0 -26 22 -26t22 26V0z" fill="{c}"/><circle cy="-88" r="17" fill="{skin}"/><path d="M-17 -90q0 -18 17 -18t17 18q-6 -7 -17 -7t-17 7z" fill="{INK}"/></g>'


def robot(x, y, s=1, body="#dfe6ff"):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -128v-18" stroke="{body}" stroke-width="5"/><circle class="s" cy="-150" r="8" fill="{GOLD}"/>'
            f'<rect x="-46" y="-128" width="92" height="68" rx="20" fill="{body}"/><rect x="-35" y="-114" width="70" height="40" rx="14" fill="{INK}"/><circle cx="-15" cy="-95" r="7" fill="#7ff0e4"/><circle cx="15" cy="-95" r="7" fill="#7ff0e4"/><path d="M-8 -82q8 6 16 0" stroke="#7ff0e4" stroke-width="3" fill="none" stroke-linecap="round"/>'
            f'<rect x="-36" y="-54" width="72" height="54" rx="14" fill="{body}"/><circle cy="-28" r="9" fill="{TEAL}"/><path d="M-36 -44q-20 6 -18 32M36 -44q20 6 18 32" stroke="{body}" stroke-width="11" fill="none" stroke-linecap="round"/></g>')


def hospital(r):
    o = box(196, 150, 248, 150, "#f4ecdf") + box(272, 104, 96, 196, CREAM) + box(266, 96, 108, 12, "#d9cdbd") + box(190, 144, 82, 8, "#d9cdbd") + box(368, 144, 82, 8, "#d9cdbd")
    o += glow(320, 150, 62) + dot(320, 150, 32, "#fff") + cross(320, 150, 21, "#e0424a")
    for x in (210, 240, 384, 414):
        for y in (168, 204, 240):
            o += box(x, y, 18, 22, "#7fb9d6" if r.random() < .5 else "#ffd889", 2)
    o += box(296, 236, 48, 64, "#5f93b5", 3) + line("M320 238v62", "#f4ecdf", 3) + box(284, 226, 72, 9, "#e0424a", 3)
    o += f'<g class="d"><path d="M66 300v-46q0 -8 8 -8h62l22 24h12q6 0 6 7v23z" fill="#fff"/><path d="M138 252h-10v20h28z" fill="#7fb9d6"/><path d="M66 280h110v8H66z" fill="#e0424a"/>{cross(98, 264, 11, "#e0424a")}<rect class="s" x="92" y="238" width="18" height="8" rx="3" fill="#ff5a5a"/></g>' + "".join(dot(x, 300, 11, INK) + dot(x, 300, 4, "#cfd3e8") for x in (92, 150))
    return line("M0 72H120l14 -26 20 58 18 -44 10 12H640", "#ff8f86", 4, ' class="c" pathLength="1" opacity=".9"') + o


def shield(x, y, s, fill, edge):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -92q40 26 78 24v54q0 62 -78 96q-78 -34 -78 -96v-54q38 2 78 -24z" fill="{fill}" stroke="{edge}" stroke-width="7"/></g>'


def security(r):
    o = glow(320, 186, 170) + shield(320, 186, 1.14, "#2f6fb0", "#bfe3ff") + shield(320, 186, .8, "#3d86c9", "#3d86c9")
    o += line("M298 178v-18q0 -24 22 -24t22 24v18", CREAM, 10) + box(286, 176, 68, 54, GOLD, 9) + dot(320, 198, 8, INK) + box(316.5, 200, 7, 17, INK, 3)
    for i, (x, y) in enumerate([(84, 110), (64, 190), (106, 258), (556, 104), (580, 186), (534, 260)]):
        o += f'<g class="h"{late(-i * .6)}>{dot(x, y, 17, RED)}{line(f"M{x - 6} {y - 6}l12 12M{x + 6} {y - 6}l-12 12", "#fff", 4)}</g>'
    return o


def bubble(x, y, w, h, c, right=False):
    t = f"M{x + (w - 30 if right else 30)} {y + h - 2}l{14 if right else -14} 22 {-34 if right else 34} -22z"
    return box(x, y, w, h, c, 16) + shape(t, c)


def assistant(r):
    o = glow(320, 190, 150) + robot(320, 302, 1.2)
    o += f'<g class="h">{bubble(70, 84, 158, 66, CREAM, True)}{line("M90 108h112M90 126h74", "#a392c9", 7)}</g>'
    return o + f'<g class="h"{late(-1.6)}>{bubble(414, 124, 158, 66, TEAL)}{line("M436 148h112M436 166h66", "#dffaf6", 7)}</g>'


def study(r):
    o = glow(320, 170, 170) + shape("M320 246Q232 200 128 224V120Q232 96 320 142z", CREAM) + shape("M320 246Q408 200 512 224V120Q408 96 320 142z", "#ffe9bd") + line("M320 142v104", "#c79a5c", 5)
    for i in range(4):
        o += line(f"M156 {146 + i * 18}Q230 {128 + i * 18} 296 {156 + i * 18}", "#b9a6d6", 5) + line(f"M344 {156 + i * 18}Q410 {128 + i * 18} 484 {146 + i * 18}", "#d9b98a", 5)
    o += shape("M128 224Q232 200 320 246Q408 200 512 224v14Q408 216 320 262Q232 216 128 238z", RED)
    o += shape("M320 46l92 32 -92 32 -92 -32z", INK) + shape("M268 92v22q52 24 104 0V92l-52 18z", "#2c2766") + line("M412 78v34", GOLD, 4) + f'<circle class="s" cx="412" cy="116" r="6" fill="{GOLD}"/>'
    return o + box(214, 268, 212, 14, TEAL, 4) + box(200, 284, 240, 16, "#8a5fb0", 4)


def car(x, y, c, s=1):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-52 0v-30q0 -10 10 -12l12 -28q4 -8 12 -8h36q8 0 12 8l12 28q10 2 10 12V0z" fill="{c}"/><path d="M-26 -44l9 -22h34l9 22z" fill="#bfe3ff"/><circle cx="-36" cy="-24" r="7" fill="{CREAM}"/><circle cx="36" cy="-24" r="7" fill="{CREAM}"/><path d="M-18 -18h36" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><path d="M-46 0h20v10h-20zM26 0h20v10h-20z" fill="{INK}"/></g>'


def parking(r):
    o = box(312, 120, 14, 180, "#cfd3e8") + glow(320, 100, 100) + box(264, 40, 110, 110, "#2f7fd0", 18, ' stroke="#fff" stroke-width="6"')
    o += f'<path d="M296 126V64h26q24 0 24 21t-24 21h-10v20zM312 92h8q10 0 10 -7.500t-10 -7.500h-8z" fill="#fff"/>'
    for x in (96, 216, 424, 544):
        o += line(f"M{x - 58} 300v-54", "#fff", 4, ' opacity=".55"')
    return o + car(96, 292, RED, .95) + car(216, 292, TEAL, .95) + f'<g class="d">{car(426, 292, GOLD, .95)}</g>' + line("M484 246h116v54", "#fff", 4, ' stroke-dasharray="10 10" opacity=".6"')


def music(r):
    o = glow(250, 176, 150) + f'<g class="r" style="transform-origin:250px 176px">{dot(250, 176, 104, "#14122f")}' + "".join(f'<circle cx="250" cy="176" r="{q}" fill="none" stroke="#3a3668" stroke-width="2"/>' for q in (90, 76, 62)) + dot(250, 176, 38, RED) + shape("M250 176L226 147A38 38 0 0 1 262 140z", "#f49a7c") + dot(250, 176, 6, CREAM) + "</g>"
    o += line("M368 76l-20 84 -34 34", "#dfe3ff", 8) + dot(368, 74, 12, "#dfe3ff")
    for i in range(7):
        h = r.randint(50, 150)
        o += f'<rect class="e"{late(-i * .35)} x="{420 + i * 25}" y="{292 - h}" width="15" height="{h}" rx="6" fill="{[TEAL, GOLD, RED][i % 3]}"/>'
    return o + f'<g class="h">{line("M96 112v-54l42 -10v54", CREAM, 6)}{dot(88, 114, 11, CREAM)}{dot(130, 104, 11, CREAM)}</g>'


def theatre(r):
    face = lambda x, y, c, up, tilt: f'<g transform="translate({x} {y}) rotate({tilt})"><path d="M-62 -66q62 24 124 0v66q0 62 -62 84q-62 -22 -62 -84z" fill="{c}"/><path d="M-40 -20q14 -16 30 0q-15 9 -30 0zM10 -20q14 -16 30 0q-15 9 -30 0z" fill="{INK}"/><path d="{"M-32 22q32 42 64 0q-32 16 -64 0z" if up else "M-30 46q30 -40 60 0q-30 -16 -60 0z"}" fill="{INK}"/></g>'
    o = shape("M0 0H132Q120 150 70 300H0z", "#a61f34") + shape("M640 0H508Q520 150 570 300h70z", "#a61f34") + "".join(line(f"M{x} 0Q{x - 4} 150 {x - 26} 300", "#6b1226", 8, ' opacity=".6"') + line(f"M{640 - x} 0Q{644 - x} 150 {666 - x} 300", "#6b1226", 8, ' opacity=".6"') for x in (36, 72, 108))
    return o + glow(320, 170, 200) + f'<g class="h">{face(390, 190, TEAL, False, 10)}</g><g class="h"{late(-2)}>{face(262, 162, CREAM, True, -9)}</g>'


def jobs(r):
    o = glow(320, 180, 170) + f'<g transform="rotate(-5 250 170)">{box(168, 52, 170, 220, CREAM, 10)}{dot(216, 104, 24, "#8a5fb0")}{shape("M190 146q0 -22 26 -22t26 22z", "#8a5fb0")}{line("M262 92h54M262 110h38M192 172h120M192 192h120M192 212h84", "#c9b48f", 7)}</g>'
    o += box(330, 176, 196, 124, "#8c5232", 14) + line("M394 176v-18q0 -12 12 -12h44q12 0 12 12v18", "#5f3420", 11) + box(330, 226, 196, 11, "#6d3d25") + box(412, 216, 32, 30, GOLD, 5)
    return o + f'<g class="s2">{dot(330, 92, 32, "#3aa675")}{line("M316 92l10 11 20 -22", "#fff", 8)}</g>'


def campus(r):
    o = glow(320, 180, 190) + shape("M320 74l176 72H144z", CREAM) + box(152, 146, 336, 15, "#e0cfae") + dot(320, 118, 15, "#8a5fb0")
    o += box(166, 161, 308, 118, "#5a3b78") + "".join(box(x, 161, 24, 118, CREAM) + box(x - 5, 161, 34, 9, "#e0cfae") for x in (178, 234, 290, 346, 402, 440)[:5]) + box(300, 212, 0, 0, INK)
    o += box(150, 279, 340, 11, "#e0cfae") + box(134, 290, 372, 10, CREAM) + line("M320 74V22", INK, 4) + f'<path class="f" d="M322 24l48 13 -48 14z" fill="{RED}"/>'
    return o + person(92, 300, TEAL, .72) + person(548, 300, RED, .72, "#c98a62") + person(588, 300, GOLD, .62)


def shop(r):
    o = glow(320, 190, 180) + box(164, 130, 312, 170, CREAM) + box(188, 196, 128, 74, "#8fd0e6", 4) + box(346, 190, 72, 110, "#8a5fb0", 4) + dot(406, 248, 5, GOLD)
    for i in range(8):
        o += shape(f"M{150 + i * 42.5} 104h42.5v40q-21 24 -42.5 0z", RED if i % 2 == 0 else "#fff6e4")
    o += box(150, 84, 340, 22, "#8c2f3c", 5) + box(206, 228, 26, 42, TEAL, 4) + box(244, 212, 24, 58, GOLD, 4) + box(278, 236, 24, 34, RED, 4)
    return o + f'<g class="h">{shape("M510 232h74l9 68h-92z", GOLD)}{line("M528 240v-16q0 -18 19 -18t19 18v16", INK, 5)}</g>'


def home(r):
    o = glow(320, 190, 180) + box(208, 166, 224, 134, CREAM) + shape("M320 62L176 174h288z", RED) + box(392, 84, 28, 58, "#8c2f3c") + box(296, 218, 54, 82, "#8a5fb0", 5) + dot(340, 260, 4.5, GOLD) + box(228, 192, 46, 42, "#ffd889", 4) + box(372, 192, 46, 42, "#ffd889", 4)
    o += line("M251 192v42M228 213h46M395 192v42M372 213h46", "#c79a5c", 4) + dot(128, 222, 44, "#2f8f83") + dot(104, 250, 32, "#2f8f83") + box(122, 250, 11, 50, "#5f3420")
    return o + f'<g class="h">{line("M520 196v72M520 250h20M520 266h16", GOLD, 11)}<circle cx="520" cy="172" r="23" fill="none" stroke="{GOLD}" stroke-width="12"/></g>'


def money(r):
    o = glow(320, 180, 170)
    for x, n in ((170, 3), (254, 5), (338, 7), (422, 9)):
        for i in range(n):
            o += box(x, 286 - i * 17, 70, 15, GOLD if i % 2 else "#f0a63f", 7)
    return o + line("M140 214L234 178 318 190 410 104 506 66", TEAL, 9, ' class="c" pathLength="1"') + shape("M522 54l-34 2 22 26z", TEAL) + f'<g class="h">{dot(104, 112, 40, GOLD)}<circle cx="104" cy="112" r="31" fill="none" stroke="#c77f2a" stroke-width="4"/>{line("M91 96h28M91 108h28M95 96q22 0 20 12t-22 12l20 18", "#8c5232", 5)}</g>'


def algorithms(r):
    P = {1: (320, 74), 2: (204, 156), 3: (436, 156), 4: (144, 246), 5: (262, 246), 6: (378, 246), 7: (496, 246)}
    path = [1, 3, 6]
    o = glow(320, 170, 180) + "".join(line(f"M{P[k // 2][0]} {P[k // 2][1]}L{P[k][0]} {P[k][1]}", GOLD if k in path else "#8d8ad0", 8 if k in path else 5) for k in range(2, 8))
    for i, (k, (x, y)) in enumerate(P.items()):
        o += dot(x, y, 29, GOLD if k in path else "#37358a", f' stroke="{CREAM}" stroke-width="5"') + "".join(box(x - 11 + j * 8, y + 9 - h, 6, h, INK if k in path else "#b9b7f2", 1) for j, h in enumerate(random.Random(k).sample([8, 13, 19], 3)))
    return o + f'<circle r="9" fill="#fff" class="mv"><animateMotion dur="4s" repeatCount="indefinite" path="M320 74L436 156L378 246"/></circle>'


def charts(r):
    o = glow(320, 180, 180) + box(128, 58, 330, 226, CREAM, 14) + line("M160 248h268M160 248V86", "#b9a6d6", 5)
    for i, h in enumerate((54, 88, 70, 118, 142)):
        o += box(182 + i * 48, 246 - h, 30, h, [TEAL, "#8a5fb0", TEAL, "#8a5fb0", GOLD][i], 4)
    o += line("M196 170L244 138 292 150 340 104 396 84", RED, 7, ' class="c" pathLength="1"')
    return o + f'<g class="h">{line("M500 236l44 50", "#8c5232", 17)}<circle cx="462" cy="192" r="52" fill="#bfe3ff" fill-opacity=".4" stroke="{INK}" stroke-width="11"/></g>'


def quiz(r):
    o = glow(320, 180, 180)
    for i, (x, y, on) in enumerate([(92, 72, 0), (92, 186, 1), (348, 72, 0), (348, 186, 0)]):
        o += box(x, y, 200, 90, "#3aa675" if on else CREAM, 16) + dot(x + 46, y + 45, 23, "#fff" if on else "#8a5fb0") + (line(f"M{x + 35} {y + 45}l9 10 16 -19", "#3aa675", 7) if on else "") + line(f"M{x + 88} {y + 36}h84M{x + 88} {y + 56}h52", "#dff5ea" if on else "#c9b48f", 7)
    return o


def people(r):
    o = glow(320, 180, 180) + person(226, 300, TEAL, 1.35) + person(414, 300, RED, 1.35, "#c98a62")
    return o + f'<g class="h">{bubble(232, 52, 82, 52, CREAM)}{"".join(dot(254 + i * 19, 78, 5, "#8a5fb0") for i in range(3))}</g><g class="h"{late(-1.5)}>{bubble(334, 36, 82, 52, GOLD, True)}{line("M356 62l9 10 19 -20", INK, 6)}</g>' + line("M262 262q58 34 116 0", CREAM, 9)


def chat(r):
    return glow(320, 180, 180) + f'<g class="h">{bubble(116, 64, 270, 92, CREAM)}{line("M146 96h196M146 120h128", "#b9a6d6", 9)}</g><g class="h"{late(-1.6)}>{bubble(258, 184, 270, 84, TEAL, True)}{line("M288 212h196M288 236h110", "#dffaf6", 9)}</g>'


def camera(r):
    o = glow(320, 180, 180) + box(176, 110, 288, 176, "#2c2766", 22) + shape("M256 110l18 -32h92l18 32z", "#2c2766") + dot(320, 198, 70, CREAM) + dot(320, 198, 56, INK) + dot(320, 198, 38, "#3d86c9") + dot(304, 182, 12, "#dff2ff") + box(404, 130, 34, 18, GOLD, 5)
    for x, y, a, b in ((126, 62, 1, 1), (514, 62, -1, 1), (126, 292, 1, -1), (514, 292, -1, -1)):
        o += line(f"M{x + 42 * a} {y}H{x}V{y + 38 * b}", GOLD, 8, ' class="s"')
    return o


def food(r):
    o = glow(320, 200, 170) + shape("M176 196h288q0 96 -96 100h-96q-96 -4 -96 -100z", RED) + box(160, 184, 320, 18, CREAM, 9) + shape("M206 186q20 -46 58 -28q26 -40 66 -12q44 -28 62 12q32 -4 42 28z", "#5fb36a") + dot(286, 168, 17, "#ff8a5c") + dot(360, 164, 17, GOLD)
    return o + "".join(line(f"M{x} 126q-16 -20 0 -40t0 -40", CREAM, 7, f' class="s"{late(-i)} opacity=".75"') for i, x in enumerate((268, 320, 372)))


def game(r):
    o = glow(320, 190, 180) + shape("M216 112h208q58 0 74 76q14 84 -30 96q-30 6 -56 -46H228q-26 52 -56 46q-44 -12 -30 -96q16 -76 74 -76z", "#4a46a8")
    o += box(204, 162, 66, 20, CREAM, 5) + box(227, 139, 20, 66, CREAM, 5)
    return o + "".join(f'<g class="s"{late(-i * .8)}>{dot(x, y, 13, c)}</g>' for i, (x, y, c) in enumerate([(406, 144, GOLD), (436, 172, RED), (376, 172, TEAL), (406, 200, "#8fe08f")])) + dot(320, 172, 11, "#2c2766")


def map_(r):
    o = glow(320, 190, 180) + shape("M130 120l126 -34v176l-126 34z", "#8fcf9a") + shape("M256 86l128 34v176l-128 -34z", "#bfe6b8") + shape("M384 120l126 -34v176l-126 34z", "#8fcf9a") + line("M150 258Q230 180 300 226T482 126", CREAM, 10, ' stroke-dasharray="20 14"')
    return o + f'<g class="h">{shape("M388 176q-52 -58 -52 -92a52 52 0 0 1 104 0q0 34 -52 92z", RED)}{dot(388, 84, 21, CREAM)}</g>'


def tasks(r):
    o = glow(320, 180, 180) + box(168, 62, 304, 232, CREAM, 16) + box(168, 62, 304, 52, RED, 16) + box(168, 96, 304, 20, RED) + "".join(box(x, 46, 15, 36, INK, 7) for x in (228, 398))
    for i in range(3):
        y = 148 + i * 46
        o += box(200, y - 14, 30, 30, "#3aa675" if i < 2 else "#e0cfae", 7) + (line(f"M207 {y + 1}l7 8 13 -15", "#fff", 6) if i < 2 else "") + line(f"M254 {y}h{[180, 140, 160][i]}", "#c9b48f", 9)
    return o


def code(r):
    o = glow(320, 176, 190) + box(162, 60, 316, 206, "#2c2766", 16) + box(176, 74, 288, 178, INK, 8)
    for i in range(6):
        x, y = 198 + r.choice([0, 22, 44]) * (0 < i < 5), 100 + i * 25
        a = r.randint(34, 76)
        o += line(f"M{x} {y}h{a}", [RED, TEAL, GOLD][i % 3], 9) + line(f"M{x + a + 20} {y}h{r.randint(40, 110)}", "#8d8ad0", 9)
    return o + shape("M116 266h408l26 34H90z", "#cfd3e8") + box(280, 266, 80, 9, "#8d8ad0", 4) + f'<rect class="s" x="410" y="219" width="12" height="20" fill="{CREAM}"/>'


DRAW = dict(hospital=hospital, security=security, assistant=assistant, study=study, parking=parking, music=music, theatre=theatre, jobs=jobs, campus=campus, shop=shop, home=home, money=money, algorithms=algorithms, charts=charts, quiz=quiz, people=people, chat=chat, camera=camera, food=food, game=game, map=map_, tasks=tasks, code=code)
SKIES = [("#10163a", "#3f3880", "#b9648c"), ("#2a2767", "#7d4f8f", "#e88a6c"), ("#14284f", "#2f5f86", "#d9a878"), ("#1c1140", "#5f2f72", "#dc7460"), ("#0f2a40", "#3d5590", "#c98aa2")]


def draw(name, which, alt):
    r = random.Random(int(hashlib.sha1(name.encode()).hexdigest()[:12], 16))
    a, b, c = r.choice(SKIES)
    sky = "".join(dot(r.randint(5, 635), r.randint(5, 190), r.choice([.8, 1, 1.5]), "#fff", f' opacity="{r.choice([.4, .6, .85])}"') for _ in range(40))
    hills = f'<path d="M0 {r.randint(226, 250)}q100 -{r.randint(20, 50)} 220 -6t200 -{r.randint(4, 20)} 220 {r.randint(0, 24)}V302H0z" fill="#1b1846" opacity=".5"/>'
    alt = alt.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" role="img" aria-label="{alt}"><defs><clipPath id="r"><rect width="640" height="360" rx="12"/></clipPath>'
            f'<linearGradient id="sky" x2=".4" y2="1"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
            '<radialGradient id="lamp"><stop stop-color="#ffe9b0" stop-opacity=".75"/><stop offset=".5" stop-color="#ffc98a" stop-opacity=".28"/><stop offset="1" stop-color="#ffb877" stop-opacity="0"/></radialGradient></defs>'
            '<style>.c{stroke-dasharray:1;animation:c 2.6s ease-out both}@keyframes c{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}.s{animation:s 2.6s ease-in-out infinite}@keyframes s{50%{opacity:.3}}.h{animation:h 5s ease-in-out infinite}@keyframes h{50%{transform:translateY(-8px)}}.d{animation:d 3s cubic-bezier(.2,.7,.2,1) both}@keyframes d{from{transform:translateX(-150px)}}.r{animation:r 9s linear infinite}@keyframes r{to{transform:rotate(360deg)}}.e{transform-origin:0 292px;animation:e 1.6s ease-in-out infinite}@keyframes e{50%{transform:scaleY(.45)}}.f{transform-origin:322px 37px;animation:f 3s ease-in-out infinite}@keyframes f{50%{transform:skewY(6deg)}}.s2{animation:s2 1s ease-out 1s both}@keyframes s2{from{opacity:0}}@media(prefers-reduced-motion:reduce){*{animation:none!important}.mv{display:none}}</style>'
            f'<g clip-path="url(#r)"><rect width="640" height="360" fill="url(#sky)"/>{sky}{hills}<rect y="300" width="640" height="60" fill="#141238"/><path d="M0 301h640" stroke="#ffe2c4" stroke-width="2" opacity=".25"/>{DRAW[which](r)}</g></svg>')
