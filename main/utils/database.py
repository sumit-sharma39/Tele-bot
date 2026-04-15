import json
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

DB_FILE = os.path.join(os.path.dirname(__file__), '..', 'stats.json')  # ✅ fix — always finds stats.json regardless of where you run the script from


# <------------------ init ------------------>

def init_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({
                "total_users": [],
                "dm_users": [],
                "groups": [],
                "username_cache": {}    # ✅ added — stores username → user_id mapping
            }, f)
    else:
        # ✅ fix — if db exists but doesn't have username_cache, add it
        db = load_db()
        if "username_cache" not in db:
            db["username_cache"] = {}
            save_db(db)


# <------------------ load/save ------------------>

def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)


# <------------------ users ------------------>

def add_user(user_id: int):
    db = load_db()
    if user_id not in db["total_users"]:
        db["total_users"].append(user_id)
        save_db(db)

def add_dm_user(user_id: int):
    db = load_db()
    if user_id not in db["dm_users"]:
        db["dm_users"].append(user_id)
        save_db(db)

def add_group(chat_id: int):
    db = load_db()
    if chat_id not in db["groups"]:
        db["groups"].append(chat_id)
        save_db(db)


# <------------------ username cache ------------------>
# ✅ added — every time a user sends a message we store their
# username → user_id so /ban @username can find them reliably

def cache_user(user_id: int, username: str):
    """store username → user_id mapping"""
    if not username:
        return
    db = load_db()
    # store lowercase without @ for easy lookup
    db["username_cache"][username.lower()] = user_id
    save_db(db)

def get_cached_user_id(username: str):
    """get user_id from username"""
    db = load_db()
    # remove @ if present and lowercase
    username = username.lstrip("@").lower()
    return db["username_cache"].get(username)  # returns None if not found


# <------------------ stats ------------------>

def get_stats():
    db = load_db()
    return {
        "total_users": len(db["total_users"]),
        "dm_users": len(db["dm_users"]),
        "groups": len(db["groups"])
    }