"""Crop-specific scouting cues for farm planning. No treatment advice."""
import math

GUIDES = {
    'Tomato': ('Early blight', 'Check older leaves for brown spots with target-like rings.', 'https://extension.colostate.edu/resource/tomato-early-blight/'),
    'Onion': ('Purple blotch', 'Look for elongated purple or brown patches on leaves.', 'https://ipm.ucanr.edu/home-and-landscape/purple-blotch/'),
    'Groundnut': ('Early leaf spot', 'Look for round brown spots with yellow edges.', 'https://extension.okstate.edu/fact-sheets/print-publications/epp-entomology-and-plant-pathologhy/foliar-diseases-of-peanut-epp-7655.pdf'),
    'Maize': ('Northern corn leaf blight', 'Look for long, cigar-shaped tan or grey lesions on the leaves.', 'https://www.udel.edu/academics/colleges/canr/cooperative-extension/fact-sheets/northern-corn-leaf-blight/'),
}


def outlook(crop, days, spots=False):
    if crop not in GUIDES:
        raise ValueError('Unknown crop')
    disease, signs, url = GUIDES[crop]
    checks = []
    for row in days:
        h, r = row.get('humidity'), row.get('rain')
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in (h, r)):
            continue
        if not (0 <= h <= 100 and 0 <= r <= 500):
            continue
        checks.append(dict(date=row.get('date', 'Scenario'), humidity=h, rain=r,
                           watch=h >= 80 and r > 0))
    count = sum(x['watch'] for x in checks)
    if spots:
        action = 'Inspect today. You reported leaf spots.'
    elif not checks:
        action = 'Weather unavailable. Inspect the field directly.'
    elif count:
        action = 'Prioritize inspection on flagged days.'
    else:
        action = 'No weather flag. Continue routine checks.'
    return dict(crop=crop, disease=disease, signs=signs, url=url, action=action,
                checks=checks, count=count)
