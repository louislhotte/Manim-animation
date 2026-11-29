"""The words of the film's map: everyday words, chosen by family.

The families are only used to *pick* the words (and to check the map afterwards);
the vectors come from GloVe, which was never told about them. ``generate_assets.py``
looks every word up in GloVe 6B (lower-case tokens) and fails on a missing one.
"""

from __future__ import annotations

_FAMILIES = {
    "animals": "dog cat horse cow pig sheep goat rabbit mouse rat lion tiger bear wolf fox deer elephant "
    "monkey giraffe zebra camel donkey duck goose eagle hawk owl parrot pigeon sparrow snake lizard frog "
    "turtle crocodile shark whale dolphin salmon trout bee ant spider butterfly mosquito squirrel kangaroo "
    "leopard gorilla panda penguin buffalo hamster puppy kitten",
    "countries": "france germany italy spain portugal england ireland scotland netherlands belgium "
    "switzerland austria sweden norway denmark finland poland russia ukraine greece turkey egypt morocco "
    "nigeria kenya ethiopia india pakistan china japan korea vietnam thailand indonesia australia canada "
    "mexico brazil argentina chile peru colombia cuba iran iraq israel syria hungary romania bulgaria",
    "cities": "paris rome berlin madrid lisbon moscow beijing tokyo athens warsaw cairo stockholm london "
    "vienna dublin amsterdam brussels prague budapest oslo helsinki copenhagen istanbul ankara bangkok "
    "jakarta sydney canberra toronto ottawa chicago boston miami seattle houston shanghai mumbai "
    "edinburgh glasgow bern zurich kiev rabat abuja nairobi islamabad hanoi brasilia santiago lima "
    "bogota havana tehran baghdad damascus bucharest sofia",
    "food": "bread butter cheese milk egg rice pasta noodles soup salad sandwich pizza burger steak chicken "
    "bacon sausage ham fish potato tomato onion garlic carrot cabbage lettuce spinach pepper salt sugar "
    "honey chocolate cake pie cookie candy apple banana orange lemon grape strawberry cherry peach pear "
    "melon coffee tea juice wine beer sauce flour yogurt cream",
    "body": "head face eye ear nose mouth lip tooth tongue neck shoulder arm elbow wrist hand finger thumb "
    "chest back stomach hip leg knee ankle foot toe skin bone muscle heart lung liver kidney brain blood "
    "hair beard forehead cheek chin throat spine",
    "jobs": "doctor nurse teacher lawyer engineer architect scientist professor journalist writer editor "
    "painter sculptor musician singer actor actress dancer chef waiter farmer fisherman carpenter plumber "
    "electrician mechanic driver pilot sailor soldier policeman firefighter judge banker accountant clerk "
    "secretary manager director programmer designer photographer surgeon dentist pharmacist librarian",
    "music": "piano guitar violin cello flute trumpet saxophone clarinet drum harp organ bass banjo "
    "trombone accordion orchestra symphony concerto sonata opera melody rhythm harmony chord jazz blues "
    "rock pop choir",
    "sports": "football soccer basketball baseball tennis golf hockey rugby cricket volleyball boxing "
    "wrestling swimming cycling skiing skating running marathon gymnastics athletics rowing sailing "
    "surfing badminton judo karate fencing archery polo",
    "numbers": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion",
    "calendar": "monday tuesday wednesday thursday friday saturday sunday january february march april "
    "may june july august september october november december morning afternoon evening night yesterday "
    "today tomorrow week month year",
    "royalty": "king queen prince princess monarch emperor empress duke duchess throne crown kingdom "
    "palace royal reign heir knight lord lady baron",
    "family": "man woman boy girl father mother son daughter brother sister uncle aunt nephew niece "
    "husband wife grandfather grandmother cousin parent child baby",
    "computing": "computer software hardware internet website server database network laptop keyboard "
    "screen processor memory algorithm program code data file password email browser download upload "
    "digital online wireless mobile phone smartphone tablet robot",
    "nature": "mountain hill valley river lake ocean sea beach island forest jungle desert volcano cave "
    "waterfall glacier meadow rain snow wind storm thunder lightning cloud fog sun moon star sky tree "
    "flower grass leaf",
    "feelings": "happy sad angry afraid proud ashamed jealous lonely excited bored nervous calm tired "
    "hungry curious grateful hopeful anxious joy sorrow fear anger love hate pride shame envy grief "
    "delight despair",
    "vehicles": "car bus truck train tram bicycle motorcycle scooter taxi van airplane helicopter jet "
    "rocket ship boat ferry yacht canoe submarine tractor ambulance wagon subway",
    "clothes": "shirt pants jeans skirt dress jacket coat sweater suit tie scarf hat cap gloves socks "
    "shoes boots sandals belt pocket button collar sleeve uniform",
    "money": "money cash bank loan debt credit tax price cost profit loss investment stock bond market "
    "trade budget salary wage income payment currency dollar euro inflation",
    "science": "physics chemistry biology mathematics astronomy geology atom molecule electron proton "
    "neutron gravity energy particle quantum cell gene protein bacteria virus enzyme equation theorem "
    "geometry algebra calculus experiment laboratory hypothesis theory",
    "buildings": "house apartment cottage castle church cathedral temple mosque tower bridge tunnel "
    "factory warehouse hospital school library museum theatre stadium hotel restaurant garage barn",
    "materials": "gold silver copper iron steel aluminum bronze wood stone marble concrete glass plastic "
    "rubber leather cotton wool silk paper clay sand brick",
    "war": "war battle army navy troops soldier general colonel captain weapon rifle pistol cannon bomb "
    "missile tank invasion siege retreat victory defeat enemy ally treaty",
    "colors": "red blue green yellow orange purple pink brown black white gray violet turquoise crimson "
    "beige",
}

FAMILIES = {name: words.split() for name, words in _FAMILIES.items()}


def all_words():
    """Every word once, with the family it was first listed in."""
    seen, out = set(), []
    for name, words in FAMILIES.items():
        for w in words:
            if w not in seen:
                seen.add(w)
                out.append((w, name))
    return out


# The pairs of scene 2. The first two define the view; the others are only placed in it.
VIEW_PAIRS = [("man", "woman"), ("king", "queen")]
MORE_PAIRS = [
    ("prince", "princess"),
    ("uncle", "aunt"),
    ("brother", "sister"),
    ("father", "mother"),
    ("actor", "actress"),
    ("boy", "girl"),
]
# Scene 2, second direction. Every country of the map whose capital is one word, so
# that the test does not rest on a hand-picked few. Left out, and why: ethiopia,
# mexico, argentina, india (the capital's name is two words: addis ababa, mexico city,
# buenos aires, new delhi), korea (two countries), israel (the status of jerusalem
# is disputed). France is the pair the step is taken from.
CAPITAL_OF = {
    "france": "paris", "germany": "berlin", "italy": "rome", "spain": "madrid",
    "portugal": "lisbon", "england": "london", "ireland": "dublin", "scotland": "edinburgh",
    "netherlands": "amsterdam", "belgium": "brussels", "switzerland": "bern", "austria": "vienna",
    "sweden": "stockholm", "norway": "oslo", "denmark": "copenhagen", "finland": "helsinki",
    "poland": "warsaw", "russia": "moscow", "ukraine": "kiev", "greece": "athens",
    "turkey": "ankara", "egypt": "cairo", "morocco": "rabat", "nigeria": "abuja",
    "kenya": "nairobi", "pakistan": "islamabad", "china": "beijing", "japan": "tokyo",
    "vietnam": "hanoi", "thailand": "bangkok", "indonesia": "jakarta", "australia": "canberra",
    "canada": "ottawa", "brazil": "brasilia", "chile": "santiago", "peru": "lima",
    "colombia": "bogota", "cuba": "havana", "iran": "tehran", "iraq": "baghdad",
    "syria": "damascus", "hungary": "budapest", "romania": "bucharest", "bulgaria": "sofia",
}  # fmt: skip
NOT_TESTED = ("ethiopia", "mexico", "argentina", "india", "korea", "israel")
assert set(CAPITAL_OF) | set(NOT_TESTED) == set(FAMILIES["countries"])
assert set(CAPITAL_OF.values()) <= set(FAMILIES["cities"])
