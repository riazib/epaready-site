"""Builds the standalone SEO landing pages from content below, reusing the
homepage header, footer and /assets/site.css. Run from the repo root:
    python3 tools/build_pages.py
"""
import html, json, re, os

SITE = "https://epaready.ai"
idx = open("index.html", encoding="utf-8").read()

def grab(start, end):
    i = idx.find(start)
    return idx[i: idx.find(end, i) + len(end)]

def absolute(fragment):
    return re.sub(r'href="#', 'href="/#', fragment)

HEADER = absolute(grab('<header aria-label="Main navigation bar">', "</header>"))
FOOTER = absolute(grab('<footer class="onforest"', "</footer>"))

EXTRA_CSS = ""  # landing styles live in site.css (.lp-*)

def esc(t):
    return html.escape(t, quote=True)

def page(slug, title, desc, h1, eyebrow, lead, sections, faqs, related, service=None):
    url = f"{SITE}/{slug}/"
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": h1, "item": url}]}
    graph = [crumbs, {"@type": "WebPage", "@id": url, "url": url, "name": title,
                      "description": desc, "inLanguage": "en-GB",
                      "isPartOf": {"@id": SITE + "/#website"}}]
    if service:
        graph.append({"@type": "Service", "name": service, "serviceType": "End-point assessment preparation",
                      "provider": {"@id": SITE + "/#org"}, "areaServed": {"@type": "Country", "name": "United Kingdom"},
                      "url": url, "description": desc})
    if faqs:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
            for q, a in faqs]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)

    body = []
    for sec in sections:
        cls = "band soft" if sec.get("soft") else "band"
        inner = f'<div class="head"><p class="eyebrow">{sec["eyebrow"]}</p><h2>{sec["h2"]}</h2>'
        if sec.get("lead"):
            inner += f'<p class="lead">{sec["lead"]}</p>'
        inner += "</div>"
        if sec.get("cards"):
            inner += '<div class="lp-grid">' + "".join(
                f'<div class="lp-card"><h3>{t}</h3><p>{p}</p></div>' for t, p in sec["cards"]) + "</div>"
        if sec.get("list"):
            inner += '<ul class="lp-list">' + "".join(f"<li>{x}</li>" for x in sec["list"]) + "</ul>"
        if sec.get("html"):
            inner += sec["html"]
        body.append(f'<section class="{cls}"><div class="wrap">{inner}</div></section>')

    faq_html = ""
    if faqs:
        faq_html = ('<section class="band soft" id="faq"><div class="wrap faqwrap"><div class="head">'
                    '<p class="eyebrow">Questions</p><h2>Frequently asked questions</h2></div><div>'
                    + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faqs)
                    + "</div></div></section>")
    rel = ('<section class="band"><div class="wrap"><div class="head"><p class="eyebrow">Keep reading</p>'
           '<h2>Related pages</h2></div><div class="lp-grid">'
           + "".join(f'<a class="lp-card lp-link" href="{u}"><h3>{t}</h3><p>{p}</p></a>' for u, t, p in related)
           + "</div></div></section>")
    cta = ('<section class="band lp-cta"><div class="wrap"><div class="head"><p class="eyebrow">Next step</p>'
           '<h2>Request a free 20-minute call</h2><p class="lead">Tell us your standard, assessment methods and gateway '
           'date, and we will suggest the right plan. No obligation.</p></div><div class="ctas">'
           '<a class="btn lem" href="/#contact?type=call">Request a free call</a>'
           '<a class="btn out" href="/#contact?type=brochure">Request our brochure</a></div></div></section>')

    doc = f"""<!DOCTYPE html>
<html lang="en-GB" data-t="plum">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:site_name" content="EPAReady.AI">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#3A1250">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/syne.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=20261202">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{HEADER}
<main id="main" tabindex="-1">
<section class="wrap lp-hero">
<nav class="lp-crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span>{h1}</span></nav>
<p class="eyebrow">{eyebrow}</p>
<h1>{h1}</h1>
<p class="lead">{lead}</p>
<div class="ctas"><a class="btn lem" href="/#contact?type=call">Request a free 20-minute call</a><a class="btn out" href="/#services">See all services</a></div>
<ul class="creds" aria-label="Credentials"><li>Qualified assessor</li><li>Assessed for multiple EPAOs</li><li>Online, 1-to-1, UK-wide</li></ul>
</section>
{''.join(body)}
{faq_html}
{cta}
{rel}
</main>
{FOOTER}
<script src="/assets/consent.js?v=2" defer></script>
</body>
</html>
"""
    os.makedirs(slug, exist_ok=True)
    open(f"{slug}/index.html", "w", encoding="utf-8").write(doc)
    return url

SERVICES_HTML = None

def prep_cards(project_first=False):
    cards = [
        ("Consultation", "We look at your standard, portfolio and gateway date, then agree your study plan."),
        ("Revision session", "Targeted 1-to-1 revision on the KSBs and topics you need most."),
        ("Tailored prep guide", "Your gaps, what to revise and the questions to practise, written from your consultation."),
        ("Mock Assessment Method 1", "A live mock of your first method, such as a project presentation with questions, with feedback."),
        ("Mock Assessment Method 2", "A live mock of your second method, usually a professional discussion, with feedback."),
        ("Project review", "Detailed written feedback on your project against the assessment outcomes and grade descriptors."),
    ]
    if project_first:
        cards.insert(0, cards.pop())
    return cards

STD_LINKS = [
    ("/ai-and-automation-epa-preparation/", "AI and Automation L4", "Project reviews and mocks matched to your assessment organisation's methods."),
    ("/data-analyst-epa-preparation/", "Data Analyst L4", "Practise the project presentation and the professional discussion."),
    ("/data-engineer-epa-preparation/", "Data Engineer L5", "Mock the presentation and the 80-minute professional discussion."),
    ("/digital-support-technician-epa-preparation/", "Digital Support Technician L3", "Prepare for the project, questioning and professional discussion."),
    ("/what-is-end-point-assessment/", "What is end-point assessment?", "A plain-English guide to EPA, gateway and the new apprenticeship assessments."),
    ("/training-providers/", "For training providers", "Readiness reviews, cohort mocks, marking support and tutor CPD."),
]
def related(exclude):
    return [r for r in STD_LINKS if r[0] != exclude][:3]

INDEP = ("We are not an end-point assessment organisation and never prepare a learner for an assessment we have "
         "written or may assess. Tell us your assessment organisation on your free call.")

pages = []

# ---------------- AI and Automation L4
slug = "ai-and-automation-epa-preparation"
pages.append(page(slug,
    "AI and Automation Practitioner L4 EPA Preparation | Project Reviews & Mocks | EPAReady.AI",
    "Prepare for your AI and Automation Level 4 apprenticeship assessment: independent project reviews and live mock assessments matched to your assessment organisation's methods. Online, 1-to-1.",
    "AI and Automation L4 assessment preparation", "AI and Automation Practitioner · Level 4",
    "AI and Automation L4 is already on a new-style assessment plan, so every assessment includes a project and your assessment organisation chooses the other methods. We review your project and run mocks that match those methods, minute for minute.",
    [
        {"eyebrow": "How the assessment works", "h2": "What makes AI and Automation L4 different",
         "list": ["Every assessment includes a project.",
                  "Your assessment organisation chooses the other methods, such as a presentation, professional discussion, simulated task, portfolio or Q&amp;A, and sets the timings.",
                  "You can be assessed during your programme, not only at the end.",
                  "Some parts may be marked by your training provider, so accuracy and consistency matter."]},
        {"soft": True, "eyebrow": "How we help", "h2": "Preparation built around your project",
         "lead": "We recommend EPA Ready Plus for AI and Automation L4: consultation and prep guide, a project review with written feedback, a revision session and mocks matched to your methods. If your assessment is a project plus one method, we drop the mock you don't need.",
         "cards": prep_cards(project_first=True)},
        {"eyebrow": "Independence", "h2": "Independent from your real assessment", "lead": INDEP},
    ],
    [("Does every AI and Automation L4 assessment include a project?", "Yes. Every AI and Automation L4 assessment includes a project. Your assessment organisation chooses the other methods and the timings."),
     ("Can you mock the methods my assessment organisation uses?", "Yes. Tell us your methods and timings and every mock is set up to match them, minute for minute."),
     ("When should I get my project reviewed?", "Before you submit it, with enough time to act on the feedback. Book a free call and we will plan around your dates."),
     ("Can my employer or training provider pay?", "Yes. Employers and training providers often book for their apprentices, and we invoice them directly.")],
    related("/" + slug + "/"), service="AI and Automation L4 apprenticeship assessment preparation"))

# ---------------- Data Analyst L4
slug = "data-analyst-epa-preparation"
pages.append(page(slug,
    "Data Analyst Level 4 EPA Preparation | Mock Presentation & Professional Discussion | EPAReady.AI",
    "Data Analyst L4 end-point assessment preparation: live mocks of the 40-minute project presentation and 60-minute professional discussion, revision and portfolio checks from an experienced assessor.",
    "Data Analyst Level 4 EPA preparation", "Data Analyst · Level 4",
    "Practise both Data Analyst L4 assessment methods with someone who assesses for a living, close your KSB gaps and walk into your EPA knowing exactly what to expect.",
    [
        {"eyebrow": "How the assessment works", "h2": "The two Data Analyst L4 assessment methods",
         "cards": [("Method 1: project presentation with questions", "40 minutes on the older-style plan. You present your work-based project and answer the assessor's questions."),
                   ("Method 2: professional discussion", "60 minutes, underpinned by your portfolio. The assessor explores the KSBs not fully covered by the project."),
                   ("Timings", "The assessor can add up to 10% to either method. If your plan or assessment organisation differs, we match your mocks to it.")]},
        {"soft": True, "eyebrow": "How we help", "h2": "Practical preparation for both methods",
         "lead": "Most Data Analyst apprentices choose EPA Ready (all seven steps) or Mock Ready (both mocks with written feedback).",
         "cards": prep_cards()},
        {"eyebrow": "Example feedback", "h2": "Feedback mapped to the KSBs",
         "list": ["K5 ✓ Clear example of data cleansing with a real business impact",
                  "S12 ✓ Explained the dashboard design choices well",
                  "B3 → Add a second example of keeping skills current"],
         "lead": "Example from a Data Analyst L4 Mock Assessment Method 2."},
        {"soft": True, "eyebrow": "Independence", "h2": "Independent from your real assessment", "lead": INDEP},
    ],
    [("How long is the Data Analyst L4 EPA?", "On the older-style plan, the project presentation with questions is 40 minutes and the professional discussion is 60 minutes. The assessor can add up to 10%."),
     ("What should I bring to a mock?", "Upload your portfolio, project and any slides in your portal before the session so your assessor can review them in advance."),
     ("When should I start preparing?", "Ideally a few months before your gateway, so there is time for a study plan, revision and both mocks. If your gateway is sooner, we build a shorter plan."),
     ("Can you guarantee a pass?", "No one can, because your EPA is graded by an independent assessor. We make sure you know what is expected, practise both methods and walk in prepared.")],
    related("/" + slug + "/"), service="Data Analyst Level 4 end-point assessment preparation"))

# ---------------- Data Engineer L5
slug = "data-engineer-epa-preparation"
pages.append(page(slug,
    "Data Engineer Level 5 EPA Preparation | Mock Assessments & Revision | EPAReady.AI",
    "Data Engineer L5 end-point assessment preparation: mocks of the 50-minute project presentation and 80-minute professional discussion, plus guidance on the new-style plan for starts from 18 December 2026.",
    "Data Engineer Level 5 EPA preparation", "Data Engineer · Level 5",
    "Rehearse your Data Engineer L5 presentation and professional discussion with an experienced assessor, and get clear feedback on where marks are won and lost.",
    [
        {"eyebrow": "How the assessment works", "h2": "Data Engineer L5 assessment methods",
         "cards": [("Method 1: project presentation with questions", "50 minutes on version 1.0 of the plan."),
                   ("Method 2: professional discussion", "80 minutes, underpinned by your portfolio. The assessor can add up to 10% to either method."),
                   ("New-style plan from 18 December 2026", "Learners starting from 18 December 2026 move to a new-style plan with a required project. Your assessment organisation designs the rest.")]},
        {"soft": True, "eyebrow": "How we help", "h2": "Preparation for the longest discussion in our standards",
         "lead": "The 80-minute professional discussion rewards structured, evidenced answers. Our mocks run to time and feedback is mapped to the KSBs.",
         "cards": prep_cards()},
        {"eyebrow": "Independence", "h2": "Independent from your real assessment", "lead": INDEP},
    ],
    [("How long is the Data Engineer L5 EPA?", "On version 1.0 of the plan, the project presentation with questions is 50 minutes and the professional discussion is 80 minutes. The assessor can add up to 10%."),
     ("What changes for learners starting from 18 December 2026?", "They move to a new-style assessment plan with a required project. Your assessment organisation designs the other methods within rules set by Skills England."),
     ("Can my employer pay for preparation?", "Yes. We invoice employers and training providers directly.")],
    related("/" + slug + "/"), service="Data Engineer Level 5 end-point assessment preparation"))

# ---------------- DST L3
slug = "digital-support-technician-epa-preparation"
pages.append(page(slug,
    "Digital Support Technician Level 3 EPA Preparation | Mocks & Portfolio Checks | EPAReady.AI",
    "Digital Support Technician L3 end-point assessment preparation: mocks of the 45-minute project presentation and 60-minute professional discussion, portfolio checks and revision.",
    "Digital Support Technician L3 EPA preparation", "Digital Support Technician · Level 3",
    "Make sure your portfolio shows every KSB, then practise both assessment methods with live mocks and clear, KSB-mapped feedback.",
    [
        {"eyebrow": "How the assessment works", "h2": "Digital Support Technician L3 assessment methods",
         "cards": [("Method 1: project presentation with questions", "45 minutes on version 1.1 of the plan."),
                   ("Method 2: professional discussion", "60 minutes, underpinned by your portfolio. The assessor can add up to 10% to either method."),
                   ("New-style plan from 29 October 2026", "Learners starting from 29 October 2026 are on a new-style plan with a required professional discussion.")]},
        {"soft": True, "eyebrow": "How we help", "h2": "Preparation from portfolio to discussion",
         "cards": prep_cards()},
        {"eyebrow": "Independence", "h2": "Independent from your real assessment", "lead": INDEP},
    ],
    [("How long is the Digital Support Technician L3 EPA?", "On version 1.1 of the plan, the project presentation with questions is 45 minutes and the professional discussion is 60 minutes. The assessor can add up to 10%."),
     ("I started after 29 October 2026. What is different?", "You are on a new-style assessment plan with a required professional discussion. Your assessment organisation designs the assessment within rules set by Skills England."),
     ("Can you check my portfolio covers every KSB?", "Yes. A consultation reviews your portfolio and gateway date, and your prep guide lists the gaps to close.")],
    related("/" + slug + "/"), service="Digital Support Technician Level 3 end-point assessment preparation"))

# ---------------- Guide
slug = "what-is-end-point-assessment"
pages.append(page(slug,
    "What Is End-Point Assessment (EPA)? A Plain-English Guide for Apprentices | EPAReady.AI",
    "What end-point assessment is, what happens at gateway, how assessment methods work, and what the move to new-style apprenticeship assessments means for apprentices, employers and providers.",
    "What is end-point assessment?", "Guide · Apprenticeship assessment",
    "End-point assessment (EPA), now also called apprenticeship assessment, is the independent assessment that shows you can do the job your apprenticeship standard describes. Here is how it works and how to prepare.",
    [
        {"eyebrow": "The basics", "h2": "End-point assessment in plain English",
         "list": ["It checks the knowledge, skills and behaviours (KSBs) in your apprenticeship standard.",
                  "It is carried out by an independent end-point assessment organisation, not your employer or training provider.",
                  "Before it starts you pass through <b>gateway</b>, where your employer and provider confirm you are ready.",
                  "It is graded by an independent assessor. No one can guarantee a result, but preparation makes a real difference."]},
        {"soft": True, "eyebrow": "Assessment methods", "h2": "Method 1 and Method 2",
         "lead": "On older-style plans, Method 1 is usually a project presentation with questions and Method 2 a professional discussion underpinned by your portfolio. Timings vary by standard, for example 40 and 60 minutes for Data Analyst L4, and the assessor can add up to 10%."},
        {"eyebrow": "What is changing", "h2": "The new-style apprenticeship assessments",
         "list": ["Skills England is moving standards to new-style assessment plans one by one, and the official term is now apprenticeship assessment.",
                  "Your assessment organisation designs the assessment within rules set by Skills England, so methods can differ between organisations.",
                  "You may be assessed during your programme rather than only at the end.",
                  "Some parts may be marked by your training provider.",
                  "Examples: AI and Automation L4 is already on a new-style plan; Digital Support Technician L3 changes for starts from 29 October 2026, and Data Engineer L5 for starts from 18 December 2026."]},
        {"soft": True, "eyebrow": "How to prepare", "h2": "Seven steps to a confident assessment",
         "list": ["Sign up and book a free call.", "Consultation: review your standard, portfolio and gateway date.",
                  "Plan: agree what to revise and which mocks you need.", "Revision on the KSBs you need most.",
                  "Materials: your tailored prep guide and practice questions.", "Mock Assessment Method 1 with feedback.",
                  "Mock Assessment Method 2 with feedback."]},
    ],
    [("Is end-point assessment the same as apprenticeship assessment?", "Yes. Apprenticeship assessment is the new official name as standards move to new-style plans. Many people still say EPA."),
     ("Who carries out my EPA?", "An independent end-point assessment organisation. Training providers may mark some parts on new-style plans."),
     ("What is gateway?", "The point where your employer and training provider confirm you are ready for your assessment and the evidence required is in place."),
     ("When should I start preparing?", "Ideally a few months before gateway, so there is time to plan, revise and practise both methods.")],
    related("/" + slug + "/")))

# ---------------- Providers
slug = "training-providers"
pages.append(page(slug,
    "EPA Support for Training Providers & Bootcamps | Cohort Mocks, Readiness Reviews | EPAReady.AI",
    "Independent apprenticeship assessment support for training providers and bootcamps: gateway readiness reviews, cohort mock assessments, project reviews, second marking and tutor CPD on the new-style plans.",
    "EPA support for training providers and bootcamps", "For training providers and bootcamps",
    "The new apprenticeship assessments put more of the work on providers. We help your learners reach gateway ready and help your tutors get to grips with the revised plans, with no minimum cohort size.",
    [
        {"eyebrow": "Services", "h2": "An extra assessor on your team, when you need one",
         "cards": [("Gateway Readiness Review", "Each learner's portfolio or project reviewed against the standard, with a ready, nearly ready or not yet report and the gaps to close."),
                   ("Cohort mock assessments", "Live 1-to-1 mocks in the format each learner's assessment organisation uses, with KSB-mapped feedback and a cohort summary."),
                   ("Project review and marking support", "Independent project reviews before submission, plus second marking and moderation where your assessment organisation lets you mark."),
                   ("Tutor CPD and standardisation", "Half or full-day online sessions on the new-style plans, grade descriptors and marking accurately."),
                   ("Mock question banks", "Practice questions and scenario prompts written from the published standard, licensed per standard."),
                   ("Assessment Partner", "An agreed number of reviews and mocks each month, priority booking and a named contact.")]},
        {"soft": True, "eyebrow": "How we work", "h2": "Simple to start, clear to report",
         "list": ["No minimum cohort, and pilots welcome.", "Full reporting, or a sessions-only option for 5+ learners.",
                  "Written quote and agreement before anything starts.", "Invoiced to you, with clear reporting for each learner.",
                  "We never prepare learners for an assessment we write or may assess.",
                  "Registered on the UK Register of Learning Providers (UKPRN 10103150)."]},
        {"eyebrow": "Bootcamps", "h2": "Support for bootcamp providers",
         "list": ["Mock technical interviews for learners heading into jobs.", "Independent assessment of final projects.",
                  "Practical AI tools sessions for your cohorts.", "Readiness reviews for learners moving on to an apprenticeship."]},
    ],
    [("Is there a minimum cohort size?", "No. Pilots with a small group are welcome."),
     ("How is pricing agreed?", "You get a provider services brochure and a written quote based on learner numbers and the services you need, confirmed before anything is booked."),
     ("Can you second-mark provider-marked work?", "Yes, where your assessment organisation allows providers to mark, we offer independent second marking and moderation.")],
    related("/" + slug + "/"), service="Apprenticeship assessment support for training providers"))

print("\n".join(pages))
open("tools/pages.txt", "w").write("\n".join(pages))
