# storage.py
import json
from models import VocabSet

LOCAL_FILE = "vocab_sets.json"


def save_local(sets):
    try:
        vocab_data = []
        for vocab_set in sets:
            vocab_dict = {
                "id": vocab_set.id,
                "title": vocab_set.title,
                "words": vocab_set.words,
                "translations": vocab_set.translations,
                "created_at": vocab_set.created_at,
            }
            vocab_data.append(vocab_dict)

        with open(LOCAL_FILE, "w", encoding="utf-8") as file:
            json.dump(vocab_data, file, ensure_ascii=False, indent=2)

    except Exception as e:
        print(f"Error saving local data: {e}")



def load_local():
    try:
        with open(LOCAL_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            data = json.loads(content)

        sets = []
        for s in data:
            sets.append(VocabSet(
                id=s.get("id"),
                title=s.get("title", "Untitled"),
                words=s.get("words", []),
                translations=s.get("translations", []),
                created_at=s.get("created_at")
            ))
        return sets
    except FileNotFoundError:
        return []
