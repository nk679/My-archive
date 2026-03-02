import streamlit as st
import json
import datetime
import random

# --- 1. PREMIUM INTERFACE SETUP ---
st.set_page_config(page_title="Nexus Archive", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0A0C10; color: #E6EDF3; font-family: 'Inter', sans-serif; }
    
    /* Stats Banner */
    .stats-container {
        background: #161B22;
        border: 1px solid #30363D;
        border-radius: 12px; padding: 20px; margin-bottom: 30px;
    }
    
    /* Premium Book Cards */
    .book-card {
        background: #0D1117;
        border: 1px solid #30363D;
        border-radius: 12px;
        padding: 20px; margin-bottom: 20px;
    }

    /* Labels & Badges */
    .romance-label {
        padding: 2px 10px; border-radius: 4px; font-size: 11px;
        background: rgba(255, 105, 180, 0.1); color: #FF69B4; border: 1px solid #FF69B4;
    }
    
    .char-label { font-size: 0.9rem; margin-top: 8px; }
    .ml-text { color: #58A6FF; font-weight: 600; }
    .fl-text { color: #FF69B4; font-weight: 600; }
    
    .quote-box {
        background: #161B22; border-left: 4px solid #8957E5;
        padding: 12px; margin: 8px 0; border-radius: 4px; font-style: italic;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. DATA INITIALIZATION ---
if 'library' not in st.session_state:
    st.session_state.library = []

# --- 3. DATA TRANSFER SYSTEM (SIDEBAR) ---
with st.sidebar:
    st.title("💾 System Maintenance")
    st.write("Export your data here to move it to another device.")
    
    # Export Data
    if st.session_state.library:
        data_string = json.dumps(st.session_state.library, indent=2)
        st.download_button(
            label="📥 Download Library File",
            data=data_string,
            file_name=f"nexus_archive_{datetime.date.today()}.json",
            mime="application/json",
            use_container_width=True
        )
    
    st.divider()
    
    # Import Data
    uploaded_file = st.file_uploader("📤 Upload Library File", type="json")
    if uploaded_file is not None:
        try:
            imported_data = json.load(uploaded_file)
            if st.button("Confirm & Restore Data", use_container_width=True):
                st.session_state.library = imported_data
                st.success("Archive Restored!")
                st.rerun()
        except:
            st.error("Invalid Archive File.")

# --- 4. CORE LOGIC FUNCTIONS ---
def get_recommendation(data):
    pool = [n for n in data if n['rating'] >= 4 and n['status'] != "Dropped"]
    if pool:
        pick = random.choice(pool)
        st.success(f"🎲 **Recommendation:** You should read **{pick['title']}**! (Currently at Ch. {pick['last_ch']})")
    else:
        st.info("Archive more 4+ star books for recommendations.")

def render_stats(data):
    total_ch = sum(n['last_ch'] for n in data)
    avg_rating = sum(n['rating'] for n in data) / len(data) if data else 0
    st.markdown("<div class='stats-container'>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.5])
    c1.metric("Total Works", len(data))
    c2.metric("Chapters Read", f"{total_ch:,}")
    c3.metric("Avg Rating", f"{avg_rating:.1f}")
    with c4:
        if st.button("🔮 Get Random Recommendation", use_container_width=True):
            get_recommendation(data)
    st.markdown("</div>", unsafe_allow_html=True)

# --- 5. MAIN NAVIGATION ---
if 'view_mode' not in st.session_state:
    st.markdown("<h1 style='text-align: center; margin-top: 50px;'>NEXUS ARCHIVE</h1>", unsafe_allow_html=True)
    col_n, col_m = st.columns(2)
    if col_n.button("📖 NOVELS", use_container_width=True): st.session_state.view_mode = "Novel"; st.rerun()
    if col_m.button("🎨 MANGA", use_container_width=True): st.session_state.view_mode = "Manga"; st.rerun()
else:
    mode = st.session_state.view_mode
    if st.sidebar.button("🏠 Exit to Menu", use_container_width=True):
        del st.session_state.view_mode; st.rerun()

    current_list = [n for n in st.session_state.library if n['type'] == mode]
    st.title(f"{mode} Vault")
    render_stats(current_list)

    # Search & Filter
    f1, f2 = st.columns(2)
    with f1: search_q = st.text_input("🔍 Search Title, Author, or Lead", "").lower()
    with f2:
        tags = sorted(list(set([t for n in current_list for t in n.get('tags', [])])))
        sel_tags = st.multiselect("🏷️ Filter Tags", tags)

    tabs = st.tabs(["📚 Bookshelf", "📜 Dao Fragments", "➕ Add New", "🪦 Dropped"])

    # --- TAB 1: BOOKSHELF ---
    with tabs[0]:
        for status in ["Ongoing", "Completed"]:
            shelf = [n for n in current_list if n['status'] == status]
            if shelf:
                st.subheader(status)
                for i, n in enumerate(shelf):
                    # Filter logic
                    if (search_q in n['title'].lower() or search_q in n['author'].lower() or search_q in n.get('ml_name','').lower()) and \
                       (all(t in n['tags'] for t in sel_tags) if sel_tags else True):
                        
                        st.markdown("<div class='book-card'>", unsafe_allow_html=True)
                        c_info, c_ch, c_rate = st.columns([2, 1, 1])
                        with c_info:
                            st.subheader(n['title'])
                            st.markdown(f"<span class='romance-label'>{n.get('romance', 'None')}</span>", unsafe_allow_html=True)
                            st.markdown(f"<div class='char-label'><span class='ml-text'>ML: {n.get('ml_name', '---')}</span> | <span class='fl-text'>FL: {n.get('fl_name', '---')}</span></div>", unsafe_allow_html=True)
                            st.caption(f"Author: {n['author']}")
                        
                        with c_ch:
                            n['last_ch'] = st.number_input("Chapter", value=n['last_ch'], key=f"ch_{n['title']}")
                            quote_input = st.text_input("Save Fragment", key=f"qi_{n['title']}")
                            if st.button("✨ Save Quote", key=f"sq_{n['title']}"):
                                if 'quotes' not in n: n['quotes'] = []
                                n['quotes'].append(quote_input); st.toast("Saved!")

                        with c_rate:
                            n['rating'] = st.select_slider("Rating", options=range(6), value=n['rating'], key=f"rt_{n['title']}")
                            with st.expander("⚙️ Edit Details"):
                                n['status'] = st.selectbox("Status", ["Ongoing", "Completed", "Dropped"], key=f"st_{n['title']}")
                                n['romance'] = st.selectbox("Romance", ["None", "Monogamy", "Slow Burn", "Harem"], key=f"rm_{n['title']}")
                                n['ml_name'] = st.text_input("Male Lead", n.get('ml_name', ''), key=f"ml_{n['title']}")
                                n['fl_name'] = st.text_input("Female Lead", n.get('fl_name', ''), key=f"fl_{n['title']}")
                                n['synopsis'] = st.text_area("Synopsis", n.get('synopsis', ''), key=f"syn_{n['title']}")
                                n['ideas'] = st.text_area("Ideas", n.get('ideas', ''), key=f"id_{n['title']}")

                        st.markdown("</div>", unsafe_allow_html=True)

    # --- TAB 2: QUOTES ---
    with tabs[1]:
        st.header("📜 Global Dao Fragments")
        for n in current_list:
            for q in n.get('quotes', []):
                st.markdown(f"<div class='quote-box'>\"{q}\"<br><small>— {n['title']}</small></div>", unsafe_allow_html=True)

    # --- TAB 3: ADD NEW ---
    with tabs[2]:
        with st.form("add_new"):
            st.subheader("🖋️ Inscribe New Work")
            ca, cb = st.columns(2)
            with ca:
                t_new = st.text_input("Title")
                a_new = st.text_input("Author")
                ml_new = st.text_input("Male Lead")
            with cb:
                fl_new = st.text_input("Female Lead")
                rom_new = st.selectbox("Romance", ["None", "Monogamy", "Slow Burn", "Harem"])
                tag_new = st.text_input("Tags (comma separated)").split(",")
            
            if st.form_submit_button("Add to Archive"):
                st.session_state.library.append({
                    "type": mode, "title": t_new, "author": a_new, "ml_name": ml_new, "fl_name": fl_new,
                    "romance": rom_new, "status": "Ongoing", "rating": 3, "last_ch": 1,
                    "tags": [x.strip() for x in tag_new if x.strip()], "quotes": [], "synopsis": "", "ideas": ""
                })
                st.rerun()

    # --- TAB 4: DROPPED ---
    with tabs[3]:
        for n in [n for n in current_list if n['status'] == "Dropped"]:
            st.error(f"🗑️ Dropped: {n['title']}")
            if st.button("Recover", key=f"rec_{n['title']}"):
                n['status'] = "Ongoing"; st.rerun()