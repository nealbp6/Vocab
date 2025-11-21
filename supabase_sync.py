# supabase.py
import json

def upload_to_supabase(supabase, sets, save_local, feedback_callback):
    try:
        for s in sets:
            data = {
                "title": s.title,
                "words": json.dumps(s.words),
                "translations": json.dumps(s.translations),
            }

            if s.id:
                supabase.table("vocab_sets").update(data).eq("id", s.id).execute()
            else:
                res = supabase.table("vocab_sets").insert(data).execute()
                if res.data:
                    s.id = res.data[0]["id"]
                    s.created_at = res.data[0].get("created_at")

        save_local(sets)
        feedback_callback("✅ All local data uploaded to Supabase.")

    except Exception as e:
        feedback_callback(f"❌ Upload failed: {e}")
        print(f"Upload error: {e}")



def download_from_supabase(supabase, VocabSet, save_local, feedback_callback):
    try:
        res = supabase.table("vocab_sets").select("*").execute()
        data = res.data or []
        new_sets = []
        for r in data:
            words = json.loads(r.get("words") or "[]")
            translations = json.loads(r.get("translations") or "[]")
            new_sets.append(VocabSet(
                id=r.get("id"),
                title=r.get("title", "Untitled"),
                words=words,
                translations=translations,
                created_at=r.get("created_at")
            ))
        save_local(new_sets)
        feedback_callback("⬇ Download complete. Local sets replaced.")
        return new_sets
    except Exception as e:
        feedback_callback(f"❌ Download failed: {e}")
        print(f"Download error: {e}")
        return []
