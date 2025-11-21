# main.py
import os
from dotenv import load_dotenv
from ui import VocabApp

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if __name__ == "__main__":
    app = VocabApp(SUPABASE_URL, SUPABASE_KEY)
    app.mainloop()
