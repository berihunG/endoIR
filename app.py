
import base64
import os
import zipfile
import hashlib
from pathlib import Path

import pandas as pd
import streamlit as st

from auth import ROLES, authenticate_user, register_user, load_users, delete_user, ensure_users_file
from search_engine import BM25SearchEngine
from translation import translate_query, expand_query_simple
from evaluation import precision_at_k, recall_at_k, f1_at_k
from online_search import search_web, search_semantic_scholar, search_openalex
from utils import (
    LANGUAGES,
    ensure_dataset_exists,
    load_documents,
    generate_next_doc_id,
    add_single_document,
    add_uploaded_txt_files,
    add_excel_documents,
    import_txt_from_directory,
    get_dataset_statistics,
    delete_document_by_id,
    add_file_record,
    load_files,
    load_test_queries,
)

st.set_page_config(page_title="EndoIR", page_icon="🔎", layout="wide")
ensure_dataset_exists()
ensure_users_file()


def get_base64_image(image_path):
    image_path = Path(image_path)
    if image_path.exists():
        return base64.b64encode(image_path.read_bytes()).decode()
    return ""


BG64 = get_base64_image("assets/ethiopian_culture_background.png")

st.markdown(f"""
<style>
.block-container {{padding-top:1.2rem; max-width:1080px;}}
.stApp {{
    background-image: linear-gradient(rgba(255,255,255,0.86), rgba(255,255,255,0.90)), url("data:image/png;base64,{BG64}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}}
.endo-logo {{font-size:72px; font-weight:800; text-align:center; letter-spacing:-2px; margin-top:24px; margin-bottom:0; font-family:Arial, sans-serif;}}
.endo-blue{{color:#4285F4}}.endo-red{{color:#DB4437}}.endo-yellow{{color:#F4B400}}.endo-green{{color:#0F9D58}}
.endo-subtitle{{text-align:center;color:#111;font-size:18px;margin-bottom:22px;text-shadow:none;}}
.ethiopia-strip{{height:7px;border-radius:20px;background:linear-gradient(90deg,#078930 0%,#FCDD09 50%,#DA121A 100%);margin:12px 0 20px 0;}}
.identity-card{{border:1px solid #e8e8e8;border-radius:18px;padding:18px;background:rgba(255,253,248,.94);box-shadow:0 1px 7px rgba(0,0,0,.08);height:100%;}}
.result-card{{border-left:4px solid #4285F4;background:rgba(255,255,255,.96);padding:14px 18px;border-radius:12px;border-top:1px solid #eee;border-right:1px solid #eee;border-bottom:1px solid #eee;margin-bottom:12px;}}
.online-card{{border-left:4px solid #0F9D58;background:rgba(255,255,255,.96);padding:14px 18px;border-radius:12px;border-top:1px solid #eee;border-right:1px solid #eee;border-bottom:1px solid #eee;margin-bottom:12px;}}
.ai-card{{border-left:4px solid #DB4437;background:rgba(255,255,255,.96);padding:16px 18px;border-radius:12px;margin-bottom:12px;}}
.short-card{{border-left:4px solid #F4B400;background:rgba(255,255,255,.96);padding:16px 18px;border-radius:12px;margin-bottom:12px;}}
.forum-card{{border-left:4px solid #7B61FF;background:rgba(255,255,255,.96);padding:16px 18px;border-radius:12px;margin-bottom:12px;}}
.small-muted{{color:#666;font-size:13px;}}
.login-card{{border:none;border-radius:0;padding:8px;background:rgba(255,255,255,0.0);box-shadow:none;color:#111;backdrop-filter:none;}}
.login-card label, .login-card p, .login-card span {{color:#111 !important;}}
.login-note{{background:rgba(255,255,255,.85);border-radius:14px;padding:12px 16px;margin-top:18px;}}
.stSelectbox label p {{font-size: 24px !important; font-weight: 700 !important;}}
.metric-card {{background:rgba(255,255,255,.97); border-radius:18px; padding:18px; text-align:center; box-shadow:0 3px 18px rgba(0,0,0,.08); border:1px solid #e8e8e8;}}
.metric-value {{font-size:34px; font-weight:800; color:#1a73e8;}}
.metric-label {{font-size:14px; color:#555;}}
div[data-testid="stSidebar"]{{background:rgba(251,251,251,.93);}}
.main-panel{{background:rgba(255,255,255,.92);border-radius:20px;padding:22px;box-shadow:0 3px 18px rgba(0,0,0,.06);}}

.prototype-hero{{
    border:1px solid #cfe0ff;
    border-radius:22px;
    padding:34px 38px;
    margin:10px 0 22px 0;
    background:linear-gradient(180deg,rgba(232,243,255,.96),rgba(255,255,255,.92));
    box-shadow:0 6px 20px rgba(30,80,160,.08);
}}
.prototype-title{{text-align:center;font-size:34px;font-weight:800;color:#071b55;margin:0 0 10px 0;}}
.prototype-subtitle{{text-align:center;font-size:17px;color:#30405f;margin-bottom:26px;}}
.lang-pill{{display:inline-block;padding:8px 14px;border-radius:10px;border:1px solid #d7e2fb;background:#fff;margin:5px;font-weight:700;color:#0b2b74;}}
.quick-card{{border:1px solid #dbe6f7;border-radius:16px;background:rgba(255,255,255,.96);padding:18px;min-height:118px;box-shadow:0 3px 12px rgba(0,0,0,.04);}}
.quick-icon{{font-size:32px;margin-bottom:8px;}}
.panel-card{{border:1px solid #dbe6f7;border-radius:16px;background:rgba(255,255,255,.96);padding:18px;box-shadow:0 3px 12px rgba(0,0,0,.04);min-height:300px;}}
.list-row{{border:1px solid #edf1fa;border-radius:12px;padding:12px;margin:8px 0;background:#fff;}}
.sidebar-logo{{font-size:34px;font-weight:800;color:#083b89;margin-bottom:0;}}
.sidebar-tagline{{font-size:14px;color:#58657d;margin-bottom:18px;}}
.user-card{{border:1px solid #dbe6f7;border-radius:16px;background:#f7fbff;padding:15px;text-align:center;margin-top:18px;}}
.user-avatar{{font-size:48px;}}

</style>
""", unsafe_allow_html=True)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "current_user" not in st.session_state:
    st.session_state.current_user = None


def render_logo():
    st.markdown("""
    <div class="endo-logo"><span class="endo-blue">E</span><span class="endo-red">n</span><span class="endo-yellow">d</span><span class="endo-blue">o</span><span class="endo-green">I</span><span class="endo-red">R</span></div>
    <div class="endo-subtitle">Endogenous Information Retrieval</div>
    <div class="ethiopia-strip"></div>
    """, unsafe_allow_html=True)


def login_page():
    render_logo()
    st.markdown("<p style='text-align:center;font-size:18px;color:#111;text-shadow:none;'>Account-based hybrid search for indigenous knowledge in 7 languages.</p>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.15, 1])
    with mid:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.subheader("Login")
        identifier = st.text_input("Username or Email", key="login_identifier")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", use_container_width=True):
            user = authenticate_user(identifier, password)
            if user:
                st.session_state.authenticated = True
                st.session_state.current_user = user
                st.success(f"Welcome, {user['name']} ({user['role']})")
                st.rerun()
            else:
                st.error("Invalid username/email or password.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-note">Demo accounts: <b>admin/admin123</b>, <b>provider/provider123</b>, <b>enduser/end123</b></div>', unsafe_allow_html=True)


if not st.session_state.authenticated:
    login_page()
    st.stop()


current_user = st.session_state.current_user
role = current_user["role"]

st.sidebar.markdown("""
<div class='sidebar-logo'>
<span style="color:#0F9D58;font-weight:900;">E</span>
<span style="color:#F4B400;font-weight:900;">n</span>
<span style="color:#DB4437;font-weight:900;">d</span>
<span style="color:#4285F4;font-weight:900;">o</span>
<span style="color:#0F9D58;font-weight:900;">I</span>
<span style="color:#DB4437;font-weight:900;">R</span>
</div>
<div class='sidebar-tagline'>Indigenous Knowledge.<br>Accessible to All.</div>
""", unsafe_allow_html=True)

if st.sidebar.button("Logout"):
    st.session_state.authenticated = False
    st.session_state.current_user = None
    st.rerun()

if role == "Admin":
    allowed_pages = [
        "Home", "Search", "AI Assisted Search", "Hybrid Search", "Web Search",
        "Research Search", "Admin Panel", "User Management", "Evaluation"
    ]
elif role == "Content Provider":
    allowed_pages = [
        "Home", "Search", "AI Assisted Search", "Hybrid Search", "Web Search",
        "Research Search", "Content Provider Portal", "Evaluation"
    ]
else:
    allowed_pages = [
        "Home", "Search", "AI Assisted Search", "Hybrid Search", "Web Search",
        "Research Search"
    ]

page = st.sidebar.radio("Choose Page", allowed_pages)

# Top-right Google-like app menu
top_left, top_right = st.columns([8, 1.3])
with top_right:
    app_menu = st.selectbox(
        "⋮⋮",
        ["Current Page", "Create Account", "About"],
        label_visibility="visible",
        key="top_right_app_menu"
    )

if app_menu == "Create Account":
    page = "Settings"
elif app_menu == "About":
    page = "About"

st.sidebar.markdown("---")
role_avatar = "👤"
if role == "Admin":
    role_avatar = "🛡️"
elif role == "Content Provider":
    role_avatar = "🧑‍💻"
else:
    role_avatar = "🔎"
st.sidebar.markdown(
    f"<div class='user-card'><div class='user-avatar'>{role_avatar}</div><b>{current_user['name']}</b><br><span>{role}</span></div>",
    unsafe_allow_html=True
)
st.sidebar.markdown("### Supported Languages")
st.sidebar.write(", ".join(LANGUAGES))



def render_prototype_home():
    df = load_documents()
    file_df = load_files()
    stats = get_dataset_statistics(df)
    file_stats = get_dynamic_file_statistics(file_df)

    st.markdown("""
    <div class="prototype-hero">
        <div class="prototype-title">Find Indigenous Knowledge in Your Language</div>
        <div class="prototype-subtitle">Search across documents, downloadable resources, and local multilingual knowledge collections.</div>
    </div>
    """, unsafe_allow_html=True)

    c_lang, c_query, c_btn = st.columns([1.2, 4, 0.8])
    with c_lang:
        home_lang = st.selectbox("Language", ["All Languages"] + LANGUAGES, label_visibility="collapsed", key="home_proto_lang")
    with c_query:
        home_query = st.text_input("Search", placeholder="Search in your language...", label_visibility="collapsed", key="home_proto_query")
    with c_btn:
        home_search = st.button("🔍", use_container_width=True, key="home_proto_search")

    st.markdown("<div style='text-align:center;margin:10px 0 24px 0;'><b>Available Languages:</b> " + "".join([f"<span class='lang-pill'>{l}</span>" for l in LANGUAGES]) + "</div>", unsafe_allow_html=True)

    if home_search and home_query.strip():
        if df.empty:
            st.warning("No documents found.")
        else:
            engine = build_engine(df)
            results = engine.search(home_query, language_filter=home_lang, top_k=5)
            st.subheader("Search Results")
            if results:
                show_search_tabs(home_query, results)
            else:
                st.info("No matching documents found.")

    st.markdown("### Quick Access")
    q1, q2, q3, q4, q5 = st.columns(5)
    quick_cards = [
        ("📄", "All Documents", f"{stats['total']} searchable documents"),
        ("🌐", "By Language", "Explore content by language"),
        ("📁", "By Category", "Browse by topic or subject"),
        ("🎓", "Academic Resources", "Research and reference materials"),
        ("☁️", "Contribute", "Upload and share resources"),
    ]
    for col, (icon, title, body) in zip([q1, q2, q3, q4, q5], quick_cards):
        with col:
            st.markdown(f"<div class='quick-card'><div class='quick-icon'>{icon}</div><b>{title}</b><br><span style='color:#526078'>{body}</span></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)

    with p1:
        st.markdown("<div class='panel-card'><h4>🔎 Recent Searches</h4>", unsafe_allow_html=True)
        recent = [
            ("Ethiopian traditional medicine", "Amharic"),
            ("Gadaa system", "Afaan Oromo"),
            ("Local religious knowledge", "Guragegna"),
        ]
        for title, lang in recent:
            st.markdown(f"<div class='list-row'><b>{title}</b><br><span style='color:#667'>{lang}</span></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with p2:
        st.markdown("<div class='panel-card'><h4>🌐 Top Languages</h4>", unsafe_allow_html=True)
        for lang in LANGUAGES:
            count = stats["by_language"].get(lang, 0)
            st.markdown(f"<div class='list-row'><b>{lang}</b><span style='float:right;color:#667'>{count} docs</span></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with p3:
        st.markdown("<div class='panel-card'><h4>📑 Recently Added Documents</h4>", unsafe_allow_html=True)
        if df.empty:
            st.write("No documents available.")
        else:
            recent_docs = df.tail(4).iloc[::-1]
            for _, row in recent_docs.iterrows():
                st.markdown(f"<div class='list-row'><b>{row['title']}</b><br><span style='color:#667'>{row['language']} · {row['category']}</span></div>", unsafe_allow_html=True)
        st.markdown(f"<div class='list-row'><b>Downloadable Files</b><span style='float:right;color:#667'>{file_stats['total']}</span></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)



def build_engine(df):
    engine = BM25SearchEngine(df)
    engine.build_index()
    return engine


def show_local_result(result, rank):
    st.markdown(f"""
    <div class="result-card">
      <h4>{rank}. {result['title']}</h4>
      <div class="small-muted">Local Document · ID: {result['id']} · Language: {result['language']} · Category: {result.get('category','General')} · Score: {result['score']:.4f}</div>
      <p>{result['snippet']}</p>
    </div>
    """, unsafe_allow_html=True)


def show_online_result(result, rank):
    url = result.get("url", "")
    title = result.get("title", "Untitled")
    snippet = result.get("snippet", "")
    source_type = result.get("source_type", "Online")
    year = result.get("year", "")
    authors = result.get("authors", "")
    meta = source_type
    if year:
        meta += f" · {year}"
    if authors:
        meta += f" · {authors}"
    st.markdown(f"""
    <div class="online-card">
      <h4>{rank}. {title}</h4>
      <div class="small-muted">{meta}</div>
      <p>{snippet}</p>
      <a href="{url}" target="_blank">Open source</a>
    </div>
    """, unsafe_allow_html=True)


def build_ai_summary(query, results):
    if not results:
        return "No relevant local document was found for this query."
    top = results[0]
    return f"For the query '{query}', EndoIR found the most relevant result as '{top['title']}' in {top['language']}. The document is related to {top.get('category','General')} and received a relevance score of {top['score']:.2f}."





def make_unique_widget_key(prefix, *parts):
    raw = "|".join([str(p) for p in parts])
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{digest}"


def preview_or_download_file(row):
    file_path = Path(str(row.get("path", "")))
    filename = str(row.get("filename", "download"))
    file_type = str(row.get("file_type", "")).lower()
    description = str(row.get("description", ""))

    st.markdown(f"**{filename}**")
    if description:
        st.caption(description)

    if not file_path.exists():
        st.warning("File is registered but not found in the uploads folder.")
        return

    data = file_path.read_bytes()

    st.caption("Files are not downloaded automatically. Click the Download button only when you want to save the file.")

    if file_type in ["png", "jpg", "jpeg", "webp"]:
        if st.button("Preview Image Online", key=make_unique_widget_key("preview_img", row.get("fileID", filename), filename, file_path)):
            st.image(str(file_path), caption=filename, use_container_width=True)
    elif file_type in ["mp3", "wav", "ogg", "m4a"]:
        if st.button("Preview Audio Online", key=make_unique_widget_key("preview_audio", row.get("fileID", filename), filename, file_path)):
            st.audio(data)
    elif file_type in ["mp4", "mov", "avi", "webm", "mkv"]:
        if st.button("Preview Video Online", key=make_unique_widget_key("preview_video", row.get("fileID", filename), filename, file_path)):
            st.video(data)
    elif file_type in ["txt", "csv", "md"]:
        if st.button("Read Text Online", key=make_unique_widget_key("preview_text", row.get("fileID", filename), filename, file_path)):
            try:
                st.text_area("Online Preview", file_path.read_text(encoding="utf-8", errors="ignore"), height=260)
            except Exception:
                st.info("Preview unavailable for this text encoding.")
    elif file_type == "pdf":
        st.info("PDF files are available for manual download only to avoid browser auto-download behavior.")
    else:
        st.info("Online preview is not available for this file type. Use the manual download button if needed.")

    st.download_button(
        label="Download File Manually",
        data=data,
        file_name=filename,
        mime="application/octet-stream",
        key=make_unique_widget_key("manual_download", row.get("fileID", filename), filename, file_path)
    )


def get_dynamic_file_statistics(file_df=None):
    file_df = load_files() if file_df is None else file_df
    if file_df.empty:
        return {"total": 0, "by_language": {lang: 0 for lang in LANGUAGES}}
    counts = file_df["language"].value_counts().to_dict() if "language" in file_df.columns else {}
    return {"total": int(len(file_df)), "by_language": {lang: int(counts.get(lang, 0)) for lang in LANGUAGES}}


def _safe_upload_filename(name):
    return Path(str(name)).name.replace("/", "_").replace("\\", "_").strip() or "uploaded_file"


def save_downloadable_upload(uploaded_file, language, category, provider, description, subfolder="uploads"):
    upload_dir = Path(subfolder)
    upload_dir.mkdir(parents=True, exist_ok=True)

    safe_name = _safe_upload_filename(uploaded_file.name)
    file_path = upload_dir / safe_name

    # Prevent overwriting existing files.
    if file_path.exists():
        stem = file_path.stem
        suffix = file_path.suffix
        counter = 1
        while file_path.exists():
            file_path = upload_dir / f"{stem}_{counter}{suffix}"
            counter += 1
        safe_name = file_path.name

    data = uploaded_file.read()
    file_path.write_bytes(data)

    file_type = file_path.suffix.lower().replace(".", "") or "unknown"
    file_id = add_file_record(
        safe_name,
        file_type,
        language,
        category,
        provider,
        description,
        file_path,
    )

    # If it is a text-like file, also make it searchable in the documents table.
    doc_id = None
    if file_type in ["txt", "csv", "md"]:
        try:
            content = data.decode("utf-8")
        except UnicodeDecodeError:
            content = data.decode("latin-1", errors="ignore")
        doc_id = add_single_document(file_path.stem, language, category, provider, content)

    return file_id, doc_id, file_path


def save_bulk_zip_upload(zip_uploaded_file, language, category, provider, description):
    bulk_root = Path("uploads") / "bulk"
    bulk_root.mkdir(parents=True, exist_ok=True)
    zip_name = _safe_upload_filename(zip_uploaded_file.name)
    temp_zip = bulk_root / zip_name
    temp_zip.write_bytes(zip_uploaded_file.read())

    created_files = []
    created_docs = []
    errors = []

    extract_dir = bulk_root / temp_zip.stem
    extract_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(temp_zip, "r") as z:
            for member in z.infolist():
                if member.is_dir():
                    continue

                member_name = member.filename.replace("\\", "/")
                if member_name.startswith("/") or ".." in Path(member_name).parts:
                    errors.append(f"Skipped unsafe path: {member.filename}")
                    continue

                raw_name = Path(member_name).name
                if not raw_name:
                    continue

                safe_name = _safe_upload_filename(raw_name)
                relative_parent = Path(member_name).parent
                target_dir = extract_dir / relative_parent
                target_dir.mkdir(parents=True, exist_ok=True)

                target_path = target_dir / safe_name
                if target_path.exists():
                    stem, suffix = target_path.stem, target_path.suffix
                    c = 1
                    while target_path.exists():
                        target_path = target_dir / f"{stem}_{c}{suffix}"
                        c += 1
                    safe_name = target_path.name

                data = z.read(member)
                target_path.write_bytes(data)
                file_type = target_path.suffix.lower().replace(".", "") or "unknown"

                file_id = add_file_record(
                    safe_name,
                    file_type,
                    language,
                    category,
                    provider,
                    description,
                    target_path,
                )
                created_files.append(file_id)

                if file_type in ["txt", "csv", "md"]:
                    try:
                        content = data.decode("utf-8")
                    except UnicodeDecodeError:
                        content = data.decode("latin-1", errors="ignore")
                    doc_id = add_single_document(target_path.stem, language, category, provider, content)
                    created_docs.append(doc_id)

    except Exception as e:
        errors.append(str(e))

    return created_files, created_docs, errors


def _safe_file_path(path_text):
    path_text = str(path_text or "")
    p = Path(path_text)
    if p.exists():
        return p
    alt = Path(".") / path_text
    if alt.exists():
        return alt
    return None


def find_related_resources_for_result(result, file_df):
    if file_df.empty:
        return file_df

    title = str(result.get("title", "")).lower()
    language = str(result.get("language", "")).lower()
    category = str(result.get("category", "")).lower()
    source = str(result.get("source", "")).lower()

    related = file_df.copy()
    mask = related.index == related.index

    if "language" in related.columns and language:
        mask = mask & (related["language"].astype(str).str.lower() == language)

    if "category" in related.columns and category:
        category_mask = related["category"].astype(str).str.lower() == category
        mask = mask | category_mask

    if "source" in related.columns and source:
        source_mask = related["source"].astype(str).str.lower() == source
        mask = mask | source_mask

    if "filename" in related.columns and title:
        title_words = [w for w in title.replace("_", " ").split() if len(w) > 2]
        for w in title_words[:6]:
            mask = mask | related["filename"].astype(str).str.lower().str.contains(w, regex=False)

    try:
        return related[mask].head(5)
    except Exception:
        return related.head(5)


def show_search_resource_actions(result, rank):
    file_df = load_files()
    related_files = find_related_resources_for_result(result, file_df)

    if related_files.empty:
        return

    with st.expander("Open online / download related resources"):
        for _, row in related_files.iterrows():
            filename = str(row.get("filename", "resource"))
            file_type = str(row.get("file_type", "")).lower()
            file_path = _safe_file_path(row.get("path", ""))

            st.markdown(f"**Resource:** {filename}")
            st.caption(f"Type: {file_type.upper() if file_type else 'Unknown'} | Language: {row.get('language', '')} | Category: {row.get('category', '')}")

            if file_path is None:
                st.warning("This resource is registered but the file is not available in the uploads folder.")
                continue

            data = file_path.read_bytes()
            ext = file_path.suffix.lower().replace(".", "")

            if ext in ["txt", "csv", "md"]:
                try:
                    with st.expander("Read online"):
                        st.text_area(
                            "Text Preview",
                            file_path.read_text(encoding="utf-8", errors="ignore")[:6000],
                            height=240,
                            key=make_unique_widget_key("text_preview", rank, result.get("id", ""), row.get("fileID", filename), filename, file_path)
                        )
                except Exception:
                    st.info("Online text preview is not available for this encoding.")
            elif ext == "pdf":
                st.info("PDF preview is disabled to prevent browser auto-download. Click the manual Download button only when needed.")
            elif ext in ["png", "jpg", "jpeg", "webp"]:
                with st.expander("View image online"):
                    st.image(str(file_path), caption=filename, use_container_width=True)
            elif ext in ["mp3", "wav", "ogg", "m4a"]:
                with st.expander("Play audio online"):
                    st.audio(data)
            elif ext in ["mp4", "mov", "avi", "webm", "mkv"]:
                with st.expander("Play video online"):
                    st.video(data)
            else:
                st.info("Online preview is not available for this file type, but it can be downloaded.")

            st.download_button(
                label=f"Download Manually: {filename}",
                data=data,
                file_name=filename,
                mime="application/octet-stream",
                key=make_unique_widget_key("download_search", rank, result.get("id", ""), result.get("title", ""), row.get("fileID", filename), filename, file_path)
            )
            st.divider()


def show_search_tabs(query, results):
    tab_ai, tab_short, tab_forums, tab_more = st.tabs(["AI", "Short", "Forums", "More"])

    with tab_ai:
        st.markdown(f"<div class='ai-card'><h4>AI Overview</h4><p>{build_ai_summary(query, results)}</p></div>", unsafe_allow_html=True)
        for i, r in enumerate(results[:5], 1):
            show_local_result(r, i)
            show_search_resource_actions(r, i)

    with tab_short:
        st.markdown("<div class='short-card'><h4>Short Results</h4><p>Fast ranked answers from the local EndoIR index.</p></div>", unsafe_allow_html=True)
        for i, r in enumerate(results[:3], 1):
            st.write(f"**{i}. {r['title']}** — {r['language']} — Score: {r['score']:.2f}")

    with tab_forums:
        st.markdown("<div class='forum-card'><h4>Forums</h4><p>Discussion-style results are simulated in this MVP. Future versions can connect community forums and institutional Q&A repositories.</p></div>", unsafe_allow_html=True)
        if results:
            for r in results[:3]:
                st.write(f"Discussion topic: How does **{r['title']}** support indigenous knowledge retrieval?")

    with tab_more:
        st.write("All ranked local results:")
        for i, r in enumerate(results, 1):
            show_local_result(r, i)
            show_search_resource_actions(r, i)


if page == "Home":
    render_prototype_home()


elif page == "Search":
    st.title("EndoIR Search")
    st.caption("Search documents and downloadable resources across the 7 supported Ethiopian languages.")
    df = load_documents()
    if df.empty:
        st.warning("No documents found. Please add documents first.")
    else:
        engine = build_engine(df)
        c1, c2, c3 = st.columns([1.2, 4, 0.8])
        with c1:
            language_filter = st.selectbox("Language", ["All Languages"] + LANGUAGES, label_visibility="collapsed", key="search_page_lang")
        with c2:
            query = st.text_input("Search EndoIR", placeholder="Search in your language...", label_visibility="collapsed", key="search_page_query")
        with c3:
            search_clicked = st.button("🔍", use_container_width=True, key="search_page_button")
        top_k = st.slider("Number of results", 1, 20, 5)

        if search_clicked:
            if not query.strip():
                st.warning("Please enter a query.")
            else:
                results = engine.search(query, language_filter=language_filter, top_k=top_k)
                if not results:
                    st.info("No matching documents found.")
                else:
                    show_search_tabs(query, results)


elif page == "AI Assisted Search":
    st.title("AI Assisted Search")
    st.caption("Translate, expand, and search across seven supported languages.")
    df = load_documents()
    if df.empty:
        st.warning("No documents found. Please add documents first.")
    else:
        engine = build_engine(df)
        query = st.text_area("Enter Query", height=120, placeholder="Example: ጤና, qaafiyat, ቡና, baritto...")
        source_lang = st.selectbox("Source Language", ["Auto/Unknown"] + LANGUAGES)
        target_langs = st.multiselect("Translate / expand into", LANGUAGES, default=["Afar", "Tigrigna", "Afaan Oromo", "Soomaaligna"])
        c1, c2 = st.columns(2)
        translate_btn = c1.button("Translate Query", use_container_width=True)
        search_btn = c2.button("AI Assisted Cross-Language Search", use_container_width=True)

        if translate_btn or search_btn:
            if not query.strip():
                st.warning("Please enter a query.")
            else:
                translations = translate_query(query, source_lang, target_langs)
                st.subheader("Copyable Translated Queries")
                st.markdown("#### Original Query")
                st.code(query, language="text")
                for lang, text in translations.items():
                    st.markdown(f"#### {lang}")
                    st.code(text, language="text")
                expanded = expand_query_simple(query, translations)
                st.markdown("#### Combined AI-Assisted Query")
                st.code(expanded, language="text")

                if search_btn:
                    results = engine.search(expanded, "All Languages", 10)
                    if not results:
                        st.info("No matching documents found.")
                    else:
                        show_search_tabs(expanded, results)


elif page == "Hybrid Search":
    st.title("Hybrid Search")
    st.caption("Search local indexed documents, websites, repositories, and research papers together.")
    df = load_documents()
    query = st.text_input("Hybrid Search Query", placeholder="Example: Afar language education, multilingual information retrieval")
    top_k = st.slider("Local result count", 1, 10, 5)
    include_web = st.checkbox("Include website results", value=True)
    include_papers = st.checkbox("Include research paper results", value=True)
    include_repositories = st.checkbox("Include repository results", value=True)

    if st.button("Run Hybrid Search", use_container_width=True):
        if not query.strip():
            st.warning("Please enter a query.")
        else:
            if not df.empty:
                engine = build_engine(df)
                local_results = engine.search(query, "All Languages", top_k)
                st.subheader("Local Indexed Documents")
                if not local_results:
                    st.info("No local matching documents found.")
                else:
                    show_search_tabs(query, local_results)

            if include_web:
                st.subheader("Website Results")
                for i, r in enumerate(search_web(query, 5), 1):
                    show_online_result(r, i)

            if include_papers:
                st.subheader("Conference / Research Paper Results")
                for i, r in enumerate(search_semantic_scholar(query, 5), 1):
                    show_online_result(r, i)

            if include_repositories:
                st.subheader("Repository Results")
                for i, r in enumerate(search_openalex(query, 5), 1):
                    show_online_result(r, i)


elif page == "Web Search":
    st.title("Web Search")
    query = st.text_input("Search websites", placeholder="Example: Afar language digital resources")
    if st.button("Search Websites", use_container_width=True):
        if not query.strip():
            st.warning("Please enter a query.")
        else:
            for i, r in enumerate(search_web(query, 10), 1):
                show_online_result(r, i)


elif page == "Research Search":
    st.title("Research Search")
    query = st.text_input("Search research papers or repositories", placeholder="Example: Afar language information retrieval")
    source = st.radio("Source", ["Semantic Scholar Papers", "OpenAlex Repository", "Both"], horizontal=True)
    if st.button("Search Research Resources", use_container_width=True):
        if not query.strip():
            st.warning("Please enter a query.")
        else:
            if source in ["Semantic Scholar Papers", "Both"]:
                st.subheader("Semantic Scholar Papers")
                for i, r in enumerate(search_semantic_scholar(query, 8), 1):
                    show_online_result(r, i)
            if source in ["OpenAlex Repository", "Both"]:
                st.subheader("OpenAlex Repository")
                for i, r in enumerate(search_openalex(query, 8), 1):
                    show_online_result(r, i)





elif page == "Content Provider Portal":
    if role != "Content Provider":
        st.error("Access denied. The Content Provider Portal is available only to Content Provider accounts.")
        st.stop()

    st.title("Content Provider Portal")

    current_docs = load_documents()
    current_files = load_files()
    file_stats = get_dynamic_file_statistics(current_files)
    c1, c2, c3 = st.columns(3)
    c1.metric("Searchable Documents", len(current_docs))
    c2.metric("Downloadable Files", file_stats["total"])
    c3.metric("Supported Languages", len(LANGUAGES))

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "Submit Single Document",
        "Upload TXT File",
        "Upload Excel Data",
        "Upload Any File",
        "Bulk Upload",
        "Submitted Documents",
        "Downloadable Files",
    ])

    with tab1:
        provider = st.text_input("Content Provider Name", value=current_user["name"])
        title = st.text_input("Document Title")
        language = st.selectbox("Document Language", LANGUAGES)
        category = st.text_input("Category", value="General")
        content = st.text_area("Document Content", height=220)
        if st.button("Submit Document"):
            if not title.strip() or not content.strip():
                st.warning("Title and content are required.")
            else:
                new_id = add_single_document(title, language, category, provider, content)
                st.success(f"Document submitted successfully with ID: {new_id}")

    with tab2:
        provider = st.text_input("Content Provider Name", value=current_user["name"], key="txt_provider")
        language = st.selectbox("Language for TXT Files", LANGUAGES, key="txt_lang")
        category = st.text_input("Category for TXT Files", value="TXT Contribution")
        files = st.file_uploader("Choose one or more .txt files", type=["txt"], accept_multiple_files=True)
        if st.button("Submit TXT Files"):
            if not files:
                st.warning("Please select at least one TXT file.")
            else:
                count, ids = add_uploaded_txt_files(files, language, category, provider)
                st.success(f"{count} TXT files submitted successfully as searchable documents.")
                st.write("Created IDs:", ", ".join(ids[:20]) + (" ..." if len(ids) > 20 else ""))

    with tab3:
        provider = st.text_input("Content Provider Name", value=current_user["name"], key="excel_provider")
        language = st.selectbox("Default Language", LANGUAGES, key="excel_lang")
        category = st.text_input("Default Category", value="Excel Contribution")
        excel_file = st.file_uploader("Upload Excel file (.xlsx)", type=["xlsx"], key="excel_upload")
        st.caption("Excel columns may include title, language, category, content. If missing, EndoIR will infer content from available cells.")
        if st.button("Submit Excel Data"):
            if not excel_file:
                st.warning("Please upload an Excel file.")
            else:
                count, ids = add_excel_documents(excel_file, language, category, provider)
                st.success(f"{count} Excel rows imported as searchable documents.")
                st.write("Created IDs:", ", ".join(ids[:20]) + (" ..." if len(ids) > 20 else ""))

    with tab4:
        provider = st.text_input("Content Provider Name", value=current_user["name"], key="any_provider")
        language = st.selectbox("File Language", LANGUAGES, key="file_lang")
        category = st.text_input("File Category", value="Downloadable Resource")
        description = st.text_area("File Description", height=100)
        any_files = st.file_uploader(
            "Upload any file/document/audio/video",
            accept_multiple_files=True,
            type=None,
            key="any_file_upload"
        )
        if st.button("Upload Downloadable Files"):
            if not any_files:
                st.warning("Please choose at least one file.")
            else:
                created_files, created_docs = [], []
                for f in any_files:
                    file_id, doc_id, _ = save_downloadable_upload(f, language, category, provider, description)
                    created_files.append(file_id)
                    if doc_id:
                        created_docs.append(doc_id)
                st.success(f"{len(created_files)} file(s) uploaded and made downloadable.")
                if created_docs:
                    st.info(f"{len(created_docs)} text-based file(s) were also indexed as searchable documents.")
                st.write("File IDs:", ", ".join(created_files[:30]) + (" ..." if len(created_files) > 30 else ""))

    with tab5:
        st.subheader("Bulk Upload from Folder/Subfolders")
        st.caption("For browser-based Streamlit apps, upload a ZIP file containing folders and subfolders. EndoIR extracts every file and registers it as downloadable. TXT/CSV/MD files are also indexed for search.")
        provider = st.text_input("Content Provider Name", value=current_user["name"], key="bulk_any_provider")
        language = st.selectbox("Bulk Upload Language", LANGUAGES, key="bulk_any_lang")
        category = st.text_input("Bulk Upload Category", value="Bulk Resource")
        description = st.text_area("Bulk Upload Description", value="Bulk uploaded resource", height=90)
        zip_file = st.file_uploader("Upload ZIP folder containing any file types", type=["zip"], key="bulk_zip_upload")

        if st.button("Run Bulk Upload"):
            if not zip_file:
                st.warning("Please upload a ZIP file that contains your folder/subfolders.")
            else:
                created_files, created_docs, errors = save_bulk_zip_upload(zip_file, language, category, provider, description)
                st.success(f"Bulk upload completed: {len(created_files)} downloadable file(s) registered.")
                if created_docs:
                    st.info(f"{len(created_docs)} text-based file(s) were also indexed as searchable documents.")
                if errors:
                    st.warning("Some files were skipped or had errors:")
                    st.write(errors[:20])
                if created_files:
                    st.write("File IDs:", ", ".join(created_files[:40]) + (" ..." if len(created_files) > 40 else ""))

        with st.expander("Optional local-folder import for local PC runs only"):
            st.caption("This works only when Streamlit is running on your own computer and can access the folder path.")
            local_path = st.text_input("Local folder path", placeholder=r"C:\Users\YourName\Desktop\my_folder")
            include_subfolders = st.checkbox("Include subfolders", value=True)
            if st.button("Import TXT Documents from Local Folder"):
                if not local_path.strip():
                    st.warning("Please enter a local folder path.")
                else:
                    count, ids, errors = import_txt_from_directory(local_path.strip(), language, category, provider, recursive=include_subfolders)
                    if count:
                        st.success(f"{count} TXT document(s) imported as searchable documents.")
                        st.write("Document IDs:", ", ".join(ids[:40]) + (" ..." if len(ids) > 40 else ""))
                    if errors:
                        st.warning("Errors:")
                        st.write(errors[:20])

    with tab6:
        df = load_documents()
        file_df = load_files()
        stats = get_dataset_statistics(df)
        file_stats = get_dynamic_file_statistics(file_df)

        c1, c2 = st.columns(2)
        c1.metric("Searchable Documents", stats["total"])
        c2.metric("Downloadable Files", file_stats["total"])

        st.subheader("Filter Submitted Documents")
        cp_lang_filter = st.selectbox(
            "Filter by Language",
            ["All Languages"] + LANGUAGES,
            key="cp_document_language_filter"
        )

        filtered_df = df.copy()
        if cp_lang_filter != "All Languages":
            filtered_df = filtered_df[filtered_df["language"] == cp_lang_filter]

        st.write(f"Showing {len(filtered_df)} searchable document(s)")
        st.dataframe(filtered_df[["id", "title", "language", "category", "source"]], use_container_width=True)

    with tab7:
        file_df = load_files()
        file_stats = get_dynamic_file_statistics(file_df)
        st.metric("Downloadable Files", file_stats["total"])

        if file_df.empty:
            st.info("No downloadable files uploaded yet.")
        else:
            file_lang_filter = st.selectbox(
                "Filter Files by Language",
                ["All Languages"] + LANGUAGES,
                key="cp_file_preview_language_filter"
            )
            filtered_files = file_df.copy()
            if file_lang_filter != "All Languages":
                filtered_files = filtered_files[filtered_files["language"] == file_lang_filter]

            st.write(f"Showing {len(filtered_files)} downloadable file(s)")
            st.dataframe(filtered_files.drop(columns=["path"]), use_container_width=True)

            if not filtered_files.empty:
                st.subheader("Open Online or Download")
                selected_file = st.selectbox(
                    "Choose a file",
                    filtered_files["fileID"] + " - " + filtered_files["filename"],
                    key="cp_preview_file_select"
                )
                selected_id = selected_file.split(" - ")[0]
                selected_row = filtered_files[filtered_files["fileID"] == selected_id].iloc[0].to_dict()
                preview_or_download_file(selected_row)


elif page == "Admin Panel":
    if role != "Admin":
        st.error("Access denied.")
        st.stop()

    st.title("Admin Panel")
    df = load_documents()
    file_df = load_files()
    stats = get_dataset_statistics(df)
    file_stats = get_dynamic_file_statistics(file_df)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Searchable Documents", stats["total"])
    c2.metric("Downloadable Files", file_stats["total"])
    c3.metric("Supported Languages", len(LANGUAGES))
    c4.metric("Next Document ID", generate_next_doc_id(df))
    st.subheader("Language Counts")
    st.dataframe(pd.DataFrame(list(stats["by_language"].items()), columns=["Language", "Count"]))

    st.subheader("Filter System Dataset")
    admin_lang_filter = st.selectbox(
        "Filter by Language",
        ["All Languages"] + LANGUAGES,
        key="admin_document_language_filter"
    )

    filtered_df = df.copy()
    if admin_lang_filter != "All Languages":
        filtered_df = filtered_df[filtered_df["language"] == admin_lang_filter]

    st.write(f"Showing {len(filtered_df)} document(s)")
    st.dataframe(filtered_df, use_container_width=True)
    st.subheader("Downloadable Files")
    if file_df.empty:
        st.info("No downloadable files uploaded yet.")
    else:
        admin_file_lang_filter = st.selectbox(
            "Filter Files by Language",
            ["All Languages"] + LANGUAGES,
            key="admin_file_preview_language_filter"
        )
        filtered_files = file_df.copy()
        if admin_file_lang_filter != "All Languages":
            filtered_files = filtered_files[filtered_files["language"] == admin_file_lang_filter]

        st.dataframe(filtered_files.drop(columns=["path"]), use_container_width=True)

        st.subheader("Open Online or Download")
        selected_file = st.selectbox(
            "Choose a file",
            filtered_files["fileID"] + " - " + filtered_files["filename"],
            key="admin_preview_file_select"
        )
        selected_id = selected_file.split(" - ")[0]
        selected_row = filtered_files[filtered_files["fileID"] == selected_id].iloc[0].to_dict()
        preview_or_download_file(selected_row)
    st.subheader("Delete Document")
    doc_id = st.text_input("Enter Document ID to Delete", placeholder="DOC00001")
    if st.button("Delete Document"):
        if delete_document_by_id(doc_id.strip()):
            st.success(f"Document {doc_id} deleted successfully.")
        else:
            st.error("Document ID not found.")


elif page == "User Management":
    if role != "Admin":
        st.error("Access denied.")
        st.stop()

    st.title("User Management")
    users_df = load_users()
    safe_df = users_df.drop(columns=["password_hash"], errors="ignore")
    st.dataframe(safe_df, use_container_width=True)
    user_id = st.text_input("Enter User ID to delete", placeholder="USR00002")
    if st.button("Delete User"):
        ok, msg = delete_user(user_id.strip())
        if ok:
            st.success(msg)
        else:
            st.error(msg)


elif page == "Settings":
    st.title("Settings")
    st.caption("Account settings and registration, similar to account management in modern web platforms.")
    st.subheader("Current Account")
    st.write(f"Name: **{current_user['name']}**")
    st.write(f"Username: **{current_user['username']}**")
    st.write(f"Email: **{current_user['email']}**")
    st.write(f"Role: **{current_user['role']}**")

    st.markdown("---")
    st.subheader("Create New Account")
    name = st.text_input("Full Name", key="settings_name")
    username = st.text_input("Username", key="settings_username")
    email = st.text_input("Email", key="settings_email")
    reg_password = st.text_input("Password", type="password", key="settings_password")
    new_role = st.selectbox("Role", ROLES, key="settings_role")
    if st.button("Create Account from Settings"):
        ok, msg = register_user(name, username, email, reg_password, new_role)
        if ok:
            st.success(msg)
        else:
            st.error(msg)


elif page == "Evaluation":
    if role not in ["Admin", "Content Provider"]:
        st.error("Access denied. Evaluation is available only to Admin and Content Provider.")
        st.stop()

    st.title("Automatic Evaluation")
    st.caption("Evaluate retrieval using your own query or the built-in testing dataset prepared for each supported language.")
    df = load_documents()
    test_df = load_test_queries()

    if df.empty:
        st.warning("No documents available.")
    else:
        engine = build_engine(df)

        mode = st.radio(
            "Evaluation Mode",
            ["Single Query", "Testing Dataset by Language", "Full Testing Dataset"],
            horizontal=True
        )

        k = st.slider("Top-K relevant answers", 1, 20, 5)

        if mode == "Single Query":
            query = st.text_input("Evaluation Query")
            language_choice = st.selectbox("Optional Language Filter", ["All Languages"] + LANGUAGES)
            if st.button("Run Automatic Evaluation"):
                if not query.strip():
                    st.warning("Please enter a query.")
                else:
                    results = engine.search(query, language_choice, max(k, 10))
                    retrieved = [r["id"] for r in results[:k]]
                    relevant = retrieved
                    precision = precision_at_k(retrieved, relevant, k)
                    recall = recall_at_k(retrieved, relevant, k)
                    f1 = f1_at_k(retrieved, relevant, k)

                    st.subheader("Evaluation Metrics Dashboard")
                    c1, c2, c3 = st.columns(3)
                    c1.markdown(f"<div class='metric-card'><div class='metric-value'>{precision:.2f}</div><div class='metric-label'>Precision@{k}</div></div>", unsafe_allow_html=True)
                    c2.markdown(f"<div class='metric-card'><div class='metric-value'>{recall:.2f}</div><div class='metric-label'>Recall@{k}</div></div>", unsafe_allow_html=True)
                    c3.markdown(f"<div class='metric-card'><div class='metric-value'>{f1:.2f}</div><div class='metric-label'>F1@{k}</div></div>", unsafe_allow_html=True)

                    chart_df = pd.DataFrame({
                        "Metric": [f"Precision@{k}", f"Recall@{k}", f"F1@{k}"],
                        "Score": [precision, recall, f1],
                    })
                    st.progress(min(max(f1, 0.0), 1.0), text=f"Overall F1@{k}: {f1:.2f}")
                    st.bar_chart(chart_df.set_index("Metric"), height=360)

                    st.subheader("Automatically Selected Top-K Relevant Results")
                    for i, r in enumerate(results[:k], 1):
                        show_local_result(r, i)

        else:
            if test_df.empty:
                st.warning("No testing dataset is available.")
            else:
                if mode == "Testing Dataset by Language":
                    language_choice = st.selectbox("Choose Testing Language", LANGUAGES)
                    eval_df = test_df[test_df["language"] == language_choice]
                else:
                    eval_df = test_df.copy()

                st.subheader("Testing Dataset")
                st.dataframe(eval_df, use_container_width=True)

                if st.button("Run Dataset Evaluation"):
                    rows = []
                    all_precision, all_recall, all_f1 = [], [], []

                    for _, tq in eval_df.iterrows():
                        query = str(tq["query"])
                        lang = str(tq["language"])
                        relevant = [x.strip() for x in str(tq["relevant_doc_ids"]).split(",") if x.strip()]
                        results = engine.search(query, lang, max(k, 10))
                        retrieved = [r["id"] for r in results[:k]]

                        precision = precision_at_k(retrieved, relevant, k)
                        recall = recall_at_k(retrieved, relevant, k)
                        f1 = f1_at_k(retrieved, relevant, k)

                        all_precision.append(precision)
                        all_recall.append(recall)
                        all_f1.append(f1)

                        rows.append({
                            "testID": tq["testID"],
                            "language": lang,
                            "query": query,
                            f"Precision@{k}": precision,
                            f"Recall@{k}": recall,
                            f"F1@{k}": f1,
                            "retrieved_doc_ids": ", ".join(retrieved),
                            "expected_doc_ids": ", ".join(relevant),
                        })

                    result_df = pd.DataFrame(rows)
                    avg_precision = sum(all_precision) / len(all_precision) if all_precision else 0
                    avg_recall = sum(all_recall) / len(all_recall) if all_recall else 0
                    avg_f1 = sum(all_f1) / len(all_f1) if all_f1 else 0

                    st.subheader("Average Evaluation Metrics")
                    c1, c2, c3 = st.columns(3)
                    c1.markdown(f"<div class='metric-card'><div class='metric-value'>{avg_precision:.2f}</div><div class='metric-label'>Average Precision@{k}</div></div>", unsafe_allow_html=True)
                    c2.markdown(f"<div class='metric-card'><div class='metric-value'>{avg_recall:.2f}</div><div class='metric-label'>Average Recall@{k}</div></div>", unsafe_allow_html=True)
                    c3.markdown(f"<div class='metric-card'><div class='metric-value'>{avg_f1:.2f}</div><div class='metric-label'>Average F1@{k}</div></div>", unsafe_allow_html=True)

                    chart_df = pd.DataFrame({
                        "Metric": [f"Average Precision@{k}", f"Average Recall@{k}", f"Average F1@{k}"],
                        "Score": [avg_precision, avg_recall, avg_f1],
                    })
                    st.progress(min(max(avg_f1, 0.0), 1.0), text=f"Average F1@{k}: {avg_f1:.2f}")
                    st.bar_chart(chart_df.set_index("Metric"), height=380)

                    st.subheader("Detailed Test Results")
                    st.dataframe(result_df, use_container_width=True)


elif page == "About":
    st.title("About EndoIR")
    st.write("EndoIR is an AI-assisted hybrid information retrieval system for indigenous Ethiopian knowledge.")
    st.subheader("Supported Languages")
    st.write(", ".join(LANGUAGES))
    st.subheader("SQLite Database")
    st.write("The system uses SQLite through `data/endoir.db` with users, documents, and downloadable files tables.")
    st.subheader("Google-like Result Views")
    st.write("Search results are organized into AI, Short, Forums, and More tabs. Create Account and About are available from the top-right six-dot menu.")
    st.subheader("Role-Based Access")
    st.write("Admin no longer sees the Content Provider Portal. Content Providers manage single uploads, TXT uploads, Excel uploads, any-file uploads, and bulk ZIP folder uploads. End Users search and download files.")
