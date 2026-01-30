import os
import random

DOCS_DIR = "docs"
N_DOCS = 700

os.makedirs(DOCS_DIR, exist_ok=True)

topics = {
    "ai": ["model", "training", "token", "embedding", "inference", "prompt", "transformer", "attention"],
    "sports": ["team", "game", "score", "season", "coach", "player", "league", "tournament"],
    "health": ["diet", "exercise", "sleep", "doctor", "therapy", "stress", "wellness", "nutrition"],
    "tech": ["python", "java", "server", "database", "api", "cloud", "docker", "linux"],
    "music": ["song", "album", "guitar", "melody", "rhythm", "concert", "studio", "composer"],
}

def make_doc(i):
    t = random.choice(list(topics.keys()))
    words = []

    for _ in range(160):
        bucket = random.choice(list(topics.keys()))
        words.append(random.choice(topics[bucket]))

    unique_tag = "uniquetag" + format(i, "04d")

    text = unique_tag + "\n"
    text += "topic: " + t + "\n"
    text += " ".join(words) + "\n"

    return t, text

for i in range(1, N_DOCS + 1):
    topic, text = make_doc(i)

    out_path = os.path.join(DOCS_DIR, "doc_" + format(i, "04d") + ".txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)

print("Generated", N_DOCS, "docs in ./" + DOCS_DIR)
