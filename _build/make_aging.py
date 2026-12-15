#!/usr/bin/env python3
"""Healthy aging articles: mitochondria and longevity, and skin health from the cell and gut.
Reuses the article template from make_articles.py. Usage: python3 make_aging.py DESIGNS_DIR"""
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


def fix(fname):
    path = os.path.join(OUT, fname)
    s = open(path, encoding="utf-8").read().replace(BYLINE_OLD, BYLINE_NEW)
    open(path, "w", encoding="utf-8").write(s)


# ======================= Mitochondria and longevity =======================
body = "\n\n".join([
    H2.format(id="what", t="What mitochondria do"),
    P.format(t="Mitochondria are the power plants inside almost every cell. They turn the food you eat and the oxygen you breathe into ATP, the energy that runs your muscles, brain, heart and skin. They also help control inflammation, cell repair and how cells respond to stress."),
    P.format(t="Organs that work hardest, such as muscle, heart and brain, are packed with mitochondria. When those mitochondria are healthy, you feel it as steady energy, good endurance and quick recovery."),
    H2.format(id="aging", t="Why mitochondria matter for aging"),
    P.format(t="In 2023, researchers updated the widely cited &ldquo;hallmarks of aging&rdquo; framework in the journal Cell. It lists twelve core processes that drive aging, and mitochondrial dysfunction is one of them. As we age, mitochondria tend to become less efficient, produce more damaging byproducts and are cleared and replaced more slowly."),
    P.format(t="That decline is linked to many of the things people notice in their 30s and 40s: lower energy, slower recovery, loss of muscle, weight that is harder to manage and changes in the skin. Because mitochondria connect to so many other hallmarks, such as inflammation and cellular senescence, they are a central target for healthy aging."),
    H2.format(id="build", t="Mitochondria respond to how you live"),
    P.format(t="The encouraging part is that mitochondria adapt. Your body can build new mitochondria and improve the ones you have, a process called mitochondrial biogenesis, and exercise is its strongest known signal."),
    P.format(t="In a Mayo Clinic study published in Cell Metabolism, 12 weeks of high-intensity interval training increased mitochondrial capacity in muscle by 49% in younger adults and by 69% in adults aged 65 to 80. Aging muscle still responded strongly to training."),
    table(["Habit", "How it supports mitochondria"], [
        ["Interval and aerobic training", "The strongest signal for building new mitochondria and improving their capacity"],
        ["Strength training", "Preserves muscle, the body's largest store of mitochondria"],
        ["Healthy body weight and blood sugar", "Excess body fat and high blood sugar raise oxidative stress on mitochondria"],
        ["Consistent, sufficient sleep", "Sleep supports cellular repair and the clearing of damaged cell parts"],
        ["Whole-food diet with enough protein", "Supplies the nutrients mitochondria use to produce energy"],
    ]),
    H2.format(id="plan", t="A practical plan for your mitochondria"),
    ul(["<strong>Move with intensity twice a week.</strong> Short intervals that raise your heart rate are a powerful mitochondrial signal at any age.",
        "<strong>Lift two or three times a week.</strong> Muscle is metabolic tissue, and keeping it is one of the best investments in long-term health.",
        "<strong>Protect your sleep.</strong> Aim for a consistent schedule and seven or more hours.",
        "<strong>Manage weight and blood sugar.</strong> Metabolic health and mitochondrial health move together.",
        "<strong>Track your numbers.</strong> Body composition, blood sugar, lipids and inflammation markers show whether your plan is working."]),
    H2.format(id="lmg", t="How Luxury Medical Group helps"),
    P.format(t="Our healthy aging care starts with your metabolic health, because energy, body composition and longevity are connected at the cellular level. Your peptide specialist builds a personalized plan that can combine nutrition, training guidance, metabolic care and peptide options, and your care team checks in every week to keep you on track."),
])
faqs = [
    ("What do mitochondria have to do with aging?", "Mitochondria make the energy your cells run on. Researchers list mitochondrial dysfunction as one of twelve hallmarks of aging, because less efficient mitochondria are linked to lower energy, muscle loss and slower repair."),
    ("Can you improve mitochondrial health?", "Yes. Exercise is the strongest known signal for building new mitochondria. In one Mayo Clinic study, 12 weeks of interval training raised mitochondrial capacity by 69% in adults aged 65 to 80."),
    ("What is the best exercise for mitochondria?", "Interval and aerobic training most directly increase mitochondrial capacity, and strength training preserves the muscle where most mitochondria live. A mix of both works best."),
]
sources = [
    ("López-Otín et al.: Hallmarks of aging, an expanding universe (Cell, 2023)", "https://pubmed.ncbi.nlm.nih.gov/36599349/"),
    ("Robinson et al.: Enhanced protein translation underlies improved metabolic and physical adaptations to different exercise training modes in young and old humans (Cell Metabolism, 2017)", "https://pubmed.ncbi.nlm.nih.gov/28273480/"),
    ("Mayo Clinic News Network: high-intensity training and aging", "https://newsnetwork.mayoclinic.org/discussion/mayo-clinic-discovers-high-intensity-aerobic-training-can-reverse-aging-processes-in-adults/"),
    ("Mitochondrial dysfunction and aging: mechanisms and therapeutic strategies (2025 review)", "https://pubmed.ncbi.nlm.nih.gov/40634825/"),
]
article("MitochondriaArticle.dc.html", "Article: mitochondria and longevity", "Healthy aging · 2026",
        "Mitochondria and longevity: why healthy aging starts inside the cell", 7,
        "Mitochondria produce the energy every cell runs on, and researchers list their decline as one of twelve hallmarks of aging. They also respond to how you live. Exercise is the strongest signal for building new mitochondria, and in one Mayo Clinic study interval training raised mitochondrial capacity by 69% in adults aged 65 to 80.",
        [("what", "What mitochondria do"), ("aging", "Why they matter"), ("build", "How they adapt"), ("plan", "A practical plan"), ("lmg", "How we help"), ("faq", "FAQ")],
        body, faqs, sources, 4400)
fix("MitochondriaArticle.dc.html")

# ======================= Skin health: cell and gut =======================
body = "\n\n".join([
    H2.format(id="cell", t="Healthy skin starts with healthy cells"),
    P.format(t="Skin is a living organ that renews itself constantly. Deep in the skin, cells called fibroblasts make collagen and elastin, the proteins that keep skin firm and resilient. Like every cell, fibroblasts rely on mitochondria for the energy to do that work."),
    P.format(t="Research reviews describe how mitochondrial changes and cellular senescence in skin cells contribute to visible aging. As fibroblasts age, they tend to make less collagen and more of the signals that break it down, which shows up as thinner skin, fine lines and slower healing. Sun exposure speeds up this process, which is why daily sun protection remains one of the best-supported steps for skin health."),
    H2.format(id="gut", t="The gut-skin axis"),
    P.format(t="Scientists use the term &ldquo;gut-skin axis&rdquo; for the two-way connection between the digestive system and the skin. The gut microbiome, the trillions of bacteria living in your intestines, helps regulate inflammation and immune balance throughout the body, and the skin is one of the places that shows it."),
    P.format(t="Reviews of the research link an imbalanced gut microbiome to inflammatory skin conditions such as acne, eczema, psoriasis and rosacea. Beneficial gut bacteria ferment fiber into short-chain fatty acids, which help calm inflammation and support a healthy gut lining. When that lining is compromised, inflammatory signals can travel more easily through the body and affect the skin."),
    table(["What supports it", "Why it matters for skin"], [
        ["Fiber from vegetables, fruit, legumes and whole grains", "Feeds beneficial gut bacteria that produce anti-inflammatory short-chain fatty acids"],
        ["Fermented foods such as yogurt, kefir and kimchi", "Add a variety of microbes that support gut balance"],
        ["Enough protein", "Supplies the building blocks for collagen and skin repair"],
        ["Steady blood sugar", "Large blood sugar swings are linked to inflammation and to damage of collagen over time"],
        ["Sleep and stress management", "Both affect the gut microbiome and the skin's repair cycle"],
        ["Daily sun protection", "Limits the UV damage that drives most visible skin aging"],
    ]),
    H2.format(id="peptides", t="Where peptides fit"),
    P.format(t="GHK-Cu is a copper peptide found naturally in the body, and its levels fall with age. Laboratory and skin studies show it supports collagen production, wound healing and skin remodeling, which is why it is widely studied for skin health. Our peptide specialists consider GHK-Cu as part of a personalized plan where it is clinically appropriate."),
    H2.format(id="plan", t="A practical plan for skin from the inside out"),
    ul(["<strong>Feed your gut.</strong> Aim for a wide variety of plants and fiber each week.",
        "<strong>Prioritize protein.</strong> Collagen is built from the protein you eat.",
        "<strong>Keep blood sugar steady.</strong> Balanced meals with protein and fiber help.",
        "<strong>Train and sleep well.</strong> Both support the mitochondria that power skin cells.",
        "<strong>Protect from the sun.</strong> Daily sunscreen is still the single biggest step for skin aging."]),
    H2.format(id="lmg", t="How Luxury Medical Group helps"),
    P.format(t="We look at skin as a reflection of whole-body health. Your peptide specialist builds a plan around your metabolic health, nutrition, gut health and goals, which can include peptide options such as GHK-Cu, and your care team checks in every week."),
])
faqs = [
    ("What is the gut-skin axis?", "It is the two-way connection between the digestive system and the skin. The gut microbiome helps regulate inflammation and immune balance, and research links an imbalanced microbiome to skin conditions such as acne, eczema and rosacea."),
    ("Does gut health affect your skin?", "Research suggests it does. Beneficial gut bacteria produce short-chain fatty acids that help calm inflammation, and a healthy gut lining helps keep inflammatory signals from reaching the skin."),
    ("How do mitochondria affect skin aging?", "Skin cells such as fibroblasts rely on mitochondria for the energy to make collagen. Research links mitochondrial decline and cellular aging in skin cells to thinner skin, fine lines and slower healing."),
    ("What is GHK-Cu?", "GHK-Cu is a naturally occurring copper peptide whose levels fall with age. Studies show it supports collagen production, wound healing and skin remodeling."),
]
sources = [
    ("De Pessemier et al.: Gut-skin axis, current knowledge of microbial dysbiosis and skin conditions (Microorganisms, 2021)", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7916842/"),
    ("Mahmud et al.: Impact of gut microbiome on skin health, the gut-skin axis (Frontiers in Microbiology, 2022)", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9311318/"),
    ("Mitochondrial dynamics and metabolism across skin cells: implications for skin homeostasis and aging (Frontiers in Physiology, 2023)", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10693346/"),
    ("Dermal fibroblast senescence and skin aging (2025 review)", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12213903/"),
    ("Pickart and Margolina: Regenerative and protective actions of the GHK-Cu peptide (International Journal of Molecular Sciences, 2018)", "https://pubmed.ncbi.nlm.nih.gov/29986520/"),
]
article("SkinHealthArticle.dc.html", "Article: skin health, cells and the gut", "Healthy aging · 2026",
        "Skin health from the inside out: the role of healthy cells and the gut", 7,
        "Healthy skin depends on healthy cells and a healthy gut. Skin cells rely on mitochondria for the energy to make collagen, and research links their decline to visible aging. The gut-skin axis connects your microbiome to inflammation in the skin, so fiber, protein, steady blood sugar, sleep and sun protection all show up in how your skin looks and heals.",
        [("cell", "Healthy cells"), ("gut", "The gut-skin axis"), ("peptides", "Where peptides fit"), ("plan", "A practical plan"), ("lmg", "How we help"), ("faq", "FAQ")],
        body, faqs, sources, 4600)
fix("SkinHealthArticle.dc.html")
