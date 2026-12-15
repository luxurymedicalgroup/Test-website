#!/usr/bin/env python3
"""Comparison/cost pages, first responder hub articles, FAQ hub and Performance page.
Reuses the article template from make_articles.py. Usage: python3 make_more.py PROJECT_DIR"""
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
BYLINE_OLD = "Medically reviewed by Dr. James O. Hill II, DO [pending review]"
BYLINE_NEW = "Written by the Luxury Medical Group editorial team"


def fix(fname, drop_empty_faq=False):
    path = os.path.join(OUT, fname)
    s = open(path, encoding="utf-8").read().replace(BYLINE_OLD, BYLINE_NEW)
    if drop_empty_faq:
        s = s.replace('<h2 id="faq" style="margin: 26px 0 4px; font-family: \'Cormorant Garamond\', serif; font-weight: 500; font-size: 36px; color: #F5F3EE">Frequently asked questions</h2>\n\n', "")
    open(path, "w", encoding="utf-8").write(s)


def note(t):
    return '<p style="margin: 0; font-size: 14px; color: #A8A49C">%s</p>' % t


# ======================= 1. Semaglutide vs tirzepatide =======================
body = "\n\n".join([
    H2.format(id="difference", t="The main difference"),
    P.format(t="Semaglutide (Wegovy, Ozempic) mimics one gut hormone, GLP-1. Tirzepatide (Zepbound, Mounjaro) mimics two, GIP and GLP-1. Both reduce appetite and improve blood sugar, but acting on two hormone pathways appears to produce more weight loss for many people."),
    H2.format(id="results", t="Head-to-head results: which works better?"),
    P.format(t="The SURMOUNT-5 trial compared the two directly in 751 adults with obesity and without diabetes, each at the highest dose they tolerated. After 72 weeks, people on tirzepatide lost more weight and more waist circumference."),
    table(["Result at 72 weeks", "Tirzepatide", "Semaglutide"], [
        ["Average weight loss", "20.2%", "13.7%"],
        ["Average pounds lost", "About 50 lb", "About 33 lb"],
        ["Waist reduction", "18.4 cm", "13.0 cm"],
    ]),
    H2.format(id="compare", t="Side-by-side comparison"),
    table(["", "Semaglutide", "Tirzepatide"], [
        ["Brand names", "Wegovy, Ozempic, Rybelsus", "Zepbound, Mounjaro"],
        ["Hormones targeted", "GLP-1", "GIP + GLP-1"],
        ["Dosing schedule", "Weekly injection or daily pill", "Weekly injection"],
        ["Common side effects", "Nausea, constipation, diarrhea", "Nausea, constipation, diarrhea"],
        ["FDA approved for weight loss", "Yes (Wegovy)", "Yes (Zepbound)"],
    ]),
    H2.format(id="cost", t="Cost: what you pay in 2026"),
    P.format(t="List prices for both brands run around $1,000 or more per month, but manufacturer self-pay programs have brought cash prices down sharply. As of 2026, Zepbound self-pay pricing runs about $299 to $449 per month depending on dose, and Wegovy self-pay pricing runs about $199 to $349 per month."),
    P.format(t="At Luxury Medical Group, semaglutide programs start at $179 per month and tirzepatide programs at $279 per month, each including a provider evaluation, weekly care coordinator check-ins and cold shipping to your home. Memberships that pair a GLP-1 with peptide options run $699 to $999 per month."),
    H2.format(id="which", t="Which one is right for you?"),
    ul(["Tirzepatide produced more weight loss on average in the head-to-head trial.",
        "Semaglutide has a longer track record and is the only one of the two with an oral option.",
        "Tolerability, medical history, insurance and budget all matter, and some people respond better to one than the other.",
        "Your provider can switch medications if side effects or results call for it."]),
])
faqs = [
    ("Is tirzepatide stronger than semaglutide?", "In the SURMOUNT-5 head-to-head trial, tirzepatide led to 20.2% average weight loss versus 13.7% with semaglutide at 72 weeks."),
    ("Can I switch from semaglutide to tirzepatide?", "Yes, many people switch under a provider's guidance. Your provider will choose a starting dose based on your history."),
    ("Do semaglutide and tirzepatide have the same side effects?", "Both most commonly cause digestive side effects such as nausea, constipation and diarrhea, which usually ease as the dose is adjusted."),
    ("Which is cheaper, Wegovy or Zepbound?", "Prices change often. In 2026, Wegovy self-pay pricing runs about $199 to $349 per month and Zepbound about $299 to $449, depending on dose."),
]
sources = [
    ("ACC: SURMOUNT-5 tirzepatide vs semaglutide", "https://www.acc.org/latest-in-cardiology/journal-scans/2025/07/10/09/09/SURMOUNT-5"),
    ("Weill Cornell: head-to-head trial compares weight loss drugs", "https://news.cornell.edu/index%2Ephp/node/330933"),
    ("Noom: Wegovy vs Zepbound cost in 2026", "https://www.noom.com/blog/weight-management/wegovy-vs-zepbound-cost-with-and-without-insurance/"),
    ("Noom: Zepbound cost without insurance", "https://www.noom.com/blog/weight-management/how-much-does-zepbound-cost-without-insurance/"),
]
article("SemaVsTirzArticle.dc.html", "Article: semaglutide vs tirzepatide", "Guides · 2026 update",
        "Semaglutide vs tirzepatide: which works better for weight loss?", 7,
        "Tirzepatide (Zepbound) produced more weight loss than semaglutide (Wegovy) in a head-to-head trial: 20.2% versus 13.7% at 72 weeks. Both are FDA approved for weight management, share similar digestive side effects and now have self-pay programs that cut cash prices well below list price. The right choice depends on your history, tolerance and budget.",
        [("difference", "The main difference"), ("results", "Head-to-head results"), ("compare", "Side-by-side"), ("cost", "Cost in 2026"), ("which", "Which is right for you"), ("faq", "FAQ")],
        body, faqs, sources, 4600)
fix("SemaVsTirzArticle.dc.html")

# ======================= 2. Cost of concierge weight loss =======================
body = "\n\n".join([
    H2.format(id="short", t="The short answer"),
    P.format(t="Concierge medical weight loss at Luxury Medical Group costs $179 to $999 per month depending on the program. A GLP-1 program alone starts at $179 per month for semaglutide or $279 for tirzepatide, and full memberships that add peptide options and priority support run $699 to $999 per month."),
    H2.format(id="pricing", t="Luxury Medical Group pricing"),
    table(["Program", "Monthly", "What is included"], [
        ["Semaglutide program", "$179", "Provider evaluation, medication if eligible, weekly check-ins"],
        ["Tirzepatide program", "$279", "Provider evaluation, medication if eligible, weekly check-ins"],
        ["Silver membership", "$699", "GLP-1 program plus 2 peptide options"],
        ["Gold membership", "$799", "GLP-1 program plus 3 peptide options, priority support"],
        ["Platinum membership", "$999", "GLP-1 program plus 4 peptide options, priority support"],
        ["Comprehensive lab panel", "$300 one-time", "Optional add-on, not a monthly charge"],
    ]),
    note("All programs require medical evaluation and provider approval. Taxes and shipping may apply. Every order is cold-shipped to your home. We do not bill insurance."),
    H2.format(id="compare", t="How concierge pricing compares"),
    P.format(t="Brand-name GLP-1 medicines list for around $1,000 or more per month, though 2026 self-pay programs bring Wegovy to about $199 to $349 and Zepbound to about $299 to $449 per month for the medication alone. Concierge programs add the clinical relationship around the medicine: a dedicated team, weekly check-ins, nutrition and body-composition guidance, and direct access when questions come up."),
    H2.format(id="value", t="What you are paying for"),
    ul(["A provider evaluation before any medication is prescribed.",
        "Weekly check-ins with a dedicated care coordinator team.",
        "Adjustments as your body and goals change.",
        "Nutrition, strength and body-composition guidance to protect muscle.",
        "Cold shipping of every order directly to your home."]),
    H2.format(id="ask", t="Questions to ask any weight loss clinic"),
    ul(["Who evaluates me, and how often do I hear from the team?",
        "Is the medication brand-name or compounded, and where is it made?",
        "What happens if I have side effects or stop losing weight?",
        "Are labs included or extra, and are there cancellation terms?"]),
])
faqs = [
    ("How much does medical weight loss cost per month?", "At Luxury Medical Group, $179 to $999 per month depending on the program. Brand-name medication alone through 2026 self-pay programs runs about $199 to $449 per month."),
    ("Does insurance cover concierge weight loss?", "Luxury Medical Group is cash-pay and does not bill insurance."),
    ("Are labs included?", "Labs are not included in memberships. A comprehensive lab panel is available as a one-time $300 purchase."),
    ("Is there a free consultation?", "Yes. Every program starts with a free consultation."),
]
sources = [
    ("Noom: Wegovy vs Zepbound cost in 2026", "https://www.noom.com/blog/weight-management/wegovy-vs-zepbound-cost-with-and-without-insurance/"),
    ("Noom: Zepbound cost without insurance", "https://www.noom.com/blog/weight-management/how-much-does-zepbound-cost-without-insurance/"),
]
article("WeightLossCostArticle.dc.html", "Article: cost of concierge weight loss", "Guides · 2026 update",
        "How much does concierge medical weight loss cost in 2026?", 6,
        "Concierge medical weight loss at Luxury Medical Group costs $179 to $999 per month: GLP-1 programs start at $179 (semaglutide) or $279 (tirzepatide), and memberships with peptide options run $699 to $999. An optional lab panel is a one-time $300. Every program includes a provider evaluation, weekly care coordinator check-ins and cold shipping to your home.",
        [("short", "The short answer"), ("pricing", "LMG pricing"), ("compare", "How it compares"), ("value", "What you pay for"), ("ask", "Questions to ask"), ("faq", "FAQ")],
        body, faqs, sources, 4200)
fix("WeightLossCostArticle.dc.html")

# ======================= 3. Cost of peptide therapy =======================
body = "\n\n".join([
    H2.format(id="short", t="The short answer"),
    P.format(t="Peptide therapy at Luxury Medical Group is offered through memberships from $499 to $999 per month, depending on how many provider-selected peptide options you receive and whether a GLP-1 program is included."),
    H2.format(id="pricing", t="Peptide membership pricing"),
    table(["Membership", "Monthly", "Peptide options", "GLP-1 program"], [
        ["Triple Stack", "$499", "3", "No"],
        ["Quad Stack", "$699", "4", "No"],
        ["Silver", "$699", "2", "Yes"],
        ["Gold", "$799", "3", "Yes"],
        ["Platinum", "$999", "4", "Yes"],
    ]),
    note("All options require medical evaluation and are considered only where legally available and clinically appropriate. Labs are a one-time $300 add-on."),
    H2.format(id="drivers", t="What drives the cost of peptide therapy"),
    ul(["<strong>Medical oversight.</strong> A provider evaluation and ongoing check-ins.",
        "<strong>Sourcing and quality.</strong> Prescriptions from licensed pharmacies cost more than unregulated \"research use only\" vials, which carry no guarantee of purity or content.",
        "<strong>Number of peptides.</strong> Plans with more options cost more.",
        "<strong>Cold-chain shipping.</strong> Peptides need temperature-controlled handling."]),
    H2.format(id="evidence", t="Know what you are paying for"),
    P.format(t="Peptides differ widely in their evidence. Some, like tesamorelin and bremelanotide, have FDA-approved forms; others, like BPC-157 and TB-500, rest mainly on animal research. Our peptide library grades every option so you know what the science does and does not show before you spend money."),
])
faqs = [
    ("How much does BPC-157 cost?", "At Luxury Medical Group, peptides are offered within memberships from $499 per month rather than priced individually, and only where legally available and clinically appropriate."),
    ("Is peptide therapy covered by insurance?", "No. Peptide therapy at Luxury Medical Group is cash-pay."),
    ("Why not buy peptides online?", "Products sold online as \"research use only\" are not regulated for human use, and their contents and purity are not guaranteed."),
]
sources = [("AJMC: what to know about FDA's 2026 peptide reversal", "https://ajmc.com/view/5-things-to-know-about-the-fda-s-peptide-reversal")]
article("PeptideCostArticle.dc.html", "Article: cost of peptide therapy", "Guides · 2026 update",
        "How much does peptide therapy cost?", 5,
        "Peptide therapy at Luxury Medical Group is offered through memberships from $499 to $999 per month, depending on the number of provider-selected peptide options and whether a GLP-1 program is included. Cost reflects medical oversight, pharmacy sourcing and cold-chain shipping, and every option is considered only where legally available and clinically appropriate.",
        [("short", "The short answer"), ("pricing", "Membership pricing"), ("drivers", "What drives cost"), ("evidence", "Know what you pay for"), ("faq", "FAQ")],
        body, faqs, sources, 3800)
fix("PeptideCostArticle.dc.html")

# ======================= 4. Concierge vs telehealth apps =======================
body = "\n\n".join([
    H2.format(id="short", t="The short answer"),
    P.format(t="GLP-1 telehealth apps focus on fast, low-cost access to a prescription. Concierge care focuses on the relationship around it: a dedicated team, frequent check-ins and a plan that covers nutrition, muscle, recovery and longevity, not just the medication."),
    H2.format(id="compare", t="How they typically compare"),
    table(["", "Typical GLP-1 app", "Luxury Medical Group"], [
        ["Care team", "Often a rotating clinician pool", "One dedicated physician-led team"],
        ["Check-ins", "Often by questionnaire", "Weekly care coordinator check-ins"],
        ["Scope", "Mainly GLP-1 prescriptions", "Weight, peptides, hormone support, recovery, longevity"],
        ["Muscle and nutrition", "Varies", "Body-composition and nutrition guidance"],
        ["Delivery", "Varies", "Every order cold-shipped to your home"],
        ["Pricing", "Varies widely", "$179 to $999 per month, published upfront"],
    ]),
    note("App features vary by company. Compare specific services, team access and total monthly cost before choosing."),
    H2.format(id="who", t="Who each option suits"),
    ul(["<strong>An app</strong> may suit someone who only wants a straightforward prescription at the lowest cost.",
        "<strong>Concierge care</strong> suits people who want a team that knows them, faster answers, and a plan that protects muscle, recovery and long-term health."]),
])
faqs = [
    ("Is concierge weight loss worth it?", "It depends on your goals. If you want personal attention, weekly check-ins and a broader plan than a prescription, concierge care adds that support."),
    ("Can I switch from an app to Luxury Medical Group?", "Yes. Share your current medication and history at a free consultation, and your provider will plan the transition."),
]
article("ConciergeVsAppsArticle.dc.html", "Article: concierge care vs GLP-1 apps", "Guides · 2026 update",
        "Concierge weight loss vs GLP-1 telehealth apps: what is the difference?", 5,
        "GLP-1 telehealth apps focus on fast, low-cost prescriptions. Concierge care adds a dedicated physician-led team, weekly check-ins and a plan that covers nutrition, muscle, recovery and longevity. Luxury Medical Group programs run $179 to $999 per month with pricing published upfront.",
        [("short", "The short answer"), ("compare", "How they compare"), ("who", "Who each suits"), ("faq", "FAQ")],
        body, faqs, [("Luxury Medical Group memberships and pricing", "https://www.luxurymedicalgroup.com/memberships-pricing/")], 3400)
fix("ConciergeVsAppsArticle.dc.html")

# ======================= 5. BPC-157 vs TB-500 =======================
body = "\n\n".join([
    H2.format(id="difference", t="The main difference"),
    P.format(t="BPC-157 is a 15-amino-acid peptide derived from a gastric protein and is linked mainly to new blood vessel growth and collagen-producing cells. TB-500 is a synthetic peptide based on thymosin beta-4, a repair protein that helps cells migrate into injured tissue and limits scarring."),
    table(["", "BPC-157", "TB-500"], [
        ["Origin", "Gastric juice protein fragment", "Based on thymosin beta-4"],
        ["Main pathways studied", "Blood vessel growth (VEGFR2), nitric oxide, fibroblasts", "Actin binding, cell migration, scar reduction"],
        ["Strongest evidence", "Rodent tendon, ligament, muscle and bone studies", "Thymosin beta-4 phase 2 human skin-ulcer trials"],
        ["Human injury data", "Very limited: 1 clinical study in a 2025 review", "Limited, mostly skin and eye; TB-500 itself barely studied"],
        ["FDA approved", "No", "No"],
    ]),
    H2.format(id="together", t="Are they used together?"),
    P.format(t="They are often combined because they act on different repair pathways, but the combination has not been tested in human trials. Any plan should support proven rehab such as progressive loading, sleep and nutrition, not replace it."),
    H2.format(id="status", t="Regulatory status"),
    P.format(t="Neither is FDA approved. Both were placed on FDA's restricted compounding list in 2023; HHS announced in February 2026 plans to move them back, and an FDA advisory committee reviewed them in July 2026. Final status is still being worked out."),
])
faqs = [
    ("Which is better, BPC-157 or TB-500?", "Neither has strong human evidence for injuries. BPC-157 has more animal musculoskeletal research; thymosin beta-4, the basis of TB-500, has human skin-ulcer data."),
    ("Can BPC-157 and TB-500 be taken together?", "They are often combined, but the combination has not been studied in human trials. A provider should decide whether either fits your plan."),
]
sources = [
    ("BPC-157 systematic review (PMC)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12313605/"),
    ("Thymosin beta-4 in dermal healing (PubMed)", "https://pubmed.ncbi.nlm.nih.gov/23050815/"),
    ("AJMC: what to know about FDA's 2026 peptide reversal", "https://ajmc.com/view/5-things-to-know-about-the-fda-s-peptide-reversal"),
]
article("BPCvsTBArticle.dc.html", "Article: BPC-157 vs TB-500", "Recovery · 2026 update",
        "BPC-157 vs TB-500: differences, research and how they are used", 6,
        "BPC-157 is linked mainly to blood vessel growth and collagen-producing cells; TB-500, based on thymosin beta-4, helps repair cells migrate into injured tissue and limits scarring. BPC-157 has more animal musculoskeletal research, while thymosin beta-4 has human skin-ulcer data. Neither is FDA approved, and the combination has not been studied in people.",
        [("difference", "The main difference"), ("together", "Using them together"), ("status", "Regulatory status"), ("faq", "FAQ")],
        body, faqs, sources, 3800)
fix("BPCvsTBArticle.dc.html")

# ======================= 6-8. First responder hub =======================
body = "\n\n".join([
    H2.format(id="toll", t="The toll shift work takes"),
    P.format(t="Rotating and night shifts disrupt the body clock that controls appetite, insulin and sleep. Research reviews link night shift work to higher rates of overweight, abdominal obesity and type 2 diabetes. One meta-analysis of 28 studies found night shift work raised the odds of obesity or overweight by 23% and of abdominal obesity by 35%."),
    H2.format(id="sleep", t="Sleep: the hidden problem"),
    P.format(t="In a landmark study of nearly 5,000 North American police officers, 40.4% screened positive for at least one sleep disorder, most often obstructive sleep apnea, and most were undiagnosed. Officers who screened positive had higher rates of health problems, fatigue-related errors and falling asleep while driving."),
    H2.format(id="plan", t="A practical plan for shift workers"),
    ul(["<strong>Anchor sleep.</strong> Protect a consistent main sleep block, with blackout curtains and a cool, dark room after night shifts.",
        "<strong>Get screened.</strong> Snoring, gasping or daytime sleepiness are reasons to be evaluated for sleep apnea.",
        "<strong>Front-load protein.</strong> Eat your main meals before and early in the shift; keep overnight snacks light and protein-based.",
        "<strong>Strength train twice a week.</strong> Muscle protects metabolism and reduces injury risk.",
        "<strong>Know your numbers.</strong> Waist, blood pressure, blood sugar and lipids reveal risk early."]),
    H2.format(id="lmg", t="How Luxury Medical Group helps"),
    P.format(t="Founded by a former SWAT officer, our first responder program offers 20% off every membership, telehealth visits and messaging that fit nights and rotations, weekly care coordinator check-ins, and physician-guided weight and metabolic care."),
])
faqs = [
    ("Does shift work cause weight gain?", "Research links night and rotating shifts to higher rates of obesity and abdominal fat, partly through disrupted sleep, appetite hormones and eating patterns."),
    ("Are sleep disorders common in police officers?", "Yes. In a study of nearly 5,000 officers, 40.4% screened positive for at least one sleep disorder."),
]
sources = [
    ("Rajaratnam et al.: sleep disorders, health and safety in police officers (JAMA, 2011)", "https://pubmed.ncbi.nlm.nih.gov/22187276/"),
    ("Meta-analysis on shift work and obesity types (Obesity Reviews, 2018)", "https://pubmed.ncbi.nlm.nih.gov/28975706/"),
    ("Night shift work and type 2 diabetes: cohort meta-analysis (BMC, 2024)", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11653577/"),
]
article("FRShiftWorkArticle.dc.html", "Article: shift work, sleep and metabolism", "First responders · 2026",
        "Shift work, sleep and metabolism: a health plan for first responders", 6,
        "Night and rotating shifts disrupt the body clock that controls sleep, appetite and insulin, and research links them to higher rates of obesity, abdominal fat and type 2 diabetes. About 40% of police officers in one large study screened positive for a sleep disorder. Protecting sleep, screening for sleep apnea, timing meals and strength training are the foundation.",
        [("toll", "The toll of shift work"), ("sleep", "Sleep"), ("plan", "A practical plan"), ("lmg", "How we help"), ("faq", "FAQ")],
        body, faqs, sources, 4000)
fix("FRShiftWorkArticle.dc.html")

body = "\n\n".join([
    H2.format(id="common", t="The most common duty injuries"),
    P.format(t="Strains, sprains and muscular pain are the most common injuries among firefighters, and overexertion or strain is consistently a leading cause. Lifting patients and equipment, forcing entry, heavy gear and long shifts put repeated load on backs, shoulders and knees for police, fire and EMS alike."),
    H2.format(id="recover", t="What speeds recovery"),
    ul(["<strong>An accurate diagnosis</strong> so you treat the actual injury.",
        "<strong>Progressive loading</strong>, the best-proven rehab for tendon and muscle injuries.",
        "<strong>Sleep</strong>, which supports tissue repair and is often the first casualty of shift work.",
        "<strong>Protein and nutrition</strong> to supply healing tissue.",
        "<strong>A return-to-duty plan</strong> that rebuilds strength for the specific demands of the job."]),
    H2.format(id="peptides", t="Where peptides fit"),
    P.format(t="Recovery peptides such as BPC-157 and TB-500 show promise in animal studies but have limited human evidence. They may be considered by a provider as an addition to proven rehab, never a replacement. See our injury recovery article for the full research."),
    H2.format(id="prevent", t="Preventing the next injury"),
    ul(["Strength train at least twice a week with an emphasis on the back, hips and shoulders.",
        "Warm up before physical tasks when possible.",
        "Address body weight and conditioning, which reduce load on joints."]),
])
faqs = [
    ("What is the most common firefighter injury?", "Strains, sprains and muscular pain are the most common, with overexertion or strain as a leading cause."),
    ("Can I keep working while recovering?", "That depends on the injury and your duties. A structured plan and your department's return-to-duty process should guide it."),
]
sources = [
    ("U.S. Fire Administration: firefighter injuries", "https://www.usfa.fema.gov/a-z/health-safety-wellness/ergonomics/ch1-firefighter-injuries.html"),
    ("USFA: fire-related firefighter injuries 2018-2020", "https://usfa.fema.gov/downloads/pdf/statistics/v22i4.pdf"),
]
article("FRInjuryArticle.dc.html", "Article: duty injury recovery", "First responders · 2026",
        "Recovering from duty injuries: a guide for police, fire and EMS", 5,
        "Strains, sprains and muscular pain are the most common first responder injuries, with overexertion a leading cause. Recovery is fastest with an accurate diagnosis, progressive loading rehab, sleep, nutrition and a structured return-to-duty plan. Recovery peptides may be considered by a provider as an addition to proven rehab.",
        [("common", "Common injuries"), ("recover", "What speeds recovery"), ("peptides", "Where peptides fit"), ("prevent", "Prevention"), ("faq", "FAQ")],
        body, faqs, sources, 3800)
fix("FRInjuryArticle.dc.html")

body = "\n\n".join([
    H2.format(id="why", t="Why departments invest in wellness"),
    P.format(t="Health and fitness problems affect performance, injuries and time off. Leading fire service programs, such as the IAFF/IAFC Wellness-Fitness Initiative, emphasize that wellness programs should be confidential, educational and non-punitive, with commitment from both labor and management."),
    H2.format(id="pillars", t="What a complete program includes"),
    P.format(t="The Wellness-Fitness Initiative framework includes five components:"),
    ul(["Medical evaluation", "Physical fitness", "Rehabilitation and injury prevention", "Behavioral health", "Data collection to measure results"]),
    H2.format(id="lmg", t="How Luxury Medical Group supports departments"),
    ul(["Physician-guided weight, metabolic and recovery care for members who opt in.",
        "Confidential care: individual health information is never shared with the department.",
        "Shift-friendly telehealth and weekly care coordinator check-ins.",
        "20% off memberships for eligible first responders and veterans."]),
    P.format(t="Group arrangements are reviewed for compliance with healthcare and employment laws before launch. Contact our team to discuss a program for your department, association or union."),
])
faqs = [
    ("Is member health information shared with the department?", "No. Care is confidential between each member and our clinical team."),
    ("Can a union or association set up a group program?", "Yes. Contact our team to discuss options, which are reviewed for legal compliance before launch."),
]
sources = [
    ("IAFC: IAFF/IAFC Wellness-Fitness Initiative overview", "https://www.iafc.org/resources/resource/iaff-iafc-joint-labor-management-wellness-fitness-initiative"),
    ("IAFF/IAFC Wellness-Fitness Initiative best-practice guidelines (2022)", "https://www.iaff.org/wp-content/uploads/2019/04/IAF_-IAFC_WFI_2022.pdf"),
]
article("FRDeptArticle.dc.html", "Article: department wellness programs", "First responders · 2026",
        "Building a department wellness program for first responders", 5,
        "Effective first responder wellness programs are confidential, educational and non-punitive, with commitment from labor and management. The IAFF/IAFC Wellness-Fitness Initiative framework covers medical evaluation, fitness, rehabilitation and injury prevention, behavioral health and data collection. Luxury Medical Group offers confidential, shift-friendly care with 20% off for eligible responders.",
        [("why", "Why invest"), ("pillars", "What it includes"), ("lmg", "How we support departments"), ("faq", "FAQ")],
        body, faqs, sources, 3600)
fix("FRDeptArticle.dc.html")

# ======================= 9. FAQ hub =======================
GROUPS = [
    ("Getting started", [
        ("What is Luxury Medical Group?", "A cash-pay concierge wellness clinic based in Denver, Colorado, offering physician-guided weight management, peptide therapy, hormone support and injury recovery by telehealth in all 50 states and internationally where legally permitted."),
        ("How do I get started?", "Book a free consultation. Our team reviews your goals and history, a provider confirms eligibility, and your plan begins with weekly care coordinator check-ins."),
        ("Is the consultation free?", "Yes. The first consultation is free and carries no obligation."),
        ("Do you have a physical clinic?", "We are headquartered in Denver, Colorado, and care is delivered by telehealth."),
        ("Who is the medical director?", "Dr. James O. Hill II, DO, a board-certified emergency physician."),
        ("Who founded Luxury Medical Group?", "Chandler Phillips, a former law enforcement officer with SWAT experience, and Nicole Reinhardt, who brings a background in personal training and nutrition coaching. Both are Certified Peptide Specialists."),
        ('What makes concierge care different?', 'You work with one dedicated physician-led team, get weekly check-ins and have direct access when questions come up, instead of a rotating clinician pool.'),
        ('Can I use my own doctor too?', 'Yes. Many members keep their primary care doctor, and we encourage you to share your plan with them.'),
        ('What happens at the consultation?', 'We discuss your goals, health history and current medications, explain the options that fit, and outline pricing before you commit.'),
    ]),
    ("Pricing and payment", [
        ("How much do memberships cost?", "Memberships run $499 to $999 per month. GLP-1 programs alone start at $179 per month for semaglutide and $279 for tirzepatide."),
        ("Are labs included?", "No. A comprehensive lab panel is available as a one-time $300 purchase, not a monthly charge."),
        ("Do you accept insurance?", "No. Luxury Medical Group is cash-pay and does not bill insurance."),
        ("Is there a first responder discount?", "Yes. Eligible police, fire, EMS, dispatch, corrections and veterans receive 20% off memberships."),
        ("Do taxes or shipping apply?", "Taxes and shipping may apply depending on your location and order."),
        ('Are there à la carte options?', 'Yes. GLP-1 programs and other services are available outside of full memberships.'),
        ('Is pricing published upfront?', 'Yes. Every membership price is listed on our memberships page before you start.'),
        ('Can I use an HSA or FSA?', 'Eligibility depends on your plan administrator. Contact our team and we will provide what your administrator needs.'),
    ]),
    ("Weight management", [
        ("Who is a candidate for GLP-1 medication?", "Eligibility depends on your health history and a provider's evaluation. Your free consultation is the first step."),
        ("Which works better, semaglutide or tirzepatide?", "In a head-to-head trial, tirzepatide produced 20.2% average weight loss versus 13.7% with semaglutide at 72 weeks."),
        ("Will I lose muscle on a GLP-1?", "Some lean mass loss is common with large weight loss. Strength training and enough protein are the best-proven ways to limit it."),
        ("How much protein should I eat on a GLP-1?", "Many experts suggest about 80 to 120 grams per day. Your provider confirms your target."),
        ("Is retatrutide available?", "No. Retatrutide is not FDA approved and is available only through clinical trials and Lilly's early-access program."),
        ('How fast will I lose weight?', 'Results vary by person, medication and adherence. Your provider sets realistic goals with you at your first visit.'),
        ('What are common GLP-1 side effects?', 'Nausea, constipation and diarrhea are most common and usually ease as your dose is adjusted.'),
        ('Do I need to exercise on a GLP-1?', 'Strength training at least twice a week is strongly recommended to protect muscle and strength while you lose weight.'),
        ('What happens when I stop a GLP-1?', 'Weight often returns when medication stops without lasting habits. Your provider plans maintenance with you.'),
    ]),
    ("Peptides", [
        ("What are peptides?", "Short chains of amino acids that act as signals in the body. Some, like semaglutide, are FDA-approved medicines; many others are early research compounds."),
        ("Are peptides FDA approved?", "Some are, for specific uses, such as tesamorelin, bremelanotide (PT-141) and elamipretide (SS-31). Many popular wellness peptides are not. Our peptide library lists the status of each."),
        ("Do peptides help injuries heal?", "Peptides such as BPC-157 and TB-500 show promise in animal studies, but human evidence for injuries is limited. They may support, not replace, proven rehab."),
        ("Are peptides safe?", "Safety data vary widely by peptide, and many lack long-term human data. A provider reviews your history and considers options only where legally available and clinically appropriate."),
        ("Why not buy peptides online?", "Products sold as \"research use only\" are not regulated for human use, and their purity and content are not guaranteed."),
        ('What is the peptide library?', 'An evidence-graded guide to every peptide we offer, explaining what each is, how it is thought to work, the research and its regulatory status.'),
        ('What is the difference between BPC-157 and TB-500?', 'BPC-157 is linked to blood vessel growth and collagen-producing cells; TB-500, based on thymosin beta-4, helps repair cells migrate into injured tissue and limits scarring.'),
        ('Can peptides be combined with GLP-1s?', 'Combinations of hormone peptides such as tirzepatide are well studied; most wellness peptides have not been tested alongside GLP-1s. Your provider decides what fits.'),
    ]),
    ("Injury recovery and performance", [
        ("What injuries do you help with?", "Tendon, ligament and muscle injuries, post-surgery recovery alongside your surgeon's plan, joint discomfort and training or duty wear-and-tear."),
        ("Do I still need physical therapy?", "In most cases, yes. Progressive loading is the best-proven treatment for tendon and muscle injuries. Your physical therapist or chiropractor is welcome to contact our team."),
        ("What is performance optimization?", "Physician-guided plans for energy, strength, endurance and body composition, built for athletes, executives and first responders."),
        ('Can you help after surgery?', "Yes, alongside your surgeon's plan. We do not change post-surgical instructions without your surgical team."),
        ('Do you work with athletes?', 'Yes. We build recovery and performance plans for competitive and recreational athletes.'),
    ]),
    ("Shipping and locations", [
        ("How do I receive my treatment?", "Every order is cold-shipped directly to your home in temperature-controlled packaging."),
        ("Which states do you serve?", "All 50 states by telehealth, from our Denver headquarters."),
        ("Do you serve international clients?", "Yes, where legally permitted. Our team confirms what we can offer in your country before you begin."),
        ("Which Colorado cities do you serve?", "Denver, Colorado Springs, Fort Collins, Aspen, Vail and the rest of Colorado."),
    ]),
    ("Membership and support", [
        ("How often will I hear from my team?", "Every member has weekly check-ins with a dedicated care coordinator team."),
        ("Do you offer partnerships for clinics?", "Yes. Medical practices, med spas, chiropractors, red light studios, gyms and other businesses can partner with us at no cost."),
        ('Is my information private?', "Yes. We follow HIPAA privacy rules, and first responder members' care is never shared with their departments."),
        ('How do I contact the team?', 'Call (720) 615-8162, email lmg@luxurymedicalgroup.com or message your care coordinator.'),
    ]),
]
parts = []
for g, qs in GROUPS:
    parts.append(H2.format(id=g.lower().replace(" ", "-"), t=g))
    for i, (q, a) in enumerate(qs):
        parts.append('<details%s style="border-bottom: 1px solid #2A2722; padding: 16px 0"><summary style="font-weight: 500; color: #F5F3EE">%s</summary><p style="margin: 10px 0 0">%s</p></details>' % (" open" if i == 0 else "", q, a))
n = sum(len(q) for _, q in GROUPS)
article("FAQHub.dc.html", "Frequently asked questions", "Help center",
        "Frequently asked questions about Luxury Medical Group", 8,
        "Answers to %d of the most common questions about Luxury Medical Group: getting started, pricing, weight management, peptides, injury recovery, shipping and membership. Can't find your answer? Call (720) 615-8162 or book a free consultation." % n,
        [(g.lower().replace(" ", "-"), g) for g, _ in GROUPS],
        "\n".join(parts), [], [("Luxury Medical Group peptide library", "https://www.luxurymedicalgroup.com/peptide-library/")], 6800)
fix("FAQHub.dc.html", drop_empty_faq=True)
print("written:", n, "FAQs")
