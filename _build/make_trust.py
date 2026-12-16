#!/usr/bin/env python3
"""Trust pages: safety and eligibility, editorial policy (with corrections), Dr. Hill profile.
Reuses the article template from make_articles.py. Usage: python3 make_trust.py DESIGNS_DIR
Run polish.py on the three output files afterwards."""
import os
import re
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
BYLINE_OLD = "Medically reviewed by Dr. James O. Hill II, DO [pending review]"


def fix(fname, crumb=None, byline=None):
    path = os.path.join(OUT, fname)
    s = open(path, encoding="utf-8").read()
    s = s.replace(BYLINE_OLD, "Written by the Luxury Medical Group editorial team")
    if crumb:
        s = s.replace('<a href="Learn.dc.html" style="color: #A8A49C; text-decoration: none">Learn</a>',
                      '<a href="%s" style="color: #A8A49C; text-decoration: none">%s</a>' % crumb, 1)
    if byline:
        s = re.sub(r'(<span style="font-size: 14px; color: #A8A49C">)Written by the Luxury Medical Group editorial team · Updated December 14, 2026 · \d+ min read',
                   r'\g<1>' + byline, s, count=1)
    open(path, "w", encoding="utf-8").write(s)


# ======================= Safety and eligibility =======================
body = "\n\n".join([
    H2.format(id="how", t="How eligibility is decided"),
    P.format(t="Every member starts with a free consultation and a health intake covering your goals, medical history, current medications and allergies. Our clinical team reviews your intake, and any prescription requires a provider's approval after that evaluation. If a treatment is not a safe fit for you, we will tell you and talk through other options."),
    ul(["<strong>Free consultation.</strong> A private call about your goals and health history.",
        "<strong>Health intake.</strong> Medical history, medications, allergies and, where useful, recent lab results.",
        "<strong>Clinical review.</strong> Our clinical team builds a plan, and prescriptions require provider approval.",
        "<strong>Ongoing monitoring.</strong> Your care team checks in every week, and your plan is adjusted as you progress.",
        "<strong>Optional labs.</strong> A comprehensive lab panel is available for a one-time $300."]),
    H2.format(id="glp1", t="GLP-1 medicines: who they are for"),
    P.format(t="FDA-approved GLP-1 weight-management medicines such as Wegovy (semaglutide) and Zepbound (tirzepatide) are approved for adults with a body mass index (BMI) of 30 or higher, or 27 or higher with at least one weight-related condition such as high blood pressure, type 2 diabetes or high cholesterol. They are used alongside a reduced-calorie diet and increased physical activity."),
    table(["GLP-1 medicines are not used if you have", "Why"], [
        ["A personal or family history of medullary thyroid carcinoma (MTC)", "Both medicines carry an FDA boxed warning about thyroid C-cell tumors"],
        ["Multiple endocrine neoplasia syndrome type 2 (MEN 2)", "Same boxed warning"],
        ["A known serious allergy to the medicine or its ingredients", "Risk of serious allergic reaction"],
        ["Pregnancy, or plans to become pregnant soon", "Weight loss medicines are not used during pregnancy"],
    ]),
    P.format(t="Your provider will also review other conditions carefully before starting, including a history of pancreatitis, gallbladder disease, kidney disease, diabetic eye disease, severe digestive problems, depression or suicidal thoughts, and any upcoming surgery that needs anesthesia. Tell us about every medicine you take, especially insulin or sulfonylureas, which can raise the risk of low blood sugar."),
    H2.format(id="side", t="Side effects and when to get help"),
    P.format(t="The most common side effects of GLP-1 medicines are nausea, diarrhea, vomiting, constipation and stomach pain. They are usually strongest when starting or increasing a dose, and your care team will help you manage them with dose timing, hydration and protein-first meals."),
    ul(["<strong>Call 911 or go to an emergency room</strong> for severe stomach pain that does not go away (with or without vomiting), signs of a serious allergic reaction, or thoughts of harming yourself.",
        "<strong>Contact your care team right away</strong> for a lump or swelling in your neck, trouble swallowing, persistent vomiting or diarrhea, signs of dehydration, or pain in your upper right abdomen.",
        "<strong>Tirzepatide and birth control pills.</strong> Tirzepatide can make birth control pills less effective. Use a backup or non-oral method for 4 weeks after starting and after each dose increase."]),
    H2.format(id="peptides", t="Peptides: how we evaluate them"),
    P.format(t="Peptide options are reviewed one by one by your peptide specialist, based on your goals, health history and medications, and are considered only where legally available and clinically appropriate. Some peptides may not be appropriate during pregnancy or breastfeeding, with active or recent cancer, or for people under 18. Public pages on this site are educational and never include dosing."),
    H2.format(id="not", t="When telehealth is not the right fit"),
    ul(["Telehealth is not for emergencies. If you have a medical emergency, call 911.",
        "Our services are not a replacement for your primary care doctor, and we encourage you to keep them informed.",
        "If your health history means a treatment is not a safe fit, we will tell you and help you find the right next step."]),
])
faqs = [
    ("Who qualifies for GLP-1 weight loss medicine?", "FDA-approved GLP-1 weight-management medicines are approved for adults with a BMI of 30 or higher, or 27 or higher with at least one weight-related condition. Final eligibility is confirmed after your evaluation and requires provider approval."),
    ("Who should not take semaglutide or tirzepatide?", "People with a personal or family history of medullary thyroid carcinoma or MEN 2, a serious allergy to the medicine, or who are pregnant should not take them. Other conditions, such as a history of pancreatitis, are reviewed carefully before starting."),
    ("What are the most common side effects?", "Nausea, diarrhea, vomiting, constipation and stomach pain, usually strongest when starting or increasing a dose."),
    ("Do I need labs to start?", "Labs are not required for every plan. A comprehensive lab panel is available for a one-time $300, and your clinical team may recommend it based on your health history."),
]
sources = [
    ("FDA label: Wegovy (semaglutide) injection, DailyMed", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee06186f-2aa3-4990-a760-757579d8f77b"),
    ("FDA label: Zepbound (tirzepatide) injection, DailyMed", "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=487cd7e7-434c-4925-99fa-aa80b1cc776b"),
]
article("SafetyArticle.dc.html", "Safety and eligibility", "Safety · 2026",
        "Treatment safety and eligibility", 6,
        "Every Luxury Medical Group plan starts with a free consultation and health intake, and any prescription requires a provider's approval. FDA-approved GLP-1 medicines are for adults with a BMI of 30 or higher, or 27 or higher with a weight-related condition, and are not used with a personal or family history of medullary thyroid carcinoma or MEN 2, or during pregnancy. Peptides are reviewed one by one by your peptide specialist.",
        [("how", "How eligibility is decided"), ("glp1", "GLP-1 medicines"), ("side", "Side effects"), ("peptides", "Peptides"), ("not", "When telehealth is not a fit"), ("faq", "FAQ")],
        body, faqs, sources, 5200)
fix("SafetyArticle.dc.html", crumb=("About.dc.html", "About"), byline="Written by the Luxury Medical Group editorial team · Updated December 16, 2026")

# ======================= Editorial policy =======================
body = "\n\n".join([
    H2.format(id="who", t="Who writes our content"),
    P.format(t="Articles and peptide pages on this site are written by the Luxury Medical Group editorial team. Each page shows who wrote it and the date it was last updated. We are adding named clinical reviewers to our educational content, and pages that have been clinically reviewed will show the reviewer's name, credentials and review date."),
    H2.format(id="sources", t="How we research"),
    ul(["We rely on peer-reviewed research, FDA drug labels, clinical trial results and government health sources.",
        "Every article lists its sources at the bottom of the page so you can read them yourself.",
        "We describe what research shows in plain language and avoid promising specific results.",
        "Public pages never include dosing. Dosing is set by your care team after a medical evaluation."]),
    H2.format(id="independence", t="Independence and transparency"),
    P.format(t="Luxury Medical Group offers some of the treatments discussed on this site, and those pages say so and link to the related program. Educational pages explain the research whether or not we offer a treatment."),
    H2.format(id="updates", t="Keeping content current"),
    P.format(t="Health research and regulations change quickly. We aim to review our educational content at least once a year, and sooner when there is major new research, a new FDA decision or a change in what is legally available. The updated date at the top of each page shows when it last changed."),
    H2.format(id="corrections", t="Corrections"),
    P.format(t='If you see something that is wrong, out of date or unclear, please tell us. Email <a href="mailto:lmg@luxurymedicalgroup.com">lmg@luxurymedicalgroup.com</a> or call or text <a href="tel:+17206158162">(720) 615-8162</a> with the page and what needs fixing. We review every report, correct confirmed errors promptly and update the date on the page.'),
    H2.format(id="advice", t="Not medical advice"),
    P.format(t="Content on this site is educational and is not a substitute for medical advice from a licensed professional who knows your health history. If you have a medical emergency, call 911."),
])
faqs = [
    ("Who writes Luxury Medical Group's articles?", "The Luxury Medical Group editorial team. Each page shows its author, its last updated date and its sources."),
    ("How do I report an error?", "Email lmg@luxurymedicalgroup.com or call or text (720) 615-8162 with the page and the issue. We correct confirmed errors promptly."),
]
article("EditorialArticle.dc.html", "Editorial and medical content policy", "Our standards",
        "Editorial and medical content policy", 3,
        "Our educational content is written by the Luxury Medical Group editorial team using peer-reviewed research, FDA labels and government sources, which are listed on every page. Pages show their last updated date, never include dosing, and are corrected promptly when we find or are told about an error.",
        [("who", "Who writes our content"), ("sources", "How we research"), ("independence", "Independence"), ("updates", "Keeping content current"), ("corrections", "Corrections"), ("advice", "Not medical advice")],
        body, faqs, [], 3600)
fix("EditorialArticle.dc.html", crumb=("About.dc.html", "About"), byline="Luxury Medical Group · Updated December 16, 2026")

# ======================= Dr. Hill profile =======================
photo = '<img src="/_blob/57f957bdc34ee36ccad8e4ee19ca49cc" alt="Dr. James O. Hill II, DO, medical director of Luxury Medical Group" style="width: 100%; max-width: 420px; aspect-ratio: 4 / 5; object-fit: cover; object-position: center top; display: block; border: 1px solid #2A2722">'
body = "\n\n".join([
    photo,
    table(["", ""], [
        ["Role", "Medical director, Luxury Medical Group"],
        ["Specialty", "Emergency medicine, board certified"],
        ["Degree", "Doctor of Osteopathic Medicine (DO)"],
        ["Medical school", "Nova Southeastern University College of Osteopathic Medicine, Fort Lauderdale, Florida"],
        ["Specialty training", "Jackson Memorial Hospital and Mount Sinai Hospital, Miami"],
        ["Military service", "U.S. Army ER physician and flight surgeon"],
        ["Licensed in", "All 50 states"],
    ]),
    H2.format(id="about", t="About Dr. Hill"),
    P.format(t="James O. Hill II, DO, is a specialist in osteopathic medicine and a board-certified emergency physician with a background in the military and in addiction treatment. He brings valuable experience, specialized training and a compassionate approach to every patient."),
    H2.format(id="army", t="Military service"),
    P.format(t="In the United States Army, Dr. Hill served as an ER physician with the 86th Combat Support Hospital in Baghdad. His other roles in uniform included flight surgeon, commanding officer of Emergency Medical Services, and director of the Emergency Department of the 121st Combat Hospital in Seoul, South Korea."),
    H2.format(id="practice", t="Practice and focus"),
    P.format(t="Since leaving the military, Dr. Hill has practiced as an ER physician, a specialist in hyperbaric wound care and a director of medicine. He founded and directed the North Star Treatment Center for Addiction. As an addiction specialist, he has seen firsthand the harm that prescription painkillers such as opioids and benzodiazepines can cause, which led him to focus on alternatives to these traditional options."),
    P.format(t="At Luxury Medical Group, Dr. Hill oversees clinical protocols and safety."),
])
faqs = [
    ("Who is the medical director of Luxury Medical Group?", "Dr. James O. Hill II, DO, a board-certified emergency physician and U.S. Army veteran."),
    ("Where is Dr. Hill licensed?", "Dr. Hill is licensed to practice in all 50 states."),
]
article("DrHill.dc.html", "Dr. James O. Hill II, DO", "Medical director",
        "Dr. James O. Hill II, DO", 3,
        "Dr. James O. Hill II, DO, is the medical director of Luxury Medical Group. He is a board-certified emergency physician, a U.S. Army veteran who served as an ER physician in Baghdad and as a flight surgeon, and the founder of the North Star Treatment Center for Addiction. He is licensed in all 50 states and oversees clinical protocols and safety at Luxury Medical Group.",
        [("about", "About Dr. Hill"), ("army", "Military service"), ("practice", "Practice and focus"), ("faq", "FAQ")],
        body, faqs, [], 3600)
fix("DrHill.dc.html", crumb=("About.dc.html", "About"), byline="Medical director · Luxury Medical Group")
# the credentials table has no header row
p = os.path.join(OUT, "DrHill.dc.html")
s = open(p, encoding="utf-8").read()
s = re.sub(r'<thead><tr[^>]*><th[^>]*></th><th[^>]*></th></tr></thead>\n', '', s, count=1)
s = s.replace('min-width: 600px; ', '', 1)
open(p, "w", encoding="utf-8").write(s)
print("trust pages written")
