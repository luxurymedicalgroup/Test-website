#!/usr/bin/env python3
"""Hormone support (peptide-based) service page. Usage: python3 make_hormone.py DESIGNS_DIR
Run polish.py on the output afterwards."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
src = open(os.path.join(HERE, "make_articles.py"), encoding="utf-8").read().split("# ---------- Article 1")[0]
ns = {"__name__": "tmpl"}
sys_argv = sys.argv
sys.argv = ["x", OUT]
exec(compile(src, "make_articles_template", "exec"), ns)
sys.argv = sys_argv
article, H2, P, table, ul = ns["article"], ns["H2"], ns["P"], ns["table"], ns["ul"]

body = "\n\n".join([
    H2.format(id="why", t="Why hormones change with age"),
    P.format(t="Hormones such as testosterone, estrogen and growth hormone shape energy, body composition, sleep, mood, recovery and libido. Their levels shift with age. In the Baltimore Longitudinal Study of Aging, men's total and free testosterone declined steadily with age, and growth hormone release also falls as we get older. For women, perimenopause and menopause bring large hormonal changes."),
    P.format(t="Many people notice it as lower energy, harder-to-keep muscle, more belly fat, poorer sleep, slower recovery or lower drive, and wonder whether hormones play a part."),
    H2.format(id="peptides", t="How peptides support your hormones"),
    P.format(t="Our hormone support program uses peptides, not hormone replacement. Rather than adding hormones directly, these peptides work by signaling the body's own glands to support its natural hormone release."),
    table(["Peptide group", "How it works", "Examples"], [
        ['Growth hormone releasing peptides', "Signal the pituitary gland to release more of your own growth hormone", '<a href="Pep_sermorelin.dc.html">Sermorelin</a>, <a href="Pep_cjc_1295_ipamorelin.dc.html">CJC-1295 + ipamorelin</a>, <a href="Pep_tesamorelin.dc.html">tesamorelin</a>'],
        ['Reproductive axis peptides', "Act on the brain's signals (GnRH) that drive testosterone and estrogen production", '<a href="Pep_kisspeptin.dc.html">Kisspeptin</a>, <a href="Pep_gonadorelin.dc.html">gonadorelin</a>'],
        ['Libido support', "Acts on brain pathways involved in sexual desire", '<a href="Pep_pt_141.dc.html">PT-141</a>'],
        ['Sleep and recovery', "Supports the deep sleep when much of the body's growth hormone is released", '<a href="Pep_dsip.dc.html">DSIP</a>'],
    ]),
    P.format(t="Your peptide specialist recommends options based on your goals, symptoms, health history and any lab results, and considers peptides only where legally available and clinically appropriate."),
    H2.format(id="how", t="How the program works"),
    ul(["<strong>Free consultation.</strong> A private call about your symptoms, goals and health history.",
        "<strong>Optional lab panel.</strong> A comprehensive panel, available for a one-time $300, shows where your hormone levels stand before you start.",
        "<strong>Your personalized plan.</strong> Our clinical team builds your plan, and your peptide specialist selects your peptide options.",
        "<strong>Cold-shipped to your door.</strong> Orders arrive in temperature-controlled packaging.",
        "<strong>Weekly check-ins.</strong> Your care team checks in every week and adjusts your plan as you progress."]),
    H2.format(id="pair", t="Hormones and metabolism work together"),
    P.format(t="Excess body fat, poor sleep and chronic stress all affect hormone balance. That is why hormone support often pairs with our medical weight management, sleep strategy and strength training guidance, so your plan works on the whole picture."),
    H2.format(id="cost", t="Memberships"),
    P.format(t='Peptide memberships start at $499 per month for 3 peptides (Triple Stack) or $699 per month for 4 (Quad Stack). Plans that add a GLP-1 program run $699 to $999 per month. There are no startup fees, and you can cancel anytime before your next billing date. <a href="Memberships.dc.html">Compare memberships</a>.'),
])
faqs = [
    ("Do you offer testosterone or hormone replacement therapy?", "Our hormone support program uses peptides that signal the body's own hormone release rather than hormone replacement. Your peptide specialist will discuss which options fit your goals."),
    ("Which peptides support hormones?", "Growth hormone releasing peptides such as sermorelin, CJC-1295 with ipamorelin and tesamorelin, reproductive axis peptides such as kisspeptin and gonadorelin, and PT-141 for libido, among others."),
    ("Do I need labs?", "Labs are optional and available for a one-time $300. Many members choose them to see where their hormone levels stand before starting."),
    ("Is hormone support for men and women?", "Yes. Plans are personalized to your goals, symptoms and health history."),
]
sources = [
    ("Harman et al.: Longitudinal effects of aging on serum total and free testosterone levels in healthy men (JCEM, 2001)", "https://academic.oup.com/jcem/article/86/2/724/2849467"),
    ("Walker: Sermorelin, a better approach to management of adult-onset growth hormone insufficiency? (Clinical Interventions in Aging, 2006)", "https://pubmed.ncbi.nlm.nih.gov/18046908/"),
    ("Skorupskaite et al.: The kisspeptin-GnRH pathway in human reproductive health and disease (Human Reproduction Update, 2014)", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4063702/"),
]
article("HormoneService.dc.html", "Hormone support", "Hormone support · Telehealth",
        "Hormone support with peptides", 5,
        "Luxury Medical Group's hormone support program uses peptides that signal your body's own hormone release, such as growth hormone releasing peptides, kisspeptin and gonadorelin, rather than hormone replacement. It starts with a free consultation and an optional $300 lab panel, and your peptide specialist builds a plan around your goals with weekly check-ins from your care team.",
        [("why", "Why hormones change"), ("peptides", "How peptides help"), ("how", "How it works"), ("pair", "Hormones and metabolism"), ("cost", "Memberships"), ("faq", "FAQ")],
        body, faqs, sources, 4800)
p = os.path.join(OUT, "HormoneService.dc.html")
s = open(p, encoding="utf-8").read()
s = s.replace("Medically reviewed by Dr. James O. Hill II, DO [pending review]", "Written by the Luxury Medical Group editorial team")
s = s.replace('<a href="Learn.dc.html" style="color: #A8A49C; text-decoration: none">Learn</a> / ', '', 1)
open(p, "w", encoding="utf-8").write(s)
print("hormone page written")
