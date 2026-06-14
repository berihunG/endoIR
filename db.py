
from pathlib import Path
import sqlite3
import hashlib
import pandas as pd

DB_PATH = Path("data/endoir.db")

LANGUAGES = [
    "Afar",
    "Afaan Oromo",
    "Amharic",
    "Guragegna",
    "Soomaaligna",
    "Tigrigna",
    "Wolaytgna",
]

DOCUMENT_COLUMNS = ["id", "title", "language", "category", "source", "content"]
USER_COLUMNS = ["userID", "name", "username", "email", "password_hash", "role"]
FILE_COLUMNS = ["fileID", "filename", "file_type", "language", "category", "source", "description", "path"]
ROLES = ["End User", "Content Provider", "Admin"]


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def initialize_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        userID TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        title TEXT,
        language TEXT,
        category TEXT,
        source TEXT,
        content TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS files (
        fileID TEXT PRIMARY KEY,
        filename TEXT,
        file_type TEXT,
        language TEXT,
        category TEXT,
        source TEXT,
        description TEXT,
        path TEXT
    )
    """)

    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        defaults = [
            ("USR00001", "System Administrator", "admin", "admin@endoir.local", hash_password("admin123"), "Admin"),
            ("USR00002", "Content Provider", "provider", "provider@endoir.local", hash_password("provider123"), "Content Provider"),
            ("USR00003", "End User", "enduser", "enduser@endoir.local", hash_password("end123"), "End User"),
        ]
        cur.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)", defaults)

    cur.execute("SELECT COUNT(*) FROM documents")
    if cur.fetchone()[0] == 0:
        demo_docs = [
            ("DOC00001", "የጤና መረጃ", "Amharic", "Health", "Demo Dataset", "ጤና ለሰው ሕይወት በጣም አስፈላጊ ነው። የተሻለ ምግብ፣ ንጽህና እና የሕክምና አገልግሎት ጤናን ያበረታታሉ።"),
            ("DOC00002", "የትምህርት ሚና", "Amharic", "Education", "Demo Dataset", "ትምህርት የማህበረሰብ እድገት መሠረት ነው። ተማሪዎች በመረጃ ፍለጋ ስርዓት በፍጥነት ዕውቀት ሊያገኙ ይችላሉ።"),
            ("DOC00003", "ቡና እና ኢትዮጵያ", "Amharic", "Culture", "Demo Dataset", "ኢትዮጵያ በቡና ምርት፣ ቡና ባህል እና ቡና ወጪ ንግድ በዓለም የታወቀች ናት።"),
            ("DOC00004", "Qafar Qaafiyat Macluumaati", "Afar", "Health", "Demo Dataset", "Qaafiyat ummatta fayda le gexsit kinni. Namma meqe qaafiyat geytam takkeh innah fayo, nadaafa kee meqe quusi faxximta."),
        ]
        cur.executemany("INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?)", demo_docs)

    conn.commit()
    conn.close()


def load_users():
    initialize_database()
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM users", conn)
    conn.close()
    for c in USER_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    return df[USER_COLUMNS].fillna("")


def save_users(df):
    initialize_database()
    conn = get_connection()
    df[USER_COLUMNS].to_sql("users", conn, if_exists="replace", index=False)
    conn.close()


def generate_user_id(df=None):
    df = load_users() if df is None else df
    max_num = 0
    for user_id in df.get("userID", []):
        text = str(user_id)
        if text.startswith("USR"):
            try:
                max_num = max(max_num, int(text.replace("USR", "")))
            except ValueError:
                pass
    return f"USR{max_num + 1:05d}"


def register_user(name, username, email, password, role):
    df = load_users()
    username = username.strip().lower()
    email = email.strip().lower()

    if not name.strip():
        return False, "Name is required."
    if not username:
        return False, "Username is required."
    if not email:
        return False, "Email is required."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    if role not in ROLES:
        return False, "Invalid role selected."
    if username in df["username"].str.lower().values:
        return False, "Username already exists."
    if email in df["email"].str.lower().values:
        return False, "Email already exists."

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
        (generate_user_id(df), name.strip(), username, email, hash_password(password), role),
    )
    conn.commit()
    conn.close()
    return True, f"Account created successfully for {role}."


def authenticate_user(identifier, password):
    initialize_database()
    identifier = identifier.strip().lower()
    password_hash = hash_password(password)
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM users WHERE (lower(username)=? OR lower(email)=?) AND password_hash=?",
        (identifier, identifier, password_hash),
    )
    row = cur.fetchone()
    conn.close()
    if row is None:
        return None
    return {
        "userID": row["userID"],
        "name": row["name"],
        "username": row["username"],
        "email": row["email"],
        "role": row["role"],
    }


def delete_user(user_id):
    initialize_database()
    if user_id == "USR00001":
        return False, "Default admin account cannot be deleted."
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE userID=?", (user_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted == 0:
        return False, "User not found."
    return True, "User deleted successfully."


def load_documents():
    initialize_database()
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM documents", conn)
    conn.close()
    for c in DOCUMENT_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    return df[DOCUMENT_COLUMNS].fillna("")


def save_documents(df):
    initialize_database()
    conn = get_connection()
    df[DOCUMENT_COLUMNS].to_sql("documents", conn, if_exists="replace", index=False)
    conn.close()


def generate_next_doc_id(df=None):
    df = load_documents() if df is None else df
    max_num = 0
    for doc_id in df.get("id", []):
        text = str(doc_id)
        if text.startswith("DOC"):
            try:
                max_num = max(max_num, int(text.replace("DOC", "")))
            except ValueError:
                pass
    return f"DOC{max_num + 1:05d}"


def add_single_document(title, language, category, source, content):
    new_id = generate_next_doc_id()
    initialize_database()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?)",
        (new_id, title, language, category, source, content),
    )
    conn.commit()
    conn.close()
    return new_id


def add_uploaded_txt_files(uploaded_files, language, category, source):
    ids = []
    for f in uploaded_files:
        raw = f.read()
        try:
            content = raw.decode("utf-8")
        except UnicodeDecodeError:
            content = raw.decode("latin-1", errors="ignore")
        ids.append(add_single_document(Path(f.name).stem, language, category, source, content))
    return len(ids), ids


def add_excel_documents(uploaded_excel, language, category, source):
    df = pd.read_excel(uploaded_excel)
    ids = []
    for _, row in df.iterrows():
        title = str(row.get("title", row.get("Title", f"Excel Document {len(ids)+1}")))
        row_language = str(row.get("language", row.get("Language", language))) or language
        row_category = str(row.get("category", row.get("Category", category))) or category
        content = str(row.get("content", row.get("Content", " ".join([str(x) for x in row.values if pd.notna(x)]))))
        ids.append(add_single_document(title, row_language, row_category, source, content))
    return len(ids), ids


def import_txt_from_directory(directory_path, language, category, source, recursive=True):
    path = Path(directory_path)
    ids, errors = [], []
    if not path.exists() or not path.is_dir():
        return 0, ids, [f"Directory not found: {directory_path}"]
    files = path.rglob("*.txt") if recursive else path.glob("*.txt")
    for fp in files:
        try:
            content = fp.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = fp.read_text(encoding="latin-1", errors="ignore")
        except Exception as e:
            errors.append(f"{fp.name}: {e}")
            continue
        ids.append(add_single_document(fp.stem, language, category, source, content))
    return len(ids), ids, errors


def delete_document_by_id(doc_id):
    initialize_database()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM documents WHERE id=?", (doc_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted > 0


def get_dataset_statistics(df=None):
    df = load_documents() if df is None else df
    counts = df["language"].value_counts().to_dict() if not df.empty and "language" in df.columns else {}
    return {"total": int(len(df)), "by_language": {lang: int(counts.get(lang, 0)) for lang in LANGUAGES}}


def generate_next_file_id():
    initialize_database()
    conn = get_connection()
    df = pd.read_sql_query("SELECT fileID FROM files", conn)
    conn.close()
    max_num = 0
    for file_id in df.get("fileID", []):
        text = str(file_id)
        if text.startswith("FILE"):
            try:
                max_num = max(max_num, int(text.replace("FILE", "")))
            except ValueError:
                pass
    return f"FILE{max_num + 1:05d}"


def add_file_record(filename, file_type, language, category, source, description, path):
    file_id = generate_next_file_id()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (file_id, filename, file_type, language, category, source, description, str(path)),
    )
    conn.commit()
    conn.close()
    return file_id


def load_files():
    initialize_database()
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM files", conn)
    conn.close()
    for c in FILE_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    return df[FILE_COLUMNS].fillna("")


TEST_QUERY_COLUMNS = ["testID", "query", "language", "category", "relevant_doc_ids", "description"]


def load_test_queries():
    initialize_database()
    conn = get_connection()
    try:
        df = pd.read_sql_query("SELECT * FROM test_queries", conn)
    except Exception:
        df = pd.DataFrame(columns=TEST_QUERY_COLUMNS)
    conn.close()
    for c in TEST_QUERY_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    return df[TEST_QUERY_COLUMNS].fillna("")
