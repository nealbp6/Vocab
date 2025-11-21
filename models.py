# models.py
class Card:
    def __init__(self, word, translation):
        self.word = word
        self.translation = translation


class VocabSet:
    def __init__(self, id=None, title="Untitled", words=None, translations=None, created_at=None):
        self.id = id
        self.title = title
        self.words = words or []
        self.translations = translations or []
        self.created_at = created_at
