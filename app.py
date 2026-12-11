import requests
import streamlit as st
import time 

# =============================
# CONFIG
# =============================
API_BASE = "https://movie-rec-466x.onrender.com" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(
    page_title="🎬 Movie Recommender", page_icon="🎬", layout="wide"
)

if "intro_played" not in st.session_state:
  st.session_state.intro_played = False

if not st.session_state.intro_played:
  intro_placeholder = st.empty()

  intro_css = """
    <style>
    @keyframes splashFade {
        0% { opacity: 1; visibility: visible; }
        82% { opacity: 1; visibility: visible; }
        100% { opacity: 0; visibility: hidden; }
    }
    @keyframes netflixZoom {
        0% { transform: scale(0.5); opacity: 0; letter-spacing: -1px; }
        20% { transform: scale(1); opacity: 1; letter-spacing: 3px; }
        70% { transform: scale(1.1); opacity: 1; letter-spacing: 6px; }
        100% { transform: scale(7); opacity: 0; letter-spacing: 16px; }
    }
    @keyframes streakMove {
        0% { transform: translateY(-100%) scaleY(0.5); opacity: 0; }
        30% { opacity: 0.9; }
        70% { opacity: 0.9; }
        100% { transform: translateY(100%) scaleY(1.5); opacity: 0; }
    }
    .splash-screen {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background: radial-gradient(circle at center, #14081c 0%, #030305 100%);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 999999;
        overflow: hidden;
        animation: splashFade 2.8s ease-in-out forwards;
        pointer-events: none;
    }
    .streaks {
        position: absolute;
        width: 100%;
        height: 100%;
        display: flex;
        justify-content: space-evenly;
        z-index: 1;
    }
    .streak {
        width: 12px;
        height: 120%;
        filter: blur(8px);
        animation: streakMove 2.4s cubic-bezier(0.25, 0.1, 0.25, 1) forwards;
    }
    .s1 { background: linear-gradient(transparent, #ff0055, transparent); animation-delay: 0.1s; }
    .s2 { background: linear-gradient(transparent, #00e5ff, transparent); animation-delay: 0.25s; width: 20px; }
    .s3 { background: linear-gradient(transparent, #ffaa00, transparent); animation-delay: 0.05s; }
    .s4 { background: linear-gradient(transparent, #b829ff, transparent); animation-delay: 0.3s; width: 25px; }
    .s5 { background: linear-gradient(transparent, #00ff88, transparent); animation-delay: 0.15s; }

    .splash-title {
        position: relative;
        z-index: 2;
        background: linear-gradient(90deg, #ff0055, #ffcc00, #00f0ff, #ff0055);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Arial Black', 'Impact', 'Segoe UI', sans-serif;
        font-size: 4rem;
        font-weight: 900;
        text-transform: uppercase;
        text-align: center;
        line-height: 1.1;
        padding: 0 20px;
        animation: netflixZoom 2.8s cubic-bezier(0.25, 0.1, 0.25, 1) forwards;
        filter: drop-shadow(0 0 30px rgba(255, 0, 85, 0.85));
    }
    </style>

    <div class="splash-screen">
        <div class="streaks">
            <div class="streak s1"></div>
            <div class="streak s2"></div>
            <div class="streak s3"></div>
            <div class="streak s4"></div>
            <div class="streak s5"></div>
        </div>
        <div class="splash-title">AI BASED MOVIE<br>RECOMMENDER</div>
    </div>

    <script>
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            const osc1 = ctx.createOscillator();
            const osc2 = ctx.createOscillator();
            const gain = ctx.createGain();

            osc1.type = 'sine';
            osc2.type = 'triangle';
            osc1.frequency.setValueAtTime(110, ctx.currentTime);
            osc1.frequency.exponentialRampToValueAtTime(38, ctx.currentTime + 1.8);
            osc2.frequency.setValueAtTime(165, ctx.currentTime);
            osc2.frequency.exponentialRampToValueAtTime(55, ctx.currentTime + 1.8);

            gain.gain.setValueAtTime(0.01, ctx.currentTime);
            gain.gain.linearRampToValueAtTime(0.5, ctx.currentTime + 0.15);
            gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 2.4);

            osc1.connect(gain);
            osc2.connect(gain);
            gain.connect(ctx.destination);

            osc1.start();
            osc2.start();
            osc1.stop(ctx.currentTime + 2.5);
            osc2.stop(ctx.currentTime + 2.5);
        } catch(e) {}
    </script>
    """

  intro_placeholder.markdown(intro_css, unsafe_allow_html=True)
  time.sleep(2.8)
  intro_placeholder.empty()
  st.session_state.intro_played = True

st.markdown(
    """
<style>
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1400px; }
.small-muted { margin: 0; color: #ffffff; }
</style>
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
                    <div style='color:#facc15; font-size:13px; font-weight:600; margin-top:2px;'>{rating_badge}</div>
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
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if data.get("poster_url"):
            st.image(data["poster_url"], width="stretch")
        else:
            st.write("🖼️ No poster")
        st.markdown("</div>", unsafe_allow_html=True)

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
