import random

WORD_BANK = [
    {"word": "ANIMAL", "hint": "Living creature"},
    {"word": "PYTHON", "hint": "Programming language"},
    {"word": "COFFEE", "hint": "Morning drink"},
    {"word": "LAPTOP", "hint": "Portable computer"},
    {"word": "GUITAR", "hint": "Musical instrument"},
    {"word": "CAMERA", "hint": "Takes photos"},
    {"word": "FLOWER", "hint": "Garden plant"},
    {"word": "ROCKET", "hint": "Space vehicle"},
    {"word": "PLANET", "hint": "Celestial body"},
    {"word": "CASTLE", "hint": "Medieval fortress"},
    {"word": "DRAGON", "hint": "Mythical creature"},
    {"word": "FOREST", "hint": "Many trees"},
    {"word": "BRIDGE", "hint": "Crosses water"},
    {"word": "WIZARD", "hint": "Magic user"},
    {"word": "PIRATE", "hint": "Sea robber"},
    {"word": "DESERT", "hint": "Sandy land"},
    {"word": "JUNGLE", "hint": "Tropical forest"},
    {"word": "ISLAND", "hint": "Land in water"},
    {"word": "MUSEUM", "hint": "Art collection"},
    {"word": "PUZZLE", "hint": "Brain teaser"},
    {"word": "GARDEN", "hint": "Plant area"},
    {"word": "MARKET", "hint": "Shopping place"},
    {"word": "School", "hint": "Learning place"},
    {"word": "CHURCH", "hint": "Worship building"},
    {"word": "TEMPLE", "hint": "Sacred place"},
]

def get_random_word(used_words=None):
    if used_words is None:
        used_words = []
    
    available = [w for w in WORD_BANK if w["word"] not in used_words]
    
    if not available:
        available = WORD_BANK
    
    return random.choice(available)

def scramble_word(word):
    letters = list(word)
    for _ in range(50):
        random.shuffle(letters)
        scrambled = ''.join(letters)
        if scrambled != word:
            return scrambled
    return ''.join(letters)