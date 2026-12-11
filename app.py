import requests
import streamlit as st
import time 
import streamlit.components.v1 as components 
# =============================
# CONFIG
# =============================
API_BASE = "https://movie-rec-466x.onrender.com" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(
    page_title="🎬 Movie Recommender", page_icon="🎬", layout="wide"
)



st.markdown(
    """
<style>
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1400px; }
.small-muted { margin: 0; color: #374151 !important; }
.stMarkdown, .stMarkdown p { color: #111827 !important; }
.card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 12px;
    padding: 16px;
}
.movie-title { color: #111827 !important;}
button[kind="secondary"] { border-radius: 8px; }
@media (max-width: 768px) {
    div[data-testid="stHorizontalBlock"] {
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 0.5rem !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
        width: 47% !important;
        flex: 0 0 47% !important;
        min-width: 47% !important;
    }
    .movie-title {
        font-size: 13px !important;
        line-height: 1.2 !important;
    }
}
</style>
<div>
<div>
    <h2 class="small-muted">🤖 AI BASED MOVIE RECOMMENDER</h2>
    <p style="margin:6px 0 0 0; color:#a5b4fc; font-size:14px;">
        Neural Content-Based Filtering • TF-IDF Vector Space • Cosine Similarity
    </p>
</div>
""",
    unsafe_allow_html=True,
)

with st.sidebar.expander("🧠 How This AI Model Works"):
    st.markdown("""
    - **Algorithm:** Content-Based Filtering
    - **Text Processing:** TF-IDF Vectorization (analyzes movie overview, genres & keywords)
    - **Similarity Metric:** Cosine Similarity (finds closest movie vectors)
    - **Architecture:** Streamlit UI + FastAPI Backend + TMDB Live API
    - **Explainable AI:** Shows match percentage, shared plot keywords & live Indian OTT apps
    """)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🤖 AI Movie Assistant")
st.sidebar.caption("Ask for a movie mood, genre, or similar film!")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hi! Ask me for a movie vibe (e.g., 'space thriller' or 'Inception')!"}
    ]

for msg in st.session_state.chat_history[-4:]:
    with st.sidebar.chat_message(msg["role"]):
        st.write(msg["content"])

user_msg = st.sidebar.text_input("Ask the AI:", placeholder="e.g. mind-bending sci-fi", key="ai_chat_input")

col1, col2 = st.sidebar.columns(2)
with col1:
    send_clicked = st.button("Send", use_container_width=True)
with col2:
    clear_clicked = st.button("Clear", use_container_width=True)

if clear_clicked:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Chat cleared! Ask me for a movie vibe."}
    ]
    st.rerun()

if send_clicked and user_msg.strip():
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    q = user_msg.lower().strip()

    if any(w in q for w in ["how", "work", "model", "algorithm", "tfidf", "tf-idf", "cosine", "suggest", "recommend"]):
        reply = (
            "I use **Content-Based Filtering**! First, **TF-IDF Vectorization** converts movie plots, genres, "
            "and keywords into numerical vectors. Then, **Cosine Similarity** measures the angle between vectors "
            "to find and rank the closest matching movies."
        )
    else:
        try:
            import pickle
            with open("df.pkl", "rb") as f:
                movies_df = pickle.load(f)

            search_term = "science fiction" if q in ["sci-fi", "scifi", "sci fi"] else q
            search_cols = [c for c in ["genres", "tags", "overview", "title"] if c in movies_df.columns]
            mask = movies_df[search_cols].astype(str).apply(
                lambda col: col.str.lower().str.contains(search_term, na=False)
            ).any(axis=1)

            matches = movies_df[mask]["title"].dropna().unique()[:5].tolist()

            if matches:
                movie_list = "\n".join([f"- 🎬 **{m}**" for m in matches])
                reply = f"Here are top **{user_msg.title()}** movies from my dataset:\n{movie_list}"
            else:
                reply = f"No movies found for **'{user_msg}'**. Try genres like **Action**, **Comedy**, **Horror**, **Thriller**, **Romance**, or **Sci-Fi**!"
        except Exception as e:
            reply = f"Could not read `df.pkl` ({e}). Make sure `df.pkl` is in the same folder as `app.py`."

    st.session_state.chat_history.append({"role": "assistant", "content": reply})
    st.rerun()
st.markdown("""
<style>
section[data-testid="stSidebar"] * {
    color: #111827 !important;
}
section[data-testid="stSidebar"] input {
    color: #111827 !important;
    background-color: #ffffff !important;
}
[data-testid="stAppViewContainer"] * {
    color: #111827 !important;
</style>
""", unsafe_allow_html=True)   
# =============================
# STYLES (minimal modern)
# =============================
import os
from dotenv import load_dotenv
load_dotenv()


def get_watch_providers(tmdb_id, country="IN"):
    try:
        api_key = st.secrets["TMDB_API_KEY"]
    except Exception:
        api_key = os.getenv("TMDB_API_KEY", "")
    if not api_key:
        return []
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/watch/providers?api_key={api_key}"
    try:
       res = requests.get(url, timeout=8).json()
       country_data = res.get("results", {}).get(country, {})
        
       platforms = []
       for category in ["flatrate", "free", "ads", "rent", "buy"]:
            for p in country_data.get(category, []):
                if p["provider_name"] not in platforms:
                    platforms.append(p["provider_name"])
       return platforms
    except Exception:
        return []

# =============================
# STATE + ROUTING (single-file pages)
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"  # home | details
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except:
        pass


def goto_home():
    st.session_state.view = "home"
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()


# =============================
# API HELPERS
# =============================
@st.cache_data(ttl=30)  # short cache for autocomplete
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"
def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies to show.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0
    for r in range(rows):
        colset = st.columns(cols)
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")
            # Get TMDB rating (works whether key is 'vote_average' or 'rating')
            rating = m.get("vote_average") or m.get("rating") or 0

            with colset[c]:
                if poster:
                    st.image(poster, width="stretch")
                else:
                    st.write("🖼️ No poster")

                if st.button("Open", key=f"{key_prefix}_{r}_{c}_{idx}_{tmdb_id}"):
                    if tmdb_id:
                        goto_details(tmdb_id)

                # Show Title + TMDB Rating below each poster
                rating_badge = f"⭐ {float(rating):.1f} / 10" if float(rating) > 0 else "⭐ N/A"
                st.markdown(
                    f"""
                    <div class='movie-title'><b>{title}</b></div>
                    <div style='color:#b45309 !important; font-size:13px; font-weight:600; margin-top:2px;'>{rating_badge}</div>
                    """,
                    unsafe_allow_html=True,
                )


                


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if tmdb.get("tmdb_id"):
            cards.append(
                {
                    "tmdb_id": tmdb["tmdb_id"],
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": tmdb.get("poster_url"),
                    "vote_average": tmdb.get("vote_average") or 0,
                    "release_date": tmdb.get("release_date") or "",
                }
            )
    return cards


# =============================
# IMPORTANT: Robust TMDB search parsing
# Supports BOTH API shapes:
# 1) raw TMDB: {"results":[{id,title,poster_path,...}]}
# 2) list cards: [{tmdb_id,title,poster_url,...}]
# =============================
def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    """
    Returns:
      suggestions: list[(label, tmdb_id)]
      cards: list[{tmdb_id,title,poster_url}]
    """
    keyword_l = keyword.strip().lower()

    # A) If API returns dict with 'results'
    if isinstance(data, dict) and "results" in data:
        raw = data.get("results") or []
        raw_items = []
        for m in raw:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            poster_path = m.get("poster_path")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                    "release_date": m.get("release_date", ""),
                    "rating": round(float(m.get("vote_average") or 0), 1),
                    "overview": (m.get("overview") or "").lower(),
                }
            )

    # B) If API returns already as list
    elif isinstance(data, list):
        raw_items = []
        for m in data:
            # might be {tmdb_id,title,poster_url}
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            poster_url = m.get("poster_url")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": poster_url,
                    "release_date": m.get("release_date", ""),
                    "rating": round(float(m.get("vote_average") or 0), 1),
                    "overview": (m.get("overview") or "").lower(),
                }
            )
    else:
        return [], []

    # Word-match filtering (contains)
    matched = [x for x in raw_items if keyword_l in x["title"].lower()]

    # If nothing matched, fallback to raw list (so never blank)
    final_list = matched if matched else raw_items

    # Suggestions = top 10 labels
    suggestions = []
    for x in final_list[:10]:
        year = (x.get("release_date") or "")[:4]
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    # Cards = top N
    cards = [
        {"tmdb_id": x["tmdb_id"], "title": x["title"], "poster_url": x["poster_url"], "vote_average": x["rating"], "release_date": x["release_date"]}
        for x in final_list[:limit]
    ]
    return suggestions, cards
 
# =============================
# SIDEBAR (clean)
# =============================
with st.sidebar:
    st.markdown("## 🎬 Menu")
    if st.button("🏠 Home"):
        goto_home()

    st.markdown("---")
    st.markdown("### 🏠 Home Feed (only home)")
    home_category = st.selectbox(
        "Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"],
        index=0,
    )
    grid_cols = st.slider("Grid columns", 4, 8, 6)

    

    user_prompt = st.chat_input("Ask AI Assistant...")

    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        q = user_prompt.lower()

        if any(word in q for word in ["how", "work", "ai", "model", "algorithm", "tfidf", "about"]):
            reply = (
                "🧠 **How I Work:** Movie plots and metadata are converted to TF-IDF vectors, "
                "and Cosine Similarity ranks the closest matches. Search a title to open its "
                "details and receive TMDB-backed similar-movie recommendations."
            )
        else:
            data, err = api_get_json("/tmdb/search", params={"query": user_prompt})
            if err or not data:
                reply = (
                    "The search service is temporarily unavailable. Try a movie title or "
                    "a phrase such as *space thriller* in the main search bar."
                )
            else:
                _, cards = parse_tmdb_search_to_cards(data, user_prompt, limit=3)
                if cards:
                    lines = []
                    for card in cards:
                        year = (card.get("release_date") or "")[:4]
                        title = card["title"]
                        rating = card.get("vote_average") or 0
                        suffix = f" ({year})" if year else ""
                        rating_text = f" — ⭐ {float(rating):.1f}" if float(rating) > 0 else ""
                        lines.append(f"🎬 **{title}{suffix}**{rating_text}")
                    reply = "Here are useful matches:\n\n" + "\n\n".join(lines)
                    reply += "\n\nOpen any result in the main search area for full details."
                else:
                    reply = (
                        "I couldn't find a strong match. Try a specific title or a clearer vibe, "
                        "such as *time travel sci-fi* or *funny superhero adventure*."
                    )

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()
# =============================
# HEADER
# =============================
st.title("🎬 Movie Recommender")
st.markdown(
    "<div class='small-muted'>Type keyword → dropdown suggestions + matching results → open → details + recommendations</div>",
    unsafe_allow_html=True,
)
st.divider()

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    typed = st.text_input(
        "Search by movie title (keyword)", placeholder="Type: avenger, batman, love..."
    )

    st.divider()

    # SEARCH MODE (Autocomplete + word-match results)
    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters for suggestions.")
        else:
            data, err = api_get_json("/tmdb/search", params={"query": typed.strip()})

            if err or data is None:
                st.error(f"Search failed: {err}")
            else:
                suggestions, cards = parse_tmdb_search_to_cards(
                    data, typed.strip(), limit=24
                )

                # Dropdown
                if suggestions:
                    labels = ["-- Select a movie --"] + [s[0] for s in suggestions]
                    selected = st.selectbox("Suggestions", labels, index=0)

                    if selected != "-- Select a movie --":
                        # map label -> id
                        label_to_id = {s[0]: s[1] for s in suggestions}
                        goto_details(label_to_id[selected])
                else:
                    st.info("No suggestions found. Try another keyword.")

                st.markdown("### Results")
                poster_grid(cards, cols=grid_cols, key_prefix="search_results")

        st.stop()

    # HOME FEED MODE
    st.markdown(f"### 🏠 Home — {home_category.replace('_',' ').title()}")

    home_cards, err = api_get_json(
        "/home", params={"category": home_category, "limit": 24}
    )
    if err or not home_cards:
        st.error(f"Home feed failed: {err or 'Unknown error'}")
        st.stop()

    poster_grid(home_cards, cols=grid_cols, key_prefix="home_feed")

# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    components.html("<script>window.parent.document.querySelector('section.main').scrollTo(0, 0);</script>", height=0)
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("← Back to Home"):
            goto_home()
        st.stop()

    # Top bar
    a, b = st.columns([3, 1])
    with a:
        st.markdown("### 📄 Movie Details")
    with b:
        if st.button("← Back to Home"):
            goto_home()

    # Details (your FastAPI safe route)
    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    # Layout: Poster LEFT, Details RIGHT
    left, right = st.columns([1, 2.4], gap="large")

    with left:
        
        if data.get("poster_url"):
            st.image(data["poster_url"], width="stretch")
        else:
            st.write("🖼️ No poster")
    

    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"## {data.get('title','')}")
        release = data.get("release_date") or "-"
        genres = ", ".join([g["name"] for g in data.get("genres", [])]) or "-"
        st.markdown(
            f"<div class='small-muted'>Release: {release}</div>", unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='small-muted'>Genres: {genres}</div>", unsafe_allow_html=True
        )
        rating = data.get("vote_average", 0)
        votes = data.get("vote_count", 0)
        if rating and rating > 0:
            st.markdown(
                f"<div class='small-muted'>⭐ Rating: {rating:.1f} / 10 ({votes:,} votes)</div>",
                unsafe_allow_html=True,
            )
        st.markdown("---")
        st.markdown("### Overview")
        st.write(data.get("overview") or "No overview available.")
        st.markdown("</div>", unsafe_allow_html=True)
        platforms = get_watch_providers(st.session_state.selected_tmdb_id, country="IN")
        if platforms:
            st.success(f"📺 **Available on:** {', '.join(platforms)}")
        else:
            st.info("📺 Streaming platform not listed for India.")
    if data.get("backdrop_url"):
        st.markdown("#### Backdrop")
        st.image(data["backdrop_url"], width="stretch")

    st.divider()
    st.markdown("### ✅ Recommendations")

    # Recommendations (TF-IDF + Genre) via your bundle endpoint
    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json(
            "/movie/search",
            params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
        )

        if not err2 and bundle:
            st.markdown("#### 🔎 Similar Movies (TF-IDF)")
            poster_grid(
                to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")),
                cols=grid_cols,
                key_prefix="details_tfidf",
            )

            st.markdown("#### 🎭 More Like This (Genre)")
            poster_grid(
                bundle.get("genre_recommendations", []),
                cols=grid_cols,
                key_prefix="details_genre",
            )
        else:
            st.info("Showing Genre recommendations (fallback).")
            genre_only, err3 = api_get_json(
                "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
            )
            if not err3 and genre_only:
                poster_grid(
                    genre_only, cols=grid_cols, key_prefix="details_genre_fallback"
                )
            else:
                st.warning("No recommendations available right now.")
    else:
        st.warning("No title available to compute recommendations.")
