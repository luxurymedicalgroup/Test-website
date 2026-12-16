#!/usr/bin/env python3
"""Generate one page per Colorado city served by telehealth.

Usage: python3 make_cities.py PROJECT_DIR"""
import html
import os
import sys

OUT = sys.argv[1]
GOLD = "background: linear-gradient(120deg, #8B6B2F, #C9A45C 38%, #F3DFA6 52%, #C9A45C 66%, #8B6B2F); color: #140F04; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px; text-decoration: none; font-weight: 600; padding: 16px 26px"
GHOST = "border: 1px solid #C9A45C; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.12em; font-size: 13px; background: rgba(5,5,5,0.4); color: #F5F3EE; text-decoration: none; padding: 15px 26px"
H2 = '<h2 data-polished style="margin: 18px 0 0; font-family: Cinzel, Georgia, serif; font-weight: 500; font-size: 31px; color: #F5F3EE">%s</h2>'

CITIES = [
 {"slug": "denver", "name": "Denver", "county": "Denver metro",
  "intro": "Luxury Medical Group is based in Denver, Colorado. Denver members get Luxury Medical Group team-guided weight management, peptide therapy and recovery care by telehealth, with every order cold-shipped to their home and weekly check-ins from a dedicated care coordinator team. There is no clinic to drive to: your care fits around work, commutes and family.",
  "angle_h": "Built for busy Denver schedules",
  "angle": ["Denver professionals tell us the hardest part of getting healthier is finding the time. Telehealth visits and weekly check-ins by call or text mean no waiting rooms, no traffic on I-25 and no time off work.",
            "Because we are based here, our team knows Colorado life: long hikes and ski days on the weekend, desk days during the week and the mile-high altitude that can make hydration and sleep a little harder. Your plan is built around how you actually live."],
  "programs": ["weight", "peptides", "performance"],
  "faqs": [("Do you have a clinic I can visit in Denver?", "No. We are based in Denver, Colorado, and serve patients nationwide through telehealth. Consultations, check-ins and support all happen by phone, video and text, and orders are cold-shipped to your home."),
           ("How fast can I start in Denver?", "Book a free consultation and our team will walk you through next steps. Orders are cold-shipped directly to your Denver-area address."),
           ("Do you serve the whole Denver metro?", "Yes. Because care is delivered by telehealth, we serve Denver, Aurora, Lakewood, Littleton, Englewood, Highlands Ranch, Westminster, Arvada, Boulder and anywhere else in Colorado.")]},
 {"slug": "colorado-springs", "name": "Colorado Springs", "county": "El Paso County",
  "intro": "Luxury Medical Group serves Colorado Springs by telehealth from our base in Denver. Members get Luxury Medical Group team-guided weight management, peptide therapy and recovery care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home. Eligible veterans and first responders receive 20% off memberships.",
  "angle_h": "For military families, veterans and first responders",
  "angle": ["Colorado Springs is home to Fort Carson, Peterson Space Force Base, Schriever Space Force Base and the U.S. Air Force Academy, and one of the largest veteran communities in the country. Our co-founder Chandler Phillips spent 13 years in law enforcement, including SWAT, so we understand the physical demands of service.",
            "Eligible veterans, police, fire, EMS, dispatch and corrections receive 20% off every membership. Plans are built around shift work, recovery from training and duty injuries, and the long hours that make consistent health hard."],
  "programs": ["responders", "recovery", "weight"],
  "faqs": [("Do veterans in Colorado Springs get a discount?", "Yes. Eligible veterans and first responders receive 20% off memberships. Our team confirms eligibility at your free consultation."),
           ("Do I need to drive to Denver?", "No. Care is delivered entirely by telehealth, and orders are cold-shipped to your Colorado Springs address."),
           ("Can you work around shift schedules?", "Yes. Check-ins happen by call or text, and our care team is available 7 days a week.")]},
 {"slug": "fort-collins", "name": "Fort Collins", "county": "Larimer County",
  "intro": "Luxury Medical Group serves Fort Collins and northern Colorado by telehealth from our base in Denver. Members get Luxury Medical Group team-guided weight management, peptide therapy, performance and recovery care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home.",
  "angle_h": "For an active northern Colorado lifestyle",
  "angle": ["Fort Collins is one of the most active towns in the state, from cycling and trail running around Horsetooth Reservoir to climbing, paddling the Poudre and weekend trips into the mountains. Many of our northern Colorado members come to us for performance and recovery support rather than weight loss alone.",
            "Your plan pairs nutrition, strength and sleep strategy with specialist-reviewed peptide options where appropriate, so you can train consistently and recover well."],
  "programs": ["performance", "recovery", "weight"],
  "faqs": [("Do you serve Loveland, Windsor and Greeley too?", "Yes. Care is delivered by telehealth anywhere in Colorado, including Fort Collins, Loveland, Windsor, Greeley and Wellington."),
           ("Is there a clinic in Fort Collins?", "No. We are based in Denver and serve patients nationwide through telehealth, with orders cold-shipped to your home."),
           ("Can you help with training recovery?", "Yes. Our performance and injury recovery programs combine nutrition, strength, sleep and recovery planning with peptide options reviewed by your peptide specialist.")]},
 {"slug": "aspen", "name": "Aspen", "county": "Pitkin County",
  "intro": "Luxury Medical Group serves Aspen and the Roaring Fork Valley by telehealth from our base in Denver. Members get private, Luxury Medical Group team-guided weight management, peptide therapy, injury recovery and longevity care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home.",
  "angle_h": "Private, concierge care that travels with you",
  "angle": ["Many Aspen residents split time between homes or travel often. Telehealth care means your plan, your care coordinator and your peptide specialist go wherever you are, and orders can be cold-shipped to your Aspen address or your other home where legally permitted.",
            "Ski days at Aspen Mountain, Snowmass, Highlands and Buttermilk are hard on knees, shoulders and backs. Our injury recovery program supports a structured return to activity, with peptide options reviewed by your peptide specialist where appropriate."],
  "programs": ["recovery", "longevity", "weight"],
  "faqs": [("Can I keep my care when I travel?", "Yes. Care is by telehealth, so check-ins continue wherever you are. Our team confirms shipping for each address before your order goes out."),
           ("Do you serve Snowmass, Basalt and Carbondale?", "Yes. We serve the whole Roaring Fork Valley, and the rest of Colorado, by telehealth."),
           ("Is my care private?", "Yes. Visits happen by phone or video, and orders arrive in discreet, temperature-controlled packaging.")]},
 {"slug": "vail", "name": "Vail", "county": "Eagle County",
  "intro": "Luxury Medical Group serves Vail and the Vail Valley by telehealth from our base in Denver. Members get Luxury Medical Group team-guided injury recovery, performance, weight management and peptide care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home.",
  "angle_h": "Recovery and performance for mountain life",
  "angle": ["Life in the Vail Valley revolves around the mountain: long ski and ride days in winter, and biking and hiking all summer. Whether you live here year-round, work on the mountain or come up on weekends, our recovery and performance programs help you stay active.",
            "Your plan includes a structured return-to-activity approach, nutrition and sleep strategy and peptide options reviewed by your peptide specialist where appropriate, with your care coordinator checking in every week."],
  "programs": ["recovery", "performance", "weight"],
  "faqs": [("Do you serve Avon, Edwards and Eagle?", "Yes. We serve the whole Vail Valley, including Avon, Beaver Creek, Edwards, Eagle and Minturn, by telehealth."),
           ("Do I need an in-person visit?", "No. Consultations and check-ins happen by phone, video and text, and orders are cold-shipped to your home."),
           ("Can you help me recover from a ski injury?", "Yes. Our injury recovery program supports your rehab with nutrition, sleep and recovery planning and peptide options reviewed by your peptide specialist where appropriate. See a doctor right away for urgent injuries.")]},
 {"slug": "castle-rock", "name": "Castle Rock", "county": "Douglas County",
  "intro": "Luxury Medical Group serves Castle Rock by telehealth from our base in Denver. Members get Luxury Medical Group team-guided weight management, peptide therapy and longevity care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home.",
  "angle_h": "Care that fits a Castle Rock family schedule",
  "angle": ["Castle Rock sits between Denver and Colorado Springs, and many members here split their week between a commute on I-25, kids' activities and weekend hikes up the Rock. Telehealth visits and check-ins by call or text mean you never lose an afternoon to a waiting room.",
            "Many Castle Rock members come to us to lose weight and keep it off while protecting muscle. Your plan combines GLP-1 medicine when clinically appropriate with protein, strength and sleep strategy, and your care team checks in every week."],
  "programs": ["weight", "longevity", "performance"],
  "faqs": [("Do you serve Castle Pines, Larkspur and Franktown?", "Yes. Care is delivered by telehealth across Douglas County, including Castle Rock, Castle Pines, Larkspur, Franktown and Sedalia."),
           ("Is there a clinic in Castle Rock?", "No. We are based in Denver, Colorado, and serve patients nationwide through telehealth. Orders are cold-shipped to your home."),
           ("How do I get started?", "Book a free consultation or take the 2-minute quiz. Our team will walk you through next steps and your membership options.")]},
 {"slug": "lone-tree", "name": "Lone Tree", "county": "Douglas County",
  "intro": "Luxury Medical Group serves Lone Tree and the south Denver metro by telehealth from our base in Denver. Members get Luxury Medical Group team-guided weight management, performance and peptide care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home.",
  "angle_h": "Concierge care for busy south metro professionals",
  "angle": ["Lone Tree and the nearby Park Meadows, RidgeGate and Inverness business areas are full of professionals with packed calendars. Our telehealth model gives you direct access to your care team 7 days a week without blocking out time for office visits.",
            "Members here often want more energy, better body composition and a plan they can sustain through travel and long workdays. Your plan is built around your schedule, with your peptide specialist adjusting it as you progress."],
  "programs": ["weight", "performance", "peptides"],
  "faqs": [("Do you serve Highlands Ranch and Centennial?", "Yes. We serve the whole south metro by telehealth, including Lone Tree, Highlands Ranch, Centennial, Littleton and Englewood."),
           ("Can I keep my plan when I travel for work?", "Yes. Check-ins happen by call, text or video wherever you are, and our team confirms shipping for each address."),
           ("How quickly will someone reply?", "Our team replies in 1 hour or less, 8 AM to 11 PM Mountain time, 7 days a week.")]},
 {"slug": "parker", "name": "Parker", "county": "Douglas County",
  "intro": "Luxury Medical Group serves Parker by telehealth from our base in Denver. Members get Luxury Medical Group team-guided weight management, injury recovery and peptide care, weekly check-ins from a dedicated care coordinator team and every order cold-shipped to their home. Eligible veterans and first responders receive 20% off memberships.",
  "angle_h": "Weight loss and recovery for active Parker families",
  "angle": ["Parker families stay busy, from trail time along Cherry Creek to youth sports and weekend projects. Our members here often want to lose weight, recover from nagging injuries and keep up with their kids, without adding another appointment to the calendar.",
            "Parker is also home to many police officers, firefighters and veterans. Eligible first responders and veterans receive 20% off every membership, with care built around shift work and recovery."],
  "programs": ["weight", "recovery", "responders"],
  "faqs": [("Do you serve Elizabeth, Stonegate and southeast Aurora?", "Yes. Care is delivered by telehealth anywhere in Colorado, including Parker, Stonegate, Elizabeth, Franktown and southeast Aurora."),
           ("Do first responders in Parker get a discount?", "Yes. Eligible police, fire, EMS, dispatch, corrections and veterans receive 20% off memberships. Our team confirms eligibility at your free consultation."),
           ("Do I ever need to come in person?", "No. Consultations and check-ins happen by phone, video and text, and orders are cold-shipped to your home.")]},
]
PROG = {
 "weight": ("Medical weight management", "GLP-1 medicine when clinically appropriate, with nutrition and body-composition guidance.", "WeightManagement.dc.html"),
 "peptides": ("Peptide therapy", "Options reviewed by your peptide specialist, considered only where legally available and clinically appropriate.", "PeptideLibrary.dc.html"),
 "performance": ("Performance optimization", "Plans for energy, strength, endurance and body composition.", "PerformanceService.dc.html"),
 "recovery": ("Injury recovery", "A structured return to activity, with peptide options where appropriate.", "RecoveryService.dc.html"),
 "responders": ("First responder and veteran wellness", "Care built around shift work and recovery, with 20% off memberships.", "FirstResponders.dc.html"),
 "longevity": ("Longevity and healthy aging", "A long-term plan for metabolic health, with a lab panel available for a one-time $300.", "Memberships.dc.html"),
}


def esc(t):
    return html.escape(t, quote=False)


def page(c):
    n = esc(c["name"])
    b = []
    b.append('<section style="max-width: 1000px; margin: 0 auto; padding: 72px 32px 40px; display: flex; flex-direction: column; gap: 20px">')
    b.append('<nav aria-label="Breadcrumb" style="font-size: 13px; color: #8E8A82"><a href="Main.dc.html" style="color: #A8A49C; text-decoration: none">Home</a> / <a href="Locations.dc.html" style="color: #A8A49C; text-decoration: none">Locations</a> / %s</nav>' % n)
    b.append('<span style="color: #C9A45C; font-size: 12px; letter-spacing: 0.24em; text-transform: uppercase">%s, Colorado · Telehealth</span>' % esc(c["county"]))
    b.append('<h1 style="margin: 0; font-family: Cinzel, Georgia, serif; font-weight: 500; font-size: 47px; line-height: 1.12; text-transform: uppercase; letter-spacing: 0.04em">Concierge weight loss and peptide therapy in %s</h1>' % n)
    b.append('<p style="margin: 0; font-size: 18px; color: #D9D5CC">%s</p>' % esc(c["intro"]))
    b.append('<div style="display: flex; flex-wrap: wrap; gap: 14px"><a href="Main.dc.html#book" style="%s">Book a free consultation</a><a href="Quiz.dc.html" style="%s">Take the 2-minute quiz</a></div>' % (GOLD, GHOST))
    b.append('</section>')
    b.append('<section style="max-width: 1000px; margin: 0 auto; padding: 24px 32px 56px; display: flex; flex-direction: column; gap: 18px; font-size: 17px; color: #D9D5CC">')
    b.append(H2 % esc(c["angle_h"]))
    for p in c["angle"]:
        b.append('<p style="margin: 0">%s</p>' % esc(p))
    b.append(H2 % ("How care works in %s" % n))
    b.append('<ol style="margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px">')
    for i, (t, d) in enumerate([("Free consultation", "A private call about your goals and health history."),
                                ("Your personalized plan", "Our clinical team reviews your intake and builds a plan around your goals."),
                                ("Cold-shipped to %s" % c["name"], "Orders arrive at your home in temperature-controlled packaging."),
                                ("Weekly check-ins", "Your care coordinator checks in every week, and our team is available 7 days a week.")]):
        b.append('<li style="border: 1px solid #2A2722; background: #121211; padding: 24px; display: flex; flex-direction: column; gap: 6px"><span style="color: #C9A45C; font-family: Cinzel, Georgia, serif; font-size: 22px">0%d</span><strong style="color: #F5F3EE; font-weight: 600">%s</strong><span style="font-size: 15px; color: #A8A49C">%s</span></li>' % (i + 1, esc(t), esc(d)))
    b.append('</ol>')
    b.append(H2 % ("Popular programs in %s" % n))
    b.append('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px">')
    for k in c["programs"]:
        t, d, href = PROG[k]
        b.append('<a href="%s" style="border: 1px solid #2A2722; background: #121211; padding: 26px; text-decoration: none; color: #F5F3EE; display: flex; flex-direction: column; gap: 8px"><span style="font-family: Cinzel, Georgia, serif; font-size: 22px">%s</span><span style="color: #A8A49C; font-size: 15px">%s</span><span style="color: #C9A45C; font-size: 14px; margin-top: auto">Learn more</span></a>' % (href, esc(t), esc(d)))
    b.append('</div>')
    b.append('<p style="margin: 0">Memberships run $499 to $999 per month, and the first consultation is free. <a href="Memberships.dc.html">Compare memberships</a> or <a href="Walkthrough.dc.html">see a day in your membership</a>.</p>')
    b.append(H2 % ("%s FAQ" % n))
    for i, (q, a) in enumerate(c["faqs"]):
        b.append('<details%s style="border-bottom: 1px solid #2A2722; padding: 16px 0"><summary style="font-weight: 500; color: #F5F3EE">%s</summary><p style="margin: 10px 0 0">%s</p></details>' % (" open" if i == 0 else "", esc(q), esc(a)))
    others = [o for o in CITIES if o["slug"] != c["slug"]]
    b.append(H2 % "Other Colorado cities we serve")
    b.append('<div style="display: flex; flex-wrap: wrap; gap: 10px">' + "".join(
        '<a href="City_%s.dc.html" style="border: 1px solid #3A362F; border-radius: 999px; color: #D9D5CC; text-decoration: none; padding: 10px 18px; font-size: 14px">%s</a>' % (o["slug"].replace("-", "_"), esc(o["name"])) for o in others)
        + '<a href="Locations.dc.html" style="border: 1px solid #3A362F; border-radius: 999px; color: #D9D5CC; text-decoration: none; padding: 10px 18px; font-size: 14px">All 50 states</a></div>')
    b.append('</section>')
    return "\n".join(b)


HEAD = open(os.path.join(OUT, "Quiz.dc.html"), encoding="utf-8").read()
start, end = HEAD.index("<section"), HEAD.index("<dc-import name=\"Footer\"")
for c in CITIES:
    doc = HEAD[:start] + page(c) + "\n\n" + HEAD[end:]
    doc = doc.replace("<title>Eligibility quiz</title>", "<title>City: %s</title>" % c["name"]).replace('"height":1300', '"height":3400')
    with open(os.path.join(OUT, "City_%s.dc.html" % c["slug"].replace("-", "_")), "w", encoding="utf-8") as f:
        f.write(doc)
print(len(CITIES), "city pages written")
