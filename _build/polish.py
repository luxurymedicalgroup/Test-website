#!/usr/bin/env python3
"""Apply the live-site look (Cinzel/Jost, gold gradient pill buttons, gold headline words, arched video)
to the LMG design-canvas pages in place. Safe to run more than once."""
import re
import sys
import glob
import os

SRC = sys.argv[1]
GOLD_BTN = ("background: linear-gradient(120deg, #8B6B2F, #C9A45C 38%, #F3DFA6 52%, #C9A45C 66%, #8B6B2F); "
            "color: #140F04; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px")
FONT_LINK_OLD = "family=Cormorant+Garamond:wght@500;600"
FONT_LINK_NEW = "family=Cinzel:wght@500;600;700"

# Gold words for each page's main headline: (file, phrase inside the h1)
GOLD_WORDS = {
    "Main.dc.html": "longevity care, nationwide",
    "WeightManagement.dc.html": "medical weight management",
    "Memberships.dc.html": "and pricing",
    "About.dc.html": "of a private practice",
    "FirstResponders.dc.html": "for those who serve",
    "Locations.dc.html": "Serving patients nationwide.",
    "Learn.dc.html": "healthy aging",
    "Partners.dc.html": "Expand your possibilities.",
    "RetatrutideArticle.dc.html": "when it may be available",
    "PeptidesArticle.dc.html": "using them together",
    "ExerciseArticle.dc.html": "getting the most from your GLP-1",
    "RecoveryService.dc.html": "physician-guided recovery plan",
    "PeptideLibrary.dc.html": "every peptide we offer",
    "PeptidesRecoveryArticle.dc.html": "how they may support healing",
}
GOLD_SPAN = ('<span style="background: linear-gradient(100deg, #8B6B2F, #F3DFA6 28%, #C9A45C 50%, #F3DFA6 72%, #8B6B2F); '
             '-webkit-background-clip: text; background-clip: text; color: transparent; -webkit-text-fill-color: transparent">%s</span>')


def polish(path):
    s = open(path, encoding="utf-8").read()
    name = os.path.basename(path)
    s = s.replace(FONT_LINK_OLD, FONT_LINK_NEW).replace(FONT_LINK_OLD.replace(";", "&#59;"), FONT_LINK_NEW)
    s = s.replace("'Cormorant Garamond', serif", "Cinzel, Georgia, serif")
    s = s.replace("font-family: Inter, sans-serif", "font-family: Jost, system-ui, sans-serif")
    s = s.replace("family=Inter:wght@400;500;600", "family=Jost:wght@300;400;500;600")
    s = s.replace("font: 500 14px Inter, sans-serif", "font: 500 14px Jost, sans-serif")

    # Primary buttons: <a> or <button> with the flat gold fill become gradient pills.
    def btn(m):
        tag = m.group(0)
        if "border-radius: 999px" in tag:
            return tag
        return re.sub(r"background: #C9A45C; color: #0B0B0C", GOLD_BTN, tag, count=1)
    s = re.sub(r"<(?:a|button)\b[^>]*background: #C9A45C; color: #0B0B0C[^>]*>", btn, s)

    # Secondary outline buttons become pills.
    def outline(m):
        tag = m.group(0)
        if "border-radius" in tag or "padding: 15px" not in tag:
            return tag
        return tag.replace("border: 1px solid #C9A45C;", "border: 1px solid #C9A45C; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px; background: rgba(5,5,5,0.4);", 1)
    s = re.sub(r"<a\b[^>]*border: 1px solid #C9A45C;[^>]*>", outline, s)

    # Headlines: uppercase Cinzel with tracking, slightly smaller since Cinzel runs wide.
    def h1(m):
        tag = m.group(0)
        if "text-transform: uppercase" in tag:
            return tag
        tag = re.sub(r"font-size: (\d+)px", lambda k: "font-size: %dpx" % round(int(k.group(1)) * 0.82), tag, count=1)
        return tag.replace("line-height: 1.05", "line-height: 1.12").replace('">', '; text-transform: uppercase; letter-spacing: 0.04em">', 1)
    s = re.sub(r"<h1 style=\"[^\"]*\">", h1, s, count=1)
    # Section headings: Cinzel is wide, so scale big serif h2s down a little.
    def h2(m):
        tag = m.group(0)
        if "data-polished" in tag:
            return tag
        tag = re.sub(r"font-size: (\d+)px", lambda k: "font-size: %dpx" % round(int(k.group(1)) * 0.86), tag, count=1)
        return tag.replace("<h2 ", "<h2 data-polished ", 1)
    s = re.sub(r"<h2 [^>]*font-family: Cinzel[^>]*>", h2, s)

    phrase = GOLD_WORDS.get(name)
    if phrase and GOLD_SPAN.split("%s")[0] not in s:
        m = re.search(r"(<h1[^>]*>)(.*?)(</h1>)", s, re.S)
        if m and phrase in m.group(2):
            inner = m.group(2).replace(phrase, GOLD_SPAN.replace("%s", phrase), 1)
            s = s[:m.start(2)] + inner + s[m.end(2):]

    # Arched frame for the vertical intro video, soft gold ring on the hero video.
    s = s.replace("aspect-ratio: 9 / 16; object-fit: cover; background: #000; border: 1px solid #2A2722;",
                  "aspect-ratio: 9 / 16; object-fit: cover; background: #000; border: 1px solid #C9A45C; border-radius: 999px 999px 22px 22px; box-shadow: 0 0 0 8px rgba(201,164,92,0.07), 0 40px 90px rgba(0,0,0,0.7);")
    s = s.replace("aspect-ratio: 16 / 9; object-fit: cover; background: #000; border: 1px solid #2A2722;",
                  "aspect-ratio: 16 / 9; object-fit: cover; background: #000; border: 1px solid #C9A45C; border-radius: 22px; box-shadow: 0 0 0 8px rgba(201,164,92,0.07), 0 40px 90px rgba(0,0,0,0.7);")
    open(path, "w", encoding="utf-8").write(s)


for f in sorted(glob.glob(os.path.join(SRC, "*.dc.html"))):
    polish(f)
print("polished")
