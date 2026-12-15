"""Peptide library data for Luxury Medical Group (educational content only, no dosing or sales claims).

status keys: approved (FDA approved drug or FDA-approved form exists), abroad (approved outside the U.S.),
investigational (in formal clinical development), research (research compound, limited human data),
blend (combination product, not studied as a combination)."""

STATUS_LABEL = {
    "approved": "FDA-approved form exists",
    "abroad": "Approved outside the U.S.",
    "investigational": "Investigational drug",
    "research": "Early research",
    "blend": "Combination blend",
}

REG_RESTRICT_MOVING = ("It was placed on FDA's list of bulk substances that raise significant safety risks for compounding (Category 2) in 2023. "
                       "In February 2026, HHS announced plans to move it back to Category 1, and in July 2026 an FDA advisory committee reviewed several of these peptides; "
                       "final status is still being worked out, and Category 1 would not mean FDA approval.")
REG_RESTRICT_STAYING = ("It is on FDA's list of bulk substances that raise significant safety risks for compounding (Category 2), and HHS indicated in 2026 that it is expected to remain restricted.")
REG_UNAPPROVED = ("It is not an FDA-approved drug. Whether it can be lawfully compounded or prescribed depends on federal and state rules, which your provider confirms before considering it.")

CATEGORIES = [
    ("fat-loss", "Fat loss and metabolic"),
    ("growth-hormone", "Growth hormone related"),
    ("healing", "Healing, regeneration and anti-inflammatory"),
    ("anti-aging", "Anti-aging and tissue repair"),
    ("brain", "Brain, mood and cognitive"),
    ("immunity", "Immunity and longevity"),
    ("sexual-health", "Sexual health and hormone related"),
    ("energy", "Energy, metabolism and mitochondria"),
    ("sleep", "Sleep"),
    ("reproductive", "Reproductive, fertility and endocrine"),
]

P = []


def add(name, slug, cat, status, aka, what, how, research, legal, extra_faq=None):
    P.append(dict(name=name, slug=slug, cat=cat, status=status, aka=aka, what=what, how=how,
                  research=research, legal=legal, extra_faq=extra_faq or []))


# ---------------- Fat loss and metabolic ----------------
add("Semaglutide", "semaglutide", "fat-loss", "approved", "Wegovy, Ozempic, Rybelsus",
    "Semaglutide is a GLP-1 receptor agonist, a peptide that mimics a natural gut hormone involved in appetite and blood sugar control.",
    "It slows stomach emptying, increases fullness and reduces appetite signals in the brain, which lowers calorie intake.",
    "Large phase 3 trials led to FDA approval for chronic weight management and type 2 diabetes. In a 72-week head-to-head trial, semaglutide produced an average 13.7% weight loss versus 20.2% with tirzepatide.",
    "FDA approved as Wegovy (weight management) and Ozempic and Rybelsus (type 2 diabetes). Compounded versions are not FDA approved.")
add("Tirzepatide", "tirzepatide", "fat-loss", "approved", "Zepbound, Mounjaro",
    "Tirzepatide is a dual GIP and GLP-1 receptor agonist, a peptide that acts on two hormones involved in appetite and metabolism.",
    "Acting on both GIP and GLP-1 pathways reduces appetite, improves insulin response and supports fat loss.",
    "Phase 3 SURMOUNT trials led to FDA approval. In the SURMOUNT-5 head-to-head trial, tirzepatide produced 20.2% average weight loss at 72 weeks versus 13.7% with semaglutide.",
    "FDA approved as Zepbound (weight management and sleep apnea with obesity) and Mounjaro (type 2 diabetes). Compounded versions are not FDA approved.")
add("Retatrutide", "retatrutide", "fat-loss", "investigational", "LY3437943, \"Triple G\"",
    "Retatrutide is an investigational triple agonist that acts on GIP, GLP-1 and glucagon receptors.",
    "Adding glucagon activity to GIP and GLP-1 effects is thought to increase energy expenditure on top of appetite reduction.",
    "In Lilly's phase 3 TRIUMPH-1 trial, the highest dose produced 28.3% average weight loss at 80 weeks. Lilly plans to file with the FDA in early 2027.",
    "Not FDA approved. It is available only through clinical trials and Lilly's limited early-access program, and it cannot be legally compounded. See our full retatrutide article for details.")
add("Cagrilintide", "cagrilintide", "fat-loss", "investigational", "Part of CagriSema",
    "Cagrilintide is a long-acting amylin analogue, a peptide that mimics amylin, a hormone released with insulin that signals fullness.",
    "Amylin slows stomach emptying and reduces appetite through different brain pathways than GLP-1, so it is studied alongside semaglutide.",
    "Combined with semaglutide as CagriSema, it produced 20.4% average weight loss at 68 weeks in the REDEFINE 1 trial and outperformed either drug alone.",
    "Not FDA approved. Novo Nordisk submitted CagriSema to the FDA in December 2025, with a decision expected around late 2026.")
add("Mazdutide", "mazdutide", "fat-loss", "abroad", "IBI362, Xinermei",
    "Mazdutide is a dual GLP-1 and glucagon receptor agonist developed by Eli Lilly and Innovent Biologics.",
    "GLP-1 activity reduces appetite while glucagon activity is thought to increase energy use and reduce liver fat.",
    "Phase 3 GLORY-1 data in China supported its approval there for chronic weight management in June 2025.",
    "Approved in China for weight management and type 2 diabetes. Not FDA approved in the United States.")
add("Survodutide", "survodutide", "fat-loss", "investigational", "BI 456906",
    "Survodutide is an investigational dual glucagon and GLP-1 receptor agonist from Boehringer Ingelheim.",
    "It combines appetite reduction with glucagon effects that may reduce liver and visceral fat.",
    "In the phase 3 SYNCHRONIZE-2 trial in adults with obesity and type 2 diabetes, it produced up to 13.1% weight loss at 76 weeks versus 3.1% with placebo.",
    "Not FDA approved. It remains investigational.")
add("5-Amino-1MQ", "5-amino-1mq", "fat-loss", "research", "NNMT inhibitor (small molecule)",
    "5-Amino-1MQ is a small molecule, not a peptide, that blocks an enzyme called NNMT involved in fat-cell metabolism.",
    "Blocking NNMT is thought to raise NAD+ and SAM levels inside fat cells, which may increase energy use.",
    "Evidence comes from cell and mouse studies showing reduced fat mass in diet-induced obesity. There are no published human trials.",
    REG_UNAPPROVED)
add("AOD-9604", "aod-9604", "fat-loss", "research", "Modified fragment of human growth hormone (176-191)",
    "AOD-9604 is a modified fragment of human growth hormone that was developed as an anti-obesity drug.",
    "It was designed to keep growth hormone's fat-burning signals without its effects on growth or blood sugar.",
    "Early human trials in obesity did not show meaningful weight loss compared with placebo, and drug development was stopped.",
    REG_RESTRICT_MOVING)

# ---------------- Growth hormone related ----------------
add("Ipamorelin", "ipamorelin", "growth-hormone", "research", "Growth hormone secretagogue",
    "Ipamorelin is a growth hormone secretagogue, a peptide that signals the pituitary gland to release growth hormone.",
    "It acts on the ghrelin receptor to trigger growth hormone pulses with relatively little effect on cortisol or prolactin in early studies.",
    "Human studies are limited. It was tested for recovery of gut function after surgery, where it did not meet its main goal.",
    REG_RESTRICT_MOVING)
add("CJC-1295", "cjc-1295", "growth-hormone", "research", "Modified GRF (1-29), Mod GRF without DAC",
    "CJC-1295 is a modified form of growth hormone-releasing hormone (GHRH), the signal that tells the pituitary to make growth hormone.",
    "It stimulates natural growth hormone release, which raises IGF-1 levels.",
    "Small human studies in the mid-2000s showed increases in growth hormone and IGF-1. Larger development was not pursued.",
    REG_RESTRICT_MOVING)
add("CJC-1295 DAC", "cjc-1295-dac", "growth-hormone", "research", "CJC-1295 with Drug Affinity Complex",
    "CJC-1295 DAC is CJC-1295 attached to a drug affinity complex that binds to blood proteins so it lasts much longer in the body.",
    "The longer half-life produces sustained growth hormone and IGF-1 elevation rather than short pulses.",
    "Small human studies showed prolonged increases in growth hormone and IGF-1. Long-term safety has not been established.",
    REG_RESTRICT_MOVING)
add("CJC-1295 + Ipamorelin", "cjc-1295-ipamorelin", "growth-hormone", "blend", "GHRH analog plus secretagogue blend",
    "This blend pairs CJC-1295, a GHRH analog, with ipamorelin, a growth hormone secretagogue.",
    "The two act on different receptors, and the combination is intended to produce a stronger growth hormone pulse than either alone.",
    "Each component has limited human data, and the combination itself has not been studied in controlled trials.",
    REG_RESTRICT_MOVING)
add("GHRP-2", "ghrp-2", "growth-hormone", "abroad", "Pralmorelin",
    "GHRP-2 is a synthetic growth hormone-releasing peptide.",
    "It activates the ghrelin receptor to release growth hormone and can also increase appetite, cortisol and prolactin.",
    "It has been used in Japan as a diagnostic test for growth hormone deficiency. Evidence for wellness uses is limited.",
    REG_RESTRICT_STAYING)
add("GHRP-6", "ghrp-6", "growth-hormone", "research", "Growth hormone-releasing hexapeptide",
    "GHRP-6 is one of the earliest synthetic growth hormone-releasing peptides.",
    "It triggers growth hormone release through the ghrelin receptor and strongly increases hunger.",
    "Human research is mostly older, small physiology studies. There are no modern controlled trials for wellness uses.",
    REG_RESTRICT_STAYING)
add("Tesamorelin", "tesamorelin", "growth-hormone", "approved", "Egrifta",
    "Tesamorelin is a stabilized analog of growth hormone-releasing hormone.",
    "It stimulates natural growth hormone release, which reduces deep abdominal (visceral) fat.",
    "Randomized trials showed reduced visceral fat in people with HIV-associated lipodystrophy, which led to FDA approval.",
    "FDA approved as Egrifta to reduce excess abdominal fat in adults with HIV-associated lipodystrophy. Other uses are off-label.")
add("Sermorelin", "sermorelin", "growth-hormone", "approved", "GRF 1-29, formerly Geref",
    "Sermorelin is a short version of growth hormone-releasing hormone made of its first 29 amino acids.",
    "It signals the pituitary to release growth hormone in natural pulses.",
    "It was previously FDA approved for diagnosing and treating growth hormone deficiency in children before the manufacturer discontinued it for business reasons.",
    "The branded product is no longer marketed. Any current use is through compounding, which your provider confirms is lawful.")
add("IGF-1 LR3", "igf-1-lr3", "growth-hormone", "research", "Long R3 IGF-1",
    "IGF-1 LR3 is a modified, longer-acting form of insulin-like growth factor 1, the hormone growth hormone works through.",
    "The modification keeps it from binding to IGF carrier proteins, so it stays active longer.",
    "It is used mainly in cell culture research. There are no controlled human trials, and IGF-1 analogs can cause low blood sugar.",
    REG_UNAPPROVED + " An approved form of IGF-1 (mecasermin) exists only for severe primary IGF-1 deficiency.")
add("IGF-1 DES", "igf-1-des", "growth-hormone", "research", "Des(1-3) IGF-1",
    "IGF-1 DES is a shortened form of IGF-1 missing its first three amino acids.",
    "It binds weakly to carrier proteins, making it highly potent but very short-acting.",
    "Evidence is limited to laboratory and animal research. There are no human trials.",
    REG_UNAPPROVED)

# ---------------- Healing, regeneration and anti-inflammatory ----------------
add("BPC-157", "bpc-157", "healing", "research", "Body Protection Compound-157, pentadecapeptide",
    "BPC-157 is a 15-amino-acid peptide derived from a protein found in human gastric juice.",
    "In laboratory and animal studies it activates pathways tied to new blood vessel growth (VEGFR2) and nitric oxide signaling, and increases the activity of collagen-producing fibroblasts.",
    "Rodent studies show faster healing of tendon, ligament, muscle and bone injuries. A 2025 systematic review found 35 preclinical studies and only 1 clinical study, with no clinical safety data.",
    REG_RESTRICT_MOVING)
add("TB-500", "tb-500", "healing", "research", "Thymosin beta-4 fragment",
    "TB-500 is a synthetic peptide based on thymosin beta-4, a natural repair protein found in almost every cell.",
    "Thymosin beta-4 binds actin, helping repair cells migrate into injured tissue, form new blood vessels and limit scarring.",
    "Full-length thymosin beta-4 sped healing in phase 2 human skin-ulcer trials. Direct evidence for TB-500 itself and for musculoskeletal injuries in people is very limited.",
    REG_RESTRICT_MOVING)
add("BPC-157 + TB-500", "bpc-157-tb-500", "healing", "blend", "\"Wolverine\" blend",
    "This blend combines BPC-157 and TB-500, two of the most studied recovery peptides.",
    "The two are thought to support healing through different pathways: BPC-157 through blood vessel and collagen signaling, TB-500 through cell migration and scar reduction.",
    "Each component has promising animal research, but the combination has not been studied in human trials.",
    REG_RESTRICT_MOVING)
add("KPV", "kpv", "healing", "research", "Lysine-proline-valine, alpha-MSH fragment",
    "KPV is a three-amino-acid fragment of alpha-melanocyte-stimulating hormone (alpha-MSH).",
    "It is thought to calm inflammation by reducing inflammatory signaling (NF-kB) inside cells.",
    "Lab and animal studies, especially models of colitis and skin inflammation, show anti-inflammatory effects. Human data are lacking.",
    REG_RESTRICT_MOVING)
add("SS-31", "ss-31", "healing", "approved", "Elamipretide, Forzinity",
    "SS-31, known as elamipretide, is a peptide that targets the inner membrane of mitochondria, the cell's energy producers.",
    "It binds cardiolipin, a key mitochondrial lipid, helping stabilize mitochondrial structure and energy production.",
    "In September 2025 the FDA granted accelerated approval to elamipretide (Forzinity) for Barth syndrome, a rare mitochondrial disease, based on improved muscle strength. Trials in other conditions have been mixed.",
    "FDA approved only as Forzinity for Barth syndrome. Other uses are off-label or investigational.")
add("LL-37", "ll-37", "healing", "research", "Cathelicidin antimicrobial peptide",
    "LL-37 is the only human cathelicidin, an antimicrobial peptide made by the immune system.",
    "It helps kill bacteria and modulates immune responses and wound repair.",
    "Lab studies show antimicrobial and wound-healing effects, and small trials have tested it on chronic leg ulcers. It can also drive inflammation in some conditions.",
    REG_RESTRICT_STAYING)
add("ARA-290", "ara-290", "healing", "investigational", "Cibinetide",
    "ARA-290 is a peptide derived from erythropoietin (EPO) that does not stimulate red blood cell production.",
    "It activates a tissue-protective receptor thought to reduce inflammation and support nerve repair.",
    "Small human trials in sarcoidosis-related and diabetic small-fiber neuropathy showed improvements in symptoms and nerve fiber measures.",
    "Not FDA approved. It has been studied as an investigational drug.")

# ---------------- Anti-aging and tissue repair ----------------
add("Follistatin", "follistatin", "anti-aging", "research", "FST-344, myostatin-binding protein",
    "Follistatin is a natural protein that binds and blocks myostatin, a signal that limits muscle growth.",
    "Blocking myostatin and related signals allows more muscle growth in animal models.",
    "Evidence comes mainly from animal research and gene-therapy studies for muscle diseases. Injectable follistatin products have not been studied in controlled human trials.",
    REG_UNAPPROVED)
add("GHK-Cu", "ghk-cu", "anti-aging", "research", "Copper peptide, glycyl-L-histidyl-L-lysine copper",
    "GHK-Cu is a naturally occurring copper-binding peptide found in human plasma, saliva and urine that declines with age.",
    "It attracts immune and blood-vessel cells to injured tissue and stimulates collagen and other skin-matrix proteins.",
    "Animal wound studies and long use in skin-care products support topical skin benefits. There are no strong human studies of injected GHK-Cu.",
    REG_RESTRICT_MOVING)
add("Epitalon", "epitalon", "anti-aging", "research", "Epithalon, AEDG tetrapeptide",
    "Epitalon is a synthetic four-amino-acid peptide modeled on a pineal gland extract.",
    "Researchers have studied its effects on telomerase activity and melatonin rhythms in cells and animals.",
    "Most research comes from a small number of Russian groups using cell, animal and small human studies. Independent controlled trials are lacking.",
    "It is not an FDA-approved drug. An FDA advisory committee reviewed it for compounding in July 2026; final status is still being decided.")
add("Pinealon", "pinealon", "anti-aging", "research", "EDR tripeptide",
    "Pinealon is a three-amino-acid peptide studied as a short regulatory peptide for brain tissue.",
    "It is thought to influence gene expression and protect nerve cells from stress in laboratory models.",
    "Evidence is limited to cell and animal studies plus small reports, mostly from a single research group.",
    REG_UNAPPROVED)
add("Melanotan 1", "melanotan-1", "anti-aging", "approved", "Afamelanotide (Scenesse)",
    "Melanotan 1 is a synthetic analog of alpha-MSH, the hormone that stimulates skin pigmentation.",
    "It activates melanocortin-1 receptors to increase melanin, the skin's natural pigment.",
    "As afamelanotide, a controlled implant, it was FDA approved in 2019 to increase pain-free light exposure in erythropoietic protoporphyria. Research-grade injectable versions are not the approved product.",
    "Only the afamelanotide implant (Scenesse) is FDA approved, for erythropoietic protoporphyria. Other forms and cosmetic tanning uses are not approved.")
add("Melanotan 2", "melanotan-2", "anti-aging", "research", "MT-II",
    "Melanotan 2 is a synthetic melanocortin peptide that affects skin pigmentation, appetite and sexual function.",
    "It activates several melanocortin receptors, not just the pigmentation receptor, which causes broader effects.",
    "Small human studies exist, but regulators worldwide have warned about unlicensed tanning injections and reported side effects including changes in moles.",
    REG_RESTRICT_STAYING)

# ---------------- Brain, mood and cognitive ----------------
add("Selank", "selank", "brain", "abroad", "TP-7, tuftsin analog",
    "Selank is a synthetic peptide based on tuftsin, a natural immune peptide, developed in Russia.",
    "It is thought to influence GABA and serotonin signaling, which relate to anxiety and stress.",
    "It is registered in Russia for anxiety. Western controlled trials are lacking.",
    "Approved in Russia. " + REG_RESTRICT_MOVING)
add("Semax", "semax", "brain", "abroad", "ACTH(4-10) analog",
    "Semax is a synthetic peptide derived from a fragment of adrenocorticotropic hormone (ACTH), developed in Russia.",
    "It is thought to increase brain-derived neurotrophic factor (BDNF) and support nerve cell function.",
    "It is used in Russia for stroke recovery and cognitive conditions, based largely on Russian studies. Western controlled trials are lacking.",
    "Approved in Russia. " + REG_RESTRICT_MOVING)
add("KLOW", "klow", "brain", "blend", "BPC-157, TB-500, KPV and GHK-Cu blend",
    "KLOW is a multi-peptide blend that combines BPC-157, TB-500, KPV and GHK-Cu.",
    "Each component is thought to act on a different repair or inflammation pathway, from blood vessel growth to collagen production.",
    "Each component has mostly animal and laboratory research. The blend itself has not been studied in human trials.",
    "None of the components is an FDA-approved drug for these uses. " + REG_RESTRICT_MOVING.split(". ")[1] + ".")

# ---------------- Immunity and longevity ----------------
add("Thymalin", "thymalin", "immunity", "abroad", "Thymus peptide complex",
    "Thymalin is a peptide complex originally extracted from the thymus, the gland that trains immune T-cells.",
    "It is thought to support T-cell maturation and immune balance.",
    "It has been used in Russia, with research largely from Russian groups. Independent controlled trials are lacking.",
    "Used in Russia. " + REG_UNAPPROVED)
add("Thymosin Alpha-1", "thymosin-alpha-1", "immunity", "abroad", "Thymalfasin, Zadaxin",
    "Thymosin alpha-1 is a 28-amino-acid peptide originally isolated from the thymus.",
    "It enhances T-cell function and immune signaling.",
    "As thymalfasin (Zadaxin), it is approved in a number of countries outside the U.S. for hepatitis B and as an immune adjunct, based on clinical trials.",
    "Approved in several countries outside the U.S. Not FDA approved. " + REG_RESTRICT_MOVING)
add("Thymosin Alpha-1 + Thymulin", "thymosin-alpha-1-thymulin", "immunity", "blend", "Thymic peptide blend",
    "This blend combines thymosin alpha-1 with thymulin, a zinc-dependent thymic hormone.",
    "Both are thymus-derived peptides involved in T-cell development and immune regulation.",
    "Thymosin alpha-1 has clinical trial data for specific infections; thymulin research is mostly older and preclinical. The combination has not been studied in human trials.",
    REG_UNAPPROVED)

# ---------------- Sexual health and hormone related ----------------
add("Oxytocin", "oxytocin", "sexual-health", "approved", "Pitocin",
    "Oxytocin is a natural hormone made in the brain that plays roles in childbirth, breastfeeding and social bonding.",
    "It acts on oxytocin receptors in the uterus, breast and brain.",
    "Injectable oxytocin is FDA approved for labor and postpartum care. Intranasal oxytocin for social, mood or sexual uses has mixed trial results.",
    "FDA approved (Pitocin) for labor and postpartum bleeding. Other uses are off-label or investigational.")
add("PT-141", "pt-141", "sexual-health", "approved", "Bremelanotide, Vyleesi",
    "PT-141, known as bremelanotide, is a melanocortin receptor agonist that acts in the brain.",
    "It activates melanocortin-4 receptors involved in sexual desire, rather than acting on blood flow.",
    "Phase 3 trials led to FDA approval in 2019 for hypoactive sexual desire disorder in premenopausal women.",
    "FDA approved as Vyleesi for premenopausal women with hypoactive sexual desire disorder. Other uses are off-label.")
add("Kisspeptin", "kisspeptin", "sexual-health", "research", "Kisspeptin-10",
    "Kisspeptin is a natural peptide that sits at the top of the reproductive hormone chain.",
    "It triggers release of GnRH, which drives LH, FSH and sex hormone production.",
    "Small human studies have tested it to trigger egg maturation in IVF and to study reproductive hormones. It is not established for general wellness.",
    REG_UNAPPROVED)

# ---------------- Energy, metabolism and mitochondria ----------------
add("NAD+", "nad", "energy", "research", "Nicotinamide adenine dinucleotide (coenzyme)",
    "NAD+ is a coenzyme, not a peptide, that every cell uses to turn food into energy and to repair DNA.",
    "NAD+ levels decline with age, and raising them is thought to support mitochondrial function and cellular repair.",
    "Human trials have mostly tested oral precursors such as NR and NMN, with modest effects. Evidence for injected or IV NAD+ is limited.",
    "NAD+ is not an FDA-approved drug for wellness uses. Your provider confirms what forms are lawful and appropriate.")
add("MOTS-c", "mots-c", "energy", "research", "Mitochondrial-derived peptide",
    "MOTS-c is a peptide encoded in mitochondrial DNA that acts as a metabolic signal.",
    "It is thought to improve insulin sensitivity and how muscle uses glucose, partly through the AMPK pathway.",
    "Mouse studies show improved metabolism and exercise capacity. Human data are limited to observational and early studies.",
    REG_RESTRICT_MOVING)
add("MGF", "mgf", "energy", "research", "Mechano growth factor, IGF-1Ec",
    "MGF is a splice variant of IGF-1 that muscle produces after mechanical stress or injury.",
    "It is thought to activate muscle stem (satellite) cells involved in repair.",
    "Evidence comes from cell and animal studies. There are no controlled human trials, and its stability in the body is limited.",
    REG_UNAPPROVED + " A pegylated form (PEG-MGF) is on FDA's restricted compounding list.")
add("SLU-PP-332", "slu-pp-332", "energy", "research", "ERR agonist (small molecule), \"exercise mimetic\"",
    "SLU-PP-332 is a small molecule, not a peptide, that activates estrogen-related receptors (ERRs) involved in muscle energy metabolism.",
    "It switches on genes linked to mitochondrial energy production, mimicking some effects of endurance exercise.",
    "Evidence is limited to mouse studies showing improved endurance and reduced fat. There are no human trials.",
    REG_UNAPPROVED)

# ---------------- Sleep ----------------
add("DSIP", "dsip", "sleep", "research", "Delta sleep-inducing peptide, emideltide",
    "DSIP is a nine-amino-acid peptide first isolated in the 1970s and named for its link to deep sleep.",
    "Its mechanism is not well understood; it may influence sleep architecture and stress hormones.",
    "Small human studies from the 1980s and 1990s gave mixed results on sleep. Modern controlled trials are lacking.",
    REG_UNAPPROVED)

# ---------------- Reproductive, fertility and endocrine ----------------
add("Gonadorelin", "gonadorelin", "reproductive", "approved", "Synthetic GnRH, LHRH",
    "Gonadorelin is a synthetic version of gonadotropin-releasing hormone (GnRH), the brain signal that controls reproductive hormones.",
    "It stimulates the pituitary to release LH and FSH, which drive testosterone, estrogen and fertility.",
    "It has been used as a diagnostic test of pituitary function and in fertility medicine. Evidence for other uses, such as during testosterone therapy, is limited.",
    "A gonadorelin product was previously FDA approved for diagnostic use. Current use is typically through compounding, which your provider confirms is lawful.")
add("VIP", "vip", "reproductive", "investigational", "Vasoactive intestinal peptide, aviptadil",
    "VIP is a natural neuropeptide found in the gut, lungs and brain.",
    "It relaxes smooth muscle, widens blood vessels and calms inflammation.",
    "As aviptadil, it has been studied in lung conditions and erectile dysfunction, with mixed results; a combination with phentolamine is approved for erectile dysfunction in some countries.",
    "Not FDA approved. " + REG_UNAPPROVED)

# ---------------- Additional ----------------
add("GLOW", "glow", "anti-aging", "blend", "Skin and repair peptide blend",
    "GLOW is a multi-peptide blend aimed at skin and tissue repair. [Confirm the components in your formulation]",
    "Its components are chosen for collagen, blood vessel and repair signaling described in their individual library pages.",
    "Individual components have mostly animal and laboratory research. The blend itself has not been studied in human trials.",
    "None of the components is an FDA-approved drug for these uses. Your provider confirms what is lawful and appropriate.")
