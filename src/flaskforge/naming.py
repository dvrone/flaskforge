"""Naming helpers for generated code.

Apps are named in the plural (``products``, ``blog_posts``) while Python classes are
singular (``Product``, ``BlogPost``). The singularizer is a small rule-based English
implementation with an irregular-word table, so flaskforge needs no extra dependency.
Only the last ``snake_case`` word is singularized: ``order_items`` -> ``OrderItem``.
"""

from __future__ import annotations

# Plural -> singular, checked first (exact match on the whole word).
IRREGULAR = {
    "people": "person",
    "men": "man",
    "women": "woman",
    "children": "child",
    "feet": "foot",
    "teeth": "tooth",
    "mice": "mouse",
    "geese": "goose",
    "oxen": "ox",
    "criteria": "criterion",
    "phenomena": "phenomenon",
    "indices": "index",
    "matrices": "matrix",
    "vertices": "vertex",
    "appendices": "appendix",
    "analyses": "analysis",
    "bases": "basis",
    "theses": "thesis",
    "crises": "crisis",
    "diagnoses": "diagnosis",
    "hypotheses": "hypothesis",
    "axes": "axis",
    "leaves": "leaf",
    "wolves": "wolf",
    "knives": "knife",
    "lives": "life",
    "wives": "wife",
    "shelves": "shelf",
    "halves": "half",
    "calves": "calf",
    "thieves": "thief",
    "loaves": "loaf",
    "selves": "self",
    "quizzes": "quiz",
}

# Same form in singular and plural (or not safely singularizable).
UNCHANGED = {
    "news", "series", "species", "sheep", "fish", "deer", "moose", "aircraft",
    "data", "media", "metadata", "info", "information", "equipment", "software",
    "hardware", "feedback", "money", "analytics", "physics", "mathematics",
    "economics", "politics", "statistics", "ethics", "athletics", "linguistics",
    "means", "lens", "headquarters", "scissors", "pants", "jeans", "chaos",
    "cosmos", "kudos", "bias", "atlas", "canvas", "gas", "plus", "alias",
    "status", "bonus", "campus", "virus", "focus", "census", "corpus", "genus",
    "bus", "lotus", "sinus", "apparatus", "radius", "cactus", "chorus", "iris",
    "nexus", "stimulus", "syllabus", "fungus", "thesaurus", "octopus", "platypus",
    "prospectus", "consensus", "nucleus", "terminus", "mucus", "surplus",
    "tennis", "pelvis", "metropolis", "debris", "chassis",
}

# Singular words that end in "s" and form their plural with "-es" (buses, statuses).
_S_SINGULARS = {
    "bus", "status", "bonus", "campus", "virus", "focus", "census", "corpus",
    "genus", "lotus", "sinus", "alias", "atlas", "canvas", "gas", "plus", "bias",
    "apparatus", "radius", "cactus", "chorus", "iris", "lens",
}

# "-ches" words whose singular is "-che" (caches -> cache), not "-ch" (batches -> batch).
_CHE_SINGULARS = {
    "cache", "niche", "headache", "moustache", "mustache", "avalanche", "quiche",
    "psyche", "creche", "brioche", "apache", "attache",
}

# "-ies" words whose singular is "-ie" (movies -> movie), not "-y".
_IE_SINGULARS = {
    "movie", "cookie", "zombie", "pie", "tie", "selfie", "brownie", "rookie",
    "hoodie", "genie", "lie", "die", "calorie", "smoothie", "birdie", "prairie",
}

# "-oes" words whose singular is "-oe" (shoes -> shoe), not "-o" (heroes -> hero).
_OE_SINGULARS = {"shoe", "toe", "canoe", "oboe", "foe", "hoe", "doe", "horseshoe"}


def singularize(word: str) -> str:
    """Return the singular form of a lowercase English noun.

    Already-singular words are returned unchanged (``product`` -> ``product``).
    """
    w = word.lower()
    if len(w) < 2 or w in UNCHANGED:
        return w
    if w in IRREGULAR:
        return IRREGULAR[w]

    if w.endswith("ies") and len(w) > 4:
        stem = w[:-1]  # movies -> movie
        return stem if stem in _IE_SINGULARS else w[:-3] + "y"  # categories -> category
    if w.endswith("ies"):  # "ties", "pies", "lies": too short to be "-y" words
        return w[:-1]
    if w.endswith("sses"):  # addresses -> address, classes -> class
        return w[:-2]
    if w.endswith("ses"):
        with_s = w[:-2]  # buses -> bus, statuses -> status
        return with_s if with_s in _S_SINGULARS else w[:-1]  # cases -> case, databases -> database
    if w.endswith("ches"):
        stem = w[:-1]  # caches -> cache
        return stem if stem in _CHE_SINGULARS else w[:-2]  # batches -> batch
    if w.endswith(("shes", "xes")):  # dishes -> dish, boxes -> box
        return w[:-2]
    if w.endswith("zzes"):  # buzzes -> buzz
        return w[:-2]
    if w.endswith("oes"):
        stem = w[:-1]  # shoes -> shoe
        return stem if stem in _OE_SINGULARS else w[:-2]  # heroes -> hero
    if w.endswith("ves"):  # archives -> archive, drives -> drive
        return w[:-1]
    if w.endswith(("ss", "sis")):  # already singular: class, analysis, basis
        return w
    if w.endswith("s"):
        return w[:-1]
    return w


def class_name_for(app_name: str) -> str:
    """``blog_posts`` -> ``BlogPost``; only the last word is singularized."""
    parts = app_name.split("_")
    parts[-1] = singularize(parts[-1])
    return "".join(p.capitalize() for p in parts if p)


def title_for(app_name: str) -> str:
    """Human-friendly plural heading: ``blog_posts`` -> ``Blog Posts``."""
    return app_name.replace("_", " ").title()
