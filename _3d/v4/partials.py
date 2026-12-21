# Header, footer and head tags for design v4. {P} = relative prefix to the site root.

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&amp;family=Manrope:wght@400;500;600;700&amp;display=swap" rel="stylesheet">')

ASSETS = ('<link rel="stylesheet" href="{P}assets/v4/v4.css">\n'
          '<script src="{P}assets/v4/v4.js" data-base="{P}" defer></script>')

NAV = [('medical-weight-loss/', 'Weight loss'), ('injury-recovery/', 'Recovery'), ('performance/', 'Performance'),
       ('memberships-pricing/', 'Memberships'), ('peptide-library/', 'Peptides'), ('learn/', 'Learn'),
       ('locations/', 'Locations'), ('about/', 'About')]
DRAWER = NAV + [('hormone-support/', 'Hormone support'), ('first-responders/', 'First responders'),
                ('eligibility-quiz/', 'Find your program'), ('partners/', 'For clinics'),
                ('patient-tools/dosing-calculator/', 'Dosing calculator'), ('faq/', 'FAQ')]

def header(P, current=''):
    nav = ''.join('<a href="{P}{h}"{c}>{t}</a>'.format(P=P, h=h, t=t, c=' aria-current="page"' if current and h.startswith(current) else '') for h, t in NAV)
    drawer = ''.join('<a href="{P}{h}">{t}</a>'.format(P=P, h=h, t=t) for h, t in DRAWER)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hd">
<div class="hd-in">
<a class="brand" href="{P}" aria-label="Luxury Medical Group home"><img src="{P}assets/lmg-mark.png" alt="" width="46" height="40"><span>Luxury<br>Medical Group</span></a>
<nav class="nav" aria-label="Main">{nav}</nav>
<div class="hd-cta"><a class="btn btn-gold" href="{P}booking.html">Book free consultation</a><button class="menu" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg></button></div>
</div>
</header>
<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu"><button class="menu drawer-x" type="button" aria-label="Close menu"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>{drawer}<a class="btn btn-gold" href="{P}booking.html">Book free consultation</a></div>'''

def footer(P):
    care = [('eligibility-quiz/', 'Find your program (2-minute quiz)'), ('medical-weight-loss/', 'Medical weight management'),
            ('peptide-library/', 'Peptide therapy and knowledge'), ('hormone-support/', 'Hormone support'), ('injury-recovery/', 'Injury recovery'),
            ('performance/', 'Performance optimization'), ('memberships-pricing/', 'Memberships and pricing'), ('membership-experience/', 'A day in your membership')]
    locs = [('locations/denver/', 'Denver'), ('locations/colorado-springs/', 'Colorado Springs'), ('locations/fort-collins/', 'Fort Collins'),
            ('locations/aspen/', 'Aspen'), ('locations/vail/', 'Vail'), ('locations/castle-rock/', 'Castle Rock'), ('locations/lone-tree/', 'Lone Tree'),
            ('locations/parker/', 'Parker'), ('locations/', 'All 50 states'), ('locations/', 'International, where legally permitted')]
    comp = [('about/', 'About and our physician'), ('first-responders/', 'First responder program'), ('partners/', 'Partner with us (clinics and businesses)'),
            ('learn/', 'Learning center'), ('glp-1-strength-guide/', 'Free GLP-1 strength guide'), ('faq/', 'FAQ'),
            ('patient-tools/dosing-calculator/', 'Dosing calculator'), ('safety-and-eligibility/', 'Safety and eligibility'),
            ('editorial-policy/', 'Editorial policy'), ('privacy-policy/', 'Privacy policy'), ('about/', 'Privacy and HIPAA notice')]
    li = lambda xs: ''.join(f'<li><a href="{P}{h}">{t}</a></li>' for h, t in xs)
    return f'''<footer class="ft">
<div class="wrap">
<div class="ft-grid">
<div style="display:flex;flex-direction:column;gap:16px;max-width:360px">
<img src="{P}assets/lmg-logo-full.png" alt="Luxury Medical Group" width="180" height="90" loading="lazy" style="width:170px;height:auto">
<p class="mut">Luxury Medical Group team-guided concierge wellness. Based in Denver, Colorado. Serving patients by telehealth nationwide.</p>
<p><a href="tel:+17206158162">(720) 615-8162</a><br><a href="mailto:lmg@luxurymedicalgroup.com">lmg@luxurymedicalgroup.com</a></p>
<p><a class="link" href="https://share.google/5YFbiOOjetCxjzvZS" rel="noopener">Google reviews</a></p>
</div>
<div><h4>Care</h4><ul>{li(care)}</ul></div>
<div><h4>Locations</h4><ul>{li(locs)}</ul></div>
<div><h4>Company</h4><ul>{li(comp)}</ul></div>
</div>
<div class="ft-legal"><span>© 2026 Luxury Medical Group LLC. Treatment requires medical evaluation and provider approval. Results vary. Not for emergencies: call 911.</span><span>We do not bill insurance.</span></div>
</div>
</footer>
<nav class="mbar4" aria-label="Quick actions"><a href="{P}eligibility-quiz/">Take the quiz</a><a class="g" href="{P}booking.html">Free consultation</a></nav>'''
