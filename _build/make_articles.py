#!/usr/bin/env python3
"""Generate Learning Center article artboards (.dc.html) in the design's original style.
polish.py is run afterwards to apply the live-site look."""
import html
import sys

OUT = sys.argv[1]

H2 = '<h2 id="{id}" style="margin: 18px 0 0; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 36px; color: #F5F3EE">{t}</h2>'
P = '<p style="margin: 0">{t}</p>'
TH = '<th style="padding: 12px 10px; border-bottom: 1px solid #3A362F">{t}</th>'
TD = '<td style="padding: 12px 10px; border-bottom: 1px solid #2A2722">{t}</td>'
FAQ = '<details{open} style="border-bottom: 1px solid #2A2722; padding: 16px 0"><summary style="font-weight: 500; color: #F5F3EE">{q}</summary><p style="margin: 10px 0 0">{a}</p></details>'


def table(head, rows):
    return ('<div style="overflow-x: auto">\n<table style="width: 100%; min-width: 600px; border-collapse: collapse; font-size: 15px">\n'
            '<thead><tr style="text-align: left; color: #C9A45C; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase">'
            + "".join(TH.format(t=h) for h in head) + '</tr></thead>\n<tbody>\n'
            + "\n".join("<tr>" + "".join(TD.format(t=c) for c in r) + "</tr>" for r in rows)
            + '\n</tbody>\n</table>\n</div>')


def ul(items):
    return '<ul style="margin: 0; padding-left: 22px; display: flex; flex-direction: column; gap: 8px">' + "".join("<li>%s</li>" % i for i in items) + "</ul>"


def article(fname, title_tag, eyebrow, h1, minutes, quick, toc, body, faqs, sources, height):
    toc_html = "".join('<a href="#%s">%s</a>' % (i, t) for i, t in toc)
    faq_html = "\n".join(FAQ.format(open=" open" if n == 0 else "", q=q, a=a) for n, (q, a) in enumerate(faqs))
    src_html = "\n".join('<a href="%s">%s</a>' % (u, t) for t, u in sources)
    doc = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%(title_tag)s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
body{margin:0;background:#0B0B0C}
a{color:#C9A45C}a:hover{color:#E2C68A}
details summary{cursor:pointer;list-style:none}
</style>
</helmet>
<div style="background: #0B0B0C; color: #F5F3EE; font-family: Inter, sans-serif; line-height: 1.7">
<dc-import name="Header" hint-size="100%%,88px"></dc-import>

<article style="max-width: 820px; margin: 0 auto; padding: 32px 32px 88px; display: flex; flex-direction: column; gap: 22px; font-size: 17px; color: #D9D5CC">
<nav aria-label="Breadcrumb" style="font-size: 13px; color: #8E8A82"><a href="Main.dc.html" style="color: #A8A49C; text-decoration: none">Home</a> / <a href="Learn.dc.html" style="color: #A8A49C; text-decoration: none">Learn</a> / %(crumb)s</nav>
<span style="color: #C9A45C; font-size: 12px; letter-spacing: 0.24em; text-transform: uppercase">%(eyebrow)s</span>
<h1 style="margin: 0; font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 54px; line-height: 1.08; color: #F5F3EE">%(h1)s</h1>
<span style="font-size: 14px; color: #A8A49C">Written by the Luxury Medical Group editorial team · Updated December 14, 2026 · %(minutes)s min read</span>

<aside aria-label="Quick answer" style="background: #121211; border: 1px solid #C9A45C; padding: 26px 28px; display: flex; flex-direction: column; gap: 8px">
<strong style="color: #C9A45C; font-size: 12px; letter-spacing: 0.2em; text-transform: uppercase">Quick answer</strong>
<p style="margin: 0; color: #F5F3EE">%(quick)s</p>
</aside>

<nav aria-label="On this page" style="border-top: 1px solid #2A2722; border-bottom: 1px solid #2A2722; padding: 18px 0; font-size: 15px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 6px 24px">
%(toc)s
</nav>

%(body)s

<div style="display: flex; flex-wrap: wrap; gap: 14px">
<a href="Main.dc.html#book" style="background: #C9A45C; color: #0B0B0C; text-decoration: none; font-weight: 600; padding: 16px 26px">Book a free consultation</a>
<a href="Memberships.dc.html" style="border: 1px solid #C9A45C; color: #F5F3EE; text-decoration: none; padding: 15px 26px">Compare memberships</a>
</div>

<h2 id="faq" style="margin: 26px 0 4px; font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 36px; color: #F5F3EE">Frequently asked questions</h2>
%(faqs)s

<section aria-label="Sources" style="margin-top: 18px; font-size: 13px; color: #8E8A82; display: flex; flex-direction: column; gap: 4px">
<strong style="color: #A8A49C">Sources</strong>
%(sources)s
<span>This article is educational and is not medical advice.</span>
</section>
</article>

<dc-import name="Footer" hint-size="100%%,440px"></dc-import>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":%(height)d}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
""" % dict(title_tag=title_tag, crumb=eyebrow.split(" · ")[0], eyebrow=eyebrow, h1=h1, minutes=minutes, quick=quick,
           toc=toc_html, body=body, faqs=faq_html, sources=src_html, height=height)
    with open("%s/%s" % (OUT, fname), "w", encoding="utf-8") as f:
        f.write(doc)


# ---------- Article 1: GLP-1s and peptides ----------
body1 = "\n\n".join([
    H2.format(id="why", t="Why combine GLP-1s with other peptides?"),
    P.format(t="GLP-1 medicines such as semaglutide and tirzepatide are peptides themselves: short chains of amino acids that copy natural hormones. Appetite and blood sugar are controlled by several hormones at once, so researchers have tested whether pairing a GLP-1 with a second hormone-like peptide adds to the effect. That is where the strongest evidence for combining peptides comes from."),
    H2.format(id="strong", t="Strong evidence: combining weight-loss hormones"),
    P.format(t="Large, placebo-controlled trials show that combining hormone pathways can produce more weight loss than one pathway alone. In the REDEFINE 1 trial, cagrilintide (an amylin peptide) plus semaglutide produced an average 20.4% weight loss at 68 weeks, compared with 3.0% on placebo, and beat either drug used by itself."),
    table(["Treatment", "Hormones it acts on", "Average weight loss in key trial", "Status"], [
        ["Semaglutide", "GLP-1", "14.9% at 68 weeks", "FDA approved"],
        ["Tirzepatide", "GIP + GLP-1", "20.9% at 72 weeks", "FDA approved"],
        ["CagriSema (cagrilintide + semaglutide)", "Amylin + GLP-1", "20.4% at 68 weeks", "Investigational"],
        ["Retatrutide", "GIP + GLP-1 + glucagon", "28.3% at 80 weeks", "Investigational"],
    ]),
    '<p style="margin: 0; font-size: 14px; color: #A8A49C">Separate trials enrolled different patients, so results are not directly comparable.</p>',
    H2.format(id="early", t="Early evidence: recovery and wellness peptides"),
    P.format(t="Peptides discussed for recovery and wellness, such as BPC-157, TB-500 and MOTS-c, have far less human research. For BPC-157, the human data consist of three small uncontrolled pilot studies with about 30 people in total. No controlled trial has tested these peptides together with a GLP-1 medicine, so claims that they \"stack\" with GLP-1s for better results are not yet supported by human evidence."),
    P.format(t="Their legal status is also changing. In July 2026 an FDA advisory committee recommended allowing six peptides, including BPC-157, TB-500 and MOTS-c, to be compounded with a prescription, against the advice of FDA's own scientists. Even if that is adopted, compounding access is not FDA approval, and there are still no validated doses or long-term safety data."),
    H2.format(id="fit", t="Where peptides can fit in your plan"),
    ul(["Your peptide specialist reviews whether any peptide suits your goals, history and other medications.",
        "Peptides are considered only where they are legally available and clinically appropriate.",
        "We tell you which options have strong human evidence and which are early research.",
        "Nutrition, strength training and sleep stay at the center of every plan."]),
])
faqs1 = [
    ("Can I take peptides with semaglutide or tirzepatide?", "Possibly, but only with a provider's review. Combinations of approved hormone peptides are well studied; most wellness peptides have not been tested alongside GLP-1s."),
    ("Which peptide combination has the most evidence?", "Combinations that target several weight-loss hormones, such as tirzepatide (GIP and GLP-1) and cagrilintide plus semaglutide, have the strongest evidence from large trials."),
    ("Are compounded peptides FDA approved?", "No. Compounded medicines are not reviewed by the FDA for safety, effectiveness or manufacturing quality before they are sold."),
    ("Does Luxury Medical Group offer peptide therapy?", "Yes. Our peptide specialists consider peptide options only where they are legally available and clinically appropriate for you."),
]
sources1 = [
    ("American College of Cardiology: REDEFINE 1 and REDEFINE 2 (2025)", "https://www.acc.org/latest-in-cardiology/journal-scans/2025/07/02/14/43/redefine-1-and-redefine-2"),
    ("American Diabetes Association: CagriSema trial results (2025)", "https://diabetes.org/newsroom/press-releases/cagrisema-demonstrates-significant-weight-loss-adults-obesity"),
    ("Eli Lilly: retatrutide TRIUMPH-1 results (2026)", "https://investor.lilly.com/news-releases/news-release-details/lillys-triple-agonist-retatrutide-delivered-powerful-weight-loss"),
    ("Pharmacy Times: BPC-157 evidence review (2026)", "https://www.pharmacytimes.com/view/heal-or-harm-body-protective-compound-157-in-the-gray-zone"),
    ("AJMC: what to know about FDA's peptide reversal (2026)", "https://ajmc.com/view/5-things-to-know-about-the-fda-s-peptide-reversal"),
    ("WebMD: semaglutide and tirzepatide trial comparison", "https://www.webmd.com/obesity/retatrutide-fda-approval-access"),
]
article("PeptidesArticle.dc.html", "Article: GLP-1s and peptides",
        "Peptides · 2026 update",
        "GLP-1s and peptides: what the research says about using them together", 8,
        "The strongest evidence for pairing peptides comes from combining weight-loss hormones: tirzepatide (GIP and GLP-1) and cagrilintide plus semaglutide each produced more weight loss in large trials than a single hormone alone. Recovery peptides such as BPC-157 have very little human research and have not been tested alongside GLP-1s. Your peptide specialist will help decide what fits your plan.",
        [("why", "Why combine them?"), ("strong", "Strong evidence"), ("early", "Early evidence"), ("fit", "Where peptides fit"), ("faq", "FAQ")],
        body1, faqs1, sources1, 4300)

# ---------- Article 2: Exercise and nutrition on GLP-1s ----------
body2 = "\n\n".join([
    H2.format(id="muscle", t="What happens to muscle on a GLP-1"),
    P.format(t="GLP-1 medicines reduce appetite, and eating much less means the body loses some lean tissue along with fat. Studies estimate that 25% to 40% of the weight lost on these medicines can come from fat-free mass. Not all of that is muscle, since fat-free mass also includes water and organ tissue, but protecting muscle matters for strength, metabolism and keeping weight off."),
    H2.format(id="strength", t="Why strength training is key"),
    P.format(t="Resistance training is the best-established way to protect muscle and function while losing weight. In a 2026 Nature Medicine trial of 111 adults taking tirzepatide for 40 weeks, people who added strength training gained about 15% in strength, while those on the medication alone lost about 8%."),
    table(["Strength plan for beginners", "What to do"], [
        ["How often", "At least 2 sessions a week, building to 3"],
        ["Exercises", "6 per session: 2 push, 2 pull, 2 lower body"],
        ["Sets and reps", "3 sets of 8–10, stopping with 2–3 reps left"],
        ["Equipment", "Weights, machines, bands or body weight all count"],
    ]),
    H2.format(id="protein", t="Why protein and diet quality matter"),
    P.format(t="Adequate protein gives muscle what it needs to repair while you eat less overall. Reviews commonly suggest about 1.2 to 1.6 grams of protein per kilogram of body weight per day, and a joint nutrition advisory suggests a simpler range of 80 to 120 grams per day. People with kidney disease may need less, so your provider should set your target."),
    ul(["Eat protein first at each meal, before appetite fades.",
        "Choose smaller, more frequent meals if nausea or fullness is a problem.",
        "Lean on easy proteins: Greek yogurt, eggs, cottage cheese, fish and poultry.",
        "Include vegetables, fruit, whole grains and fluids to support digestion and energy."]),
    H2.format(id="results", t="Keeping your results"),
    P.format(t="Medication changes appetite, but habits decide what happens over the long term. Building strength, eating enough protein and staying active help ensure that most of the weight you lose is fat and that you keep the muscle that supports your metabolism."),
    H2.format(id="lmg", t="How we support you"),
    ul(["Weekly check-ins with your care coordinator team to keep you on track.",
        "Nutrition and body-composition guidance built around your plan.",
        "A provider who adjusts treatment as your body changes.",
        "Co-founder Nicole Reinhardt brings a background in personal training and nutrition coaching."]),
])
faqs2 = [
    ("Do I need to exercise while taking a GLP-1?", "Exercise is strongly recommended. Strength training helps protect muscle and strength while you lose weight."),
    ("How much protein should I eat on semaglutide or tirzepatide?", "Many experts suggest about 80 to 120 grams a day, or 1.2 to 1.6 grams per kilogram of body weight. Your provider should confirm your target."),
    ("Will I lose muscle on a GLP-1?", "Some lean mass loss is common with any large weight loss. Strength training and enough protein are the best-proven ways to limit it."),
    ("Is cardio enough?", "Cardio supports heart health and calorie burn, but strength training is what best protects muscle. A mix of both is ideal."),
]
sources2 = [
    ("National Geographic: building muscle while taking GLP-1s (2026)", "https://www.nationalgeographic.com/health/article/glp-1-weight-loss-maintain-muscle-strength"),
    ("Tinsley and Heymsfield: body composition and GLP-1 treatment (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11450469/"),
    ("Nutrition support on GLP-1 therapy (PubMed review)", "https://pubmed.ncbi.nlm.nih.gov/40401903/"),
    ("Preserving muscle during obesity medication therapy (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11611443/"),
]
article("ExerciseArticle.dc.html", "Article: exercise and nutrition on GLP-1s",
        "Weight management · 2026 update",
        "Why exercise and diet are key to getting the most from your GLP-1", 7,
        "GLP-1 medicines reduce appetite, but 25% to 40% of the weight lost can be lean mass. Strength training at least twice a week and eating enough protein, about 80 to 120 grams a day for many adults, help protect muscle and strength so the weight you lose is mostly fat and stays off.",
        [("muscle", "Muscle on a GLP-1"), ("strength", "Strength training"), ("protein", "Protein and diet"), ("results", "Keeping your results"), ("lmg", "How we support you"), ("faq", "FAQ")],
        body2, faqs2, sources2, 4500)
print("written")

# ---------- Article 3: Peptides and injury recovery ----------
if "--recovery" in sys.argv:
    body3 = "\n\n".join([
        H2.format(id="healing", t="How injuries heal"),
        P.format(t="Soft-tissue healing runs in three overlapping stages: inflammation, which clears damage; repair, when new blood vessels and collagen form; and remodeling, when that new tissue is strengthened by load over weeks to months. Tendons and ligaments have a limited blood supply, which is why they heal slowly and why researchers have looked for ways to support the repair stage."),
        H2.format(id="how", t="How peptides are thought to support healing"),
        P.format(t="Peptides are short chains of amino acids that act as signals in the body. Researchers study several of them because, in laboratory and animal studies, they appear to switch on the same pathways the body uses to repair tissue:"),
        ul(["<strong>BPC-157</strong>, a peptide derived from a protein in gastric juice, activates pathways tied to new blood vessel growth (VEGFR2) and nitric oxide signaling, and increases fibroblast activity, the cells that lay down new collagen.",
            "<strong>Thymosin beta-4</strong> (the natural peptide behind TB-500) binds actin, a structural protein, and helps repair cells migrate to an injury, form new blood vessels and reduce scar formation.",
            "<strong>GHK-Cu</strong>, a copper peptide found in human plasma, attracts immune and blood-vessel cells to a wound and stimulates collagen production."]),
        H2.format(id="research", t="What the research shows on peptides for injury recovery"),
        P.format(t="The mechanisms are promising, but the strength of evidence differs widely between peptides and between animals and people:"),
        table(["Peptide", "Strongest evidence", "Human evidence for injuries"], [
            ["BPC-157", "Rodent studies of tendon, ligament, muscle and bone injuries showed faster, stronger healing", "Very limited. A 2025 systematic review found 35 preclinical studies and 1 clinical study, with no clinical safety data"],
            ["Thymosin beta-4 / TB-500", "Animal wound, eye and heart studies; phase 2 human trials in skin ulcers", "In two phase 2 ulcer trials it sped healing by almost a month in patients who healed. Musculoskeletal human data are limited"],
            ["GHK-Cu", "Animal wound studies; long use in skin-care products", "Topical skin data exist; no strong human studies of injected GHK-Cu for wounds or injuries"],
        ]),
        '<p style="margin: 0; font-size: 14px; color: #A8A49C">Animal results do not always carry over to people. None of these peptides is FDA approved to treat injuries.</p>',
        H2.format(id="proven", t="What is proven to speed recovery"),
        P.format(t="Whatever else is part of a plan, these foundations have the strongest human evidence:"),
        ul(["<strong>Progressive loading.</strong> Exercise therapy that gradually increases load is the first-line treatment for tendon injuries, backed by three decades of research on pain and function.",
            "<strong>Sleep.</strong> Sleep supports tissue regeneration and immune function, and athletes who sleep less than about 7 hours have a higher injury risk.",
            "<strong>Protein and nutrition.</strong> Enough protein and overall calories give healing tissue the building blocks it needs.",
            "<strong>The right diagnosis.</strong> Imaging or a specialist visit when needed, so you treat the actual injury."]),
        H2.format(id="plan", t="How we build an injury recovery plan"),
        ul(["An evaluation of your injury, history, goals and any surgeon or physical therapist instructions.",
            "Coordination with physical therapists, chiropractors and orthopedic specialists in our partner network.",
            "Nutrition and sleep guidance to support repair.",
            "Peptide options considered by your peptide specialist only where legally available and clinically appropriate.",
            "Weekly check-ins with your care coordinator team as you progress."]),
        H2.format(id="status", t="The legal status of recovery peptides"),
        P.format(t="BPC-157, TB-500 and similar peptides are not FDA-approved medicines. In July 2026 an FDA advisory committee recommended allowing several of them, including BPC-157 and TB-500, to be compounded with a prescription, while FDA's own scientists advised against it. Rules are still changing and vary by state, which is why a licensed provider should guide any use."),
        H2.format(id="urgent", t="When to see a doctor right away"),
        P.format(t="Get urgent care for a visible deformity, a popping injury with rapid swelling, inability to bear weight, numbness or weakness, or signs of infection. Peptides are not a substitute for diagnosis, surgery or physical therapy when those are needed."),
    ])
    faqs3 = [
        ("Do peptides heal injuries?", "In animal studies, peptides such as BPC-157 and thymosin beta-4 sped up tendon, ligament, muscle and skin healing. Human evidence for injuries is still very limited, so they are best viewed as a possible addition to proven care, not a replacement."),
        ("What is the difference between BPC-157 and TB-500?", "BPC-157 is linked mainly to blood-vessel growth and collagen-producing cells. TB-500 is based on thymosin beta-4, which helps repair cells move into an injury and limits scarring."),
        ("Can peptides replace physical therapy?", "No. Progressive loading exercise is the best-proven treatment for tendon and muscle injuries. Any peptide plan should support rehab, not replace it."),
        ("How long does a tendon injury take to heal?", "Many tendon injuries take weeks to months, because tendons have a limited blood supply. A structured loading program shortens recovery and lowers the risk of reinjury."),
        ("Is BPC-157 legal?", "BPC-157 is not FDA approved. Its compounding status has been under review in 2026 and rules vary by state, so it should only be considered under a licensed provider's care."),
    ]
    sources3 = [
        ("McGuire et al.: BPC-157 for musculoskeletal healing, narrative review (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12446177/"),
        ("BPC-157 in orthopaedic sports medicine: systematic review (HSS Journal, 2025)", "https://pubmed.ncbi.nlm.nih.gov/40756949/"),
        ("BPC-157 systematic review: 35 preclinical studies, 1 clinical study (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12313605/"),
        ("Gwyer et al.: BPC 157 and musculoskeletal soft tissue healing (Cell Tissue Res, 2019)", "https://pubmed.ncbi.nlm.nih.gov/30915550/"),
        ("Thymosin beta-4: a multi-functional regenerative peptide (PubMed)", "https://pubmed.ncbi.nlm.nih.gov/22074294/"),
        ("Thymosin beta-4 accelerates dermal healing in animal models and patients (PubMed)", "https://pubmed.ncbi.nlm.nih.gov/23050815/"),
        ("GHK peptide in skin regeneration (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC4508379/"),
        ("GoodRx: what is GHK-Cu", "https://www.goodrx.com/health-topic/peptides/what-is-ghk-cu"),
        ("Exercise therapy for tendinopathy: evidence synthesis (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10641714/"),
        ("Sleep monitoring, immune function and injury risk in athletes (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10666701/"),
        ("AJMC: what to know about FDA's peptide reversal (2026)", "https://ajmc.com/view/5-things-to-know-about-the-fda-s-peptide-reversal"),
    ]
    article("PeptidesRecoveryArticle.dc.html", "Article: peptides and injury recovery",
            "Recovery · 2026 update",
            "Peptides and injury recovery: how they may support healing and what the research shows", 11,
            "Peptides such as BPC-157, thymosin beta-4 (TB-500) and GHK-Cu activate repair pathways in laboratory and animal studies, including new blood vessel growth, collagen production and cell migration into injured tissue. Human evidence for injuries is still limited, so the best results come from pairing any peptide plan with proven care: progressive loading, sleep, nutrition and an accurate diagnosis.",
            [("healing", "How injuries heal"), ("how", "How peptides may help"), ("research", "What the research shows"), ("proven", "What is proven"), ("plan", "Our recovery plan"), ("status", "Legal status"), ("urgent", "When to see a doctor"), ("faq", "FAQ")],
            body3, faqs3, sources3, 6200)
    print("recovery article written")
