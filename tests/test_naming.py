import pytest

from flaskforge.naming import class_name_for, singularize, title_for


@pytest.mark.parametrize(
    "plural, singular",
    [
        # regular
        ("products", "product"), ("users", "user"), ("orders", "order"),
        ("settings", "setting"), ("photos", "photo"), ("videos", "video"),
        # -ies
        ("categories", "category"), ("stories", "story"), ("queries", "query"),
        ("movies", "movie"), ("cookies", "cookie"), ("ties", "tie"), ("calories", "calorie"),
        # -es: sibilants
        ("addresses", "address"), ("classes", "class"), ("processes", "process"),
        ("batches", "batch"), ("dishes", "dish"), ("boxes", "box"), ("taxes", "tax"),
        ("indexes", "index"), ("quizzes", "quiz"), ("buzzes", "buzz"),
        # -ches that keep the "e"
        ("caches", "cache"), ("headaches", "headache"), ("niches", "niche"),
        # -ses
        ("buses", "bus"), ("statuses", "status"), ("bonuses", "bonus"), ("aliases", "alias"),
        ("lenses", "lens"), ("cases", "case"), ("databases", "database"),
        ("responses", "response"), ("licenses", "license"), ("houses", "house"),
        # -oes
        ("heroes", "hero"), ("potatoes", "potato"), ("shoes", "shoe"), ("toes", "toe"),
        # -ves
        ("archives", "archive"), ("drives", "drive"), ("leaves", "leaf"), ("knives", "knife"),
        ("wolves", "wolf"), ("shelves", "shelf"),
        # words that look like plurals but are not (or end in -us / -is as plurals)
        ("menus", "menu"), ("wikis", "wiki"), ("emojis", "emoji"), ("taxis", "taxi"),
        # irregular
        ("people", "person"), ("children", "child"), ("men", "man"), ("women", "woman"),
        ("feet", "foot"), ("teeth", "tooth"), ("mice", "mouse"), ("criteria", "criterion"),
        ("indices", "index"), ("analyses", "analysis"), ("bases", "basis"),
        ("crises", "crisis"), ("diagnoses", "diagnosis"),
    ],
)
def test_singularize_plurals(plural, singular):
    assert singularize(plural) == singular


@pytest.mark.parametrize(
    "word",
    [
        # already singular
        "product", "user", "category", "address", "class", "status", "bonus", "campus",
        "analysis", "basis", "crisis", "person", "child", "index", "box", "mouse",
        # uncountable / same in both forms
        "news", "series", "species", "sheep", "fish", "data", "media", "metadata",
        "analytics", "statistics", "physics", "economics", "bias", "canvas", "tennis",
    ],
)
def test_singularize_is_idempotent_on_singular_and_uncountable(word):
    assert singularize(word) == word


def test_singularize_edge_cases():
    assert singularize("") == ""
    assert singularize("s") == "s"
    assert singularize("Products") == "product"  # case-insensitive input, lowercase output
    assert singularize(singularize("categories")) == "category"


@pytest.mark.parametrize(
    "app, cls",
    [
        ("products", "Product"), ("blog", "Blog"), ("blog_posts", "BlogPost"),
        ("order_items", "OrderItem"), ("user_profiles", "UserProfile"),
        ("team_people", "TeamPerson"), ("news", "News"), ("categories", "Category"),
        ("blog_categories", "BlogCategory"),
    ],
)
def test_class_name_for_singularizes_only_last_word(app, cls):
    assert class_name_for(app) == cls


def test_title_stays_plural():
    assert title_for("products") == "Products"
    assert title_for("blog_posts") == "Blog Posts"
