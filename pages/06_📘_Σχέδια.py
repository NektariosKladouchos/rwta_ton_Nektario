import streamlit as st
import os
import json
import pandas as pd
import pytz
from supabase import create_client, Client

from subpages.analytics_utils import log_event
# ---------------------------------------------------------
# SUPABASE CONNECTION
# ---------------------------------------------------------
SUPABASE_URL = st.secrets["supabase"]["url"]
SUPABASE_KEY = st.secrets["supabase"]["key"]
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def convert_utc_to_greece(ts):
    try:
        greece = pytz.timezone("Europe/Athens")
        return pd.to_datetime(ts).tz_convert(greece)
    except:
        return ts

# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="📘 Τεχνικά Σχέδια",
    page_icon="📘",
    layout="wide"
)

# ---------------------------------------------------------
# ADMIN LOGIN (όπως στο Forum)
# ---------------------------------------------------------
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

st.sidebar.title("🔒 Admin Login")
admin_password = st.sidebar.text_input("Password", type="password")

if admin_password == "geyer123":
    st.session_state.is_admin = True

is_admin = st.session_state.is_admin

# ---------------------------------------------------------
# ADMIN BADGE
# ---------------------------------------------------------
if is_admin:
    st.markdown("""
        <div style="
            position: fixed;
            top: 15px;
            right: 20px;
            background-color: #0b3c26;
            color: white;
            padding: 8px 15px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
            box-shadow: 0px 0px 10px rgba(0,0,0,0.3);
            z-index: 9999;
        ">
            🟢 Admin Mode ενεργό
        </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
st.markdown("""
<style>

.stApp{
    background-color:#f8fafc;
}

[data-testid="stSidebar"] {
    background:#ffffff;
    border-right:1px solid #e5e7eb;
    padding-top:20px;
}

[data-testid="stSidebar"] *{
    color:#1f2937 !important;
}

[data-testid="stSidebar"] input{
    background:#ffffff !important;
    color:#111827 !important;
    border-radius:10px !important;
}
h3{
    text-align:center;
    color:#008c95 !important;
    letter-spacing:4px;
}

h1{
    text-align:center !important;
}

p{
    text-align:center;
}
</style>
""", unsafe_allow_html=True)
# PAGE TITLE
st.markdown("### GEYER SMART")

st.title("📘 Τεχνικά Σχέδια")

st.caption(
    "Οδηγοί σύνδεσης, προγραμματισμού και εκπαιδευτικό υλικό GEYER Smart Home"
)
st.write("")

st.write("")

# ---------------------------------------------------------
# PATHS
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SXEDIA_DIR = os.path.join(BASE_DIR, "sxedia")
PROGRAMMING_DIR = os.path.join(BASE_DIR, "programming")
LESSONS_DIR = os.path.join(BASE_DIR, "lessons")

# ---------------------------------------------------------
# COUNTERS
# ---------------------------------------------------------
COUNTER_FILE = os.path.join(BASE_DIR, "counters.json")

def load_counters():
    if not os.path.exists(COUNTER_FILE):
        return {}
    with open(COUNTER_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_counters(data):
    with open(COUNTER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

_c = load_counters()
_c["sxedia_total"] = _c.get("sxedia_total", 0) + 1
save_counters(_c)

# ---------------------------------------------------------
# TXT HELPERS
# ---------------------------------------------------------

def load_txt_sections(txt_path, sections):

    data = {key: "" for key in sections}

    if not os.path.exists(txt_path):
        return data

    section = None

    with open(txt_path, "r", encoding="utf-8") as f:

        for line in f:

            line = line.rstrip("\n")
            low = line.strip().lower()

            if low in [f"[{s}]" for s in sections]:

                section = low.strip("[]")
                continue

            if section:
                data[section] += line + "\n"

    return data


def load_sxedio_txt(txt_path):

    return load_txt_sections(
        txt_path,
        [
            "title",
            "description",
            "electrician",
            "customer"
        ]
    )


def load_lesson_or_program_txt(txt_path):

    return load_txt_sections(
        txt_path,
        [
            "title",
            "learning",
            "description",
            "video"
        ]
    )

# ---------------------------------------------------------
# SCREENSHOT LOADER
# ---------------------------------------------------------
def load_screenshots(folder):
    if not os.path.exists(folder):
        return []

    valid_ext = (".png", ".jpg", ".jpeg")
    images = [
        f for f in os.listdir(folder)
        if f.lower().endswith(valid_ext) and not f.startswith(".")
    ]

    if not images:
        return []

    images = sorted(images)
    items = []

    for img in images:
        base, _ = os.path.splitext(img)
        img_path = os.path.join(folder, img)
        txt_path = os.path.join(folder, base + ".txt")

        if not os.path.exists(txt_path):
            continue

        try:
            with open(txt_path, "r", encoding="utf-8") as f:
                caption = f.read().strip()
        except:
            caption = ""

        items.append({"img": img_path, "caption": caption})

    return items

# ---------------------------------------------------------
# CAROUSEL — Streamlit elements + 1 μικρό CSS snippet
# (μόνο για το χρώμα του caption — το Streamlit δεν έχει
# έτοιμο χρωματιστό κουτί)
# ---------------------------------------------------------
import streamlit as st
from PIL import Image

_caption_css_injected = False


def inject_caption_css():
    """Μικρό CSS (μόνο 1 φορά) για το κουτί του caption:
    petrol φόντο (#006f77), άσπρα γράμματα, στρογγυλεμένες γωνίες.
    Δουλεύει με το st.container(key="...") του Streamlit >= 1.39,
    που παράγει την κλάση .st-key-<key>."""

    global _caption_css_injected

    if _caption_css_injected:
        return

    st.markdown(
        """
        <style>
        .st-key-carousel_caption {
            background: #006f77;
            border-radius: 12px;
            padding: 16px 20px;
            margin-top: 10px;
            margin-bottom: 15px;
        }
        .st-key-carousel_caption * {
            color: white !important;
            text-align: center;
            font-size: 16px;
            font-weight: 500;
            line-height: 1.5;
            margin-bottom: 0;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    _caption_css_injected = True


def load_fit_image(img_path, max_height):
    """Ανοίγει την εικόνα και τη μικραίνει ώστε να χωράει
    ΠΑΝΤΑ μέσα στο ίδιο κουτί (max_width x max_height).
    Όλες οι εικόνες εμφανίζονται έτσι στο ίδιο μέγεθος."""

    try:
        img = Image.open(img_path)
        img = img.convert("RGB")
    except Exception:
        return None

    max_width = int(max_height * 1.8)

    w, h = img.size
    scale = min(max_width / w, max_height / h, 1.0)

    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))

    return img.resize((new_w, new_h), Image.LANCZOS)


def render_carousel(title, items, key_prefix, max_height=430):

    if not items:
        return

    st.markdown(f"### {title}")

    state_key = f"{key_prefix}_step"

    if state_key not in st.session_state:
        st.session_state[state_key] = 1

    idx = st.session_state[state_key]

    # ==========================================
    # STEP TITLE
    # ==========================================

    st.markdown(f"### Βήμα {idx} από {len(items)}")
    st.progress(idx / len(items))

    # ==========================================
    # NAVIGATION
    # ==========================================

    col_left, col_center, col_right = st.columns([2, 1, 2])

    with col_left:

        if st.button(
            "⬅ Προηγούμενο",
            key=f"{key_prefix}_prev",
            disabled=(idx == 1),
            use_container_width=True
        ):
            st.session_state[state_key] -= 1
            st.rerun()

    with col_center:

        if st.button(
            "🏠 Αρχή",
            key=f"{key_prefix}_home",
            use_container_width=True
        ):
            st.session_state[state_key] = 1
            st.rerun()

    with col_right:

        if st.button(
            "Επόμενο ➡",
            key=f"{key_prefix}_next",
            disabled=(idx == len(items)),
            use_container_width=True
        ):
            st.session_state[state_key] += 1
            st.rerun()

    # ==========================================
    # ΜΠΑΡΑ ΜΕΤΑΒΑΣΗΣ (jump σε οποιοδήποτε βήμα)
    # ==========================================

    st.select_slider(
        "Μετάβαση σε βήμα:",
        options=list(range(1, len(items) + 1)),
        key=state_key
    )

    item = items[st.session_state[state_key] - 1]

    st.write("")

    # ==========================================
    # IMAGE (σταθερό μέγεθος)
    # ==========================================

    fitted = load_fit_image(item["img"], max_height)

    if fitted is not None:
        st.image(fitted)
    else:
        st.warning("⚠️ Δεν βρέθηκε η εικόνα του βήματος.")

    # ==========================================
    # CAPTION (petrol κουτί, άσπρα γράμματα,
    # στρογγυλεμένες γωνίες — αμέσως κάτω, πάντα ορατό)
    # ==========================================

    if item["caption"]:

        inject_caption_css()

        with st.container(key="carousel_caption"):
            st.write(item["caption"])

    # ==========================================
    # ΜΕΓΕΘΥΝΣΗ (προαιρετική)
    # ==========================================

    with st.expander("🔍 Μεγέθυνση εικόνας"):

        big = load_fit_image(item["img"], max_height=900)

        if big is not None:
            st.image(big)
        else:
            st.image(item["img"])

# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "🔌 Σχέδια Σύνδεσης",
    "⚙️ Τρόποι Προγραμματισμού",
    "🎓 Μαθήματα"
])

# ---------------------------------------------------------
# TAB 1 — ΣΧΕΔΙΑ ΣΥΝΔΕΣΗΣ
# ---------------------------------------------------------
with tab1:

    log_event("sxedia", "open_tab", extra="sxedia_syndesis")

    _c = load_counters()
    _c["sxedia_sxedia"] = _c.get("sxedia_sxedia", 0) + 1
    save_counters(_c)

    st.subheader("🔌 Σχέδια Σύνδεσης")

    categories = {
        "Φωτισμός": "fotismos",
        "Μοτέρ Σκίασης": "moter_skiasis",
        "HVAC": "hvac",
        "Ζεστά Νερά": "znx",
        "Συναγερμός": "synagermos",
        "Αισθητήρες": "aisthitires",
        "Σενάρια": "senaria",
        "Μετρητές": "metrites",
        "Άλλα": "alla"
    }

    cat_choice = st.selectbox(
        "Επιλέξτε κατηγορία σχεδίων:",
        list(categories.keys())
    )

    log_event("sxedia", "open_category", extra=cat_choice)

    folder = os.path.join(
        SXEDIA_DIR,
        categories[cat_choice]
    )

    st.write("---")

    if not os.path.exists(folder):
        st.warning("⚠️ Ο φάκελος δεν υπάρχει ακόμα.")
        st.stop()

    files = [
        f for f in os.listdir(folder)
        if f.lower().endswith(
            (".png", ".jpg", ".jpeg")
        )
    ]

    if not files:
        st.info("ℹ️ Δεν υπάρχουν σχέδια.")
        st.stop()

    choice = st.selectbox(
        "Επιλέξτε σχέδιο:",
        files
    )

    log_event(
        "sxedia",
        "open_design",
        extra=choice
    )

    txt_name = choice.rsplit(".", 1)[0] + ".txt"
    txt_path = os.path.join(folder, txt_name)

    info = load_sxedio_txt(txt_path)

    clean_title = (
        choice.rsplit(".", 1)[0]
        .replace("_", " ")
        .title()
    )

    img_path = os.path.join(folder, choice)

    st.write("---")

    st.subheader(f"📘 {clean_title}")

    st.image(
        img_path,
        use_container_width=True
    )

    with st.expander(
        "📝 Γρήγορη Επεξήγηση",
        expanded=True
    ):
        st.write(
            info["description"]
            if info["description"]
            else "Δεν υπάρχει περιγραφή."
        )

    with st.expander(
        "⚠️ Τι πρέπει να προσέξει ο ηλεκτρολόγος"
    ):
        st.write(
            info["electrician"]
            if info["electrician"]
            else "Δεν υπάρχουν παρατηρήσεις."
        )

    with st.expander(
        "⭐ Τι κερδίζει ο πελάτης"
    ):
        st.write(
            info["customer"]
            if info["customer"]
            else "Δεν υπάρχουν οφέλη."
        )
# ---------------------------------------------------------
# TAB 2 — ΤΡΟΠΟΙ ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΥ
# ---------------------------------------------------------
with tab2:

    log_event("sxedia", "open_tab", extra="programming")

    _c = load_counters()
    _c["sxedia_programming"] = _c.get("sxedia_programming", 0) + 1
    save_counters(_c)

    st.subheader("⚙️ Μαθήματα Προγραμματισμού")

    st.caption(
        "Βήμα προς βήμα εκπαίδευση για τη σύνδεση, "
        "παραμετροποίηση και τον προγραμματισμό συστημάτων "
        "GEYER Smart Home."
    )

    #st.write("")

    if not os.path.exists(PROGRAMMING_DIR):

        st.info("ℹ️ Δεν υπάρχει φάκελος 'programming'.")

    else:

        entries = [
            d for d in os.listdir(PROGRAMMING_DIR)
            if os.path.isdir(
                os.path.join(PROGRAMMING_DIR, d)
            )
        ]

        entries = sorted(entries)

        if not entries:

            st.info("ℹ️ Δεν υπάρχουν διαδικασίες.")

        else:

            choice_prog = st.selectbox(
                "Επιλέξτε διαδικασία:",
                entries,
                format_func=lambda x: x.replace(
                    "_",
                    " "
                ).title()
            )

            log_event(
                "sxedia",
                "open_programming",
                extra=choice_prog
            )

            prog_folder = os.path.join(
                PROGRAMMING_DIR,
                choice_prog
            )

            main_txt = os.path.join(
                prog_folder,
                f"{choice_prog}.txt"
            )

            data = load_lesson_or_program_txt(
                main_txt
            )

            title_text = (
                data["title"]
                if data["title"]
                else choice_prog.replace(
                    "_",
                    " "
                ).title()
            )

            description_text = (
                data["description"]
                if data["description"]
                else "Δεν υπάρχει περιγραφή."
            )

            learning_text = (
                data["learning"].strip()
                if data["learning"]
                else ""
            )

            #st.write("")

            st.markdown(
                f"### 📘 {title_text}"
            )

            #st.write("")

            # -------------------------------------------------
            # ΠΕΡΙΓΡΑΦΗ
            # -------------------------------------------------

            with st.expander(
                "📝 Περιγραφή Διαδικασίας",
                expanded=False
            ):
                st.write(description_text)

            # -------------------------------------------------
            # ΤΙ ΘΑ ΜΑΘΕΤΕ
            # -------------------------------------------------

            if learning_text:

                with st.expander(
                    "✅ Τι θα μάθετε",
                    expanded=False
                ):

                    for line in learning_text.splitlines():

                        line = line.strip()

                        if line:
                            st.markdown(f"• {line}")

            #st.write("---")

            # -------------------------------------------------
            # SCREENSHOTS
            # -------------------------------------------------

            mobile_folder = os.path.join(
                prog_folder,
                "mobile"
            )

            pc_folder = os.path.join(
                prog_folder,
                "pc"
            )

            mobile_items = load_screenshots(
                mobile_folder
            )

            pc_items = load_screenshots(
                pc_folder
            )

            if mobile_items:

                render_carousel(
                    "📱 Screens από κινητό",
                    mobile_items,
                    key_prefix=f"{choice_prog}_mobile"
                )

            if pc_items:

                render_carousel(
                    "💻 Screens από υπολογιστή",
                    pc_items,
                    key_prefix=f"{choice_prog}_pc"
                )
# ---------------------------------------------------------
# TAB 3 — ΜΑΘΗΜΑΤΑ
# ---------------------------------------------------------
with tab3:

    log_event("sxedia", "open_tab", extra="lessons")

    _c = load_counters()
    _c["sxedia_lessons"] = _c.get("sxedia_lessons", 0) + 1
    save_counters(_c)

    st.subheader("🎓 Μαθήματα")

    if not os.path.exists(LESSONS_DIR):
        st.info("ℹ️ Δεν υπάρχει φάκελος 'lessons'")

    else:

        entries = [
            d
            for d in os.listdir(LESSONS_DIR)
            if os.path.isdir(
                os.path.join(LESSONS_DIR, d)
            )
        ]

        entries = sorted(entries)

        if not entries:
            st.info("ℹ️ Δεν υπάρχουν μαθήματα")

        else:

            choice_lesson = st.selectbox(
                "Επιλέξτε μάθημα:",
                entries,
                format_func=lambda x: x.replace("_", " ").title()
            )

            log_event(
                "sxedia",
                "open_lesson",
                extra=choice_lesson
            )

            lesson_folder = os.path.join(
                LESSONS_DIR,
                choice_lesson
            )

            main_txt = os.path.join(
                lesson_folder,
                f"{choice_lesson}.txt"
            )

            data = load_lesson_or_program_txt(main_txt)

            with st.expander(
                "📘 Τίτλος Μαθήματος",
                expanded=True
            ):
                st.write(
                    data["title"]
                    if data["title"]
                    else choice_lesson.replace("_", " ").title()
                )

            with st.expander(
                "📝 Περιγραφή"
            ):
                st.write(
                    data["description"]
                    if data["description"]
                    else "Δεν υπάρχει περιγραφή."
                )

            video_url = data["video"].strip()

            if video_url:

                st.subheader("🎬 Βίντεο YouTube")

                st.video(video_url)

            st.write("---")

            mobile_folder = os.path.join(
                lesson_folder,
                "mobile"
            )

            pc_folder = os.path.join(
                lesson_folder,
                "pc"
            )

            mobile_items = load_screenshots(
                mobile_folder
            )

            pc_items = load_screenshots(
                pc_folder
            )

            # if mobile_items:
            #     render_carousel(
            #         "📱 Screens από κινητό",
            #         mobile_items,
            #         key_prefix=f"{choice_lesson}_mobile"
            #     )

            # if pc_items:
            #     render_carousel(
            #         "💻 Screens από υπολογιστή",
            #         pc_items,
            #         key_prefix=f"{choice_lesson}_pc"
            #     )
# ---------------------------------------------------------
# ADMIN ANALYTICS
# ---------------------------------------------------------
if is_admin:
    st.write("---")
    st.subheader("📊 Analytics Σχεδίων (Admin Only)")

    try:
        result = supabase.table("analytics").select("*").eq("page", "sxedia").order("id", desc=True).execute()

        if result.data:
            df = pd.DataFrame(result.data)
            df["timestamp"] = df["timestamp"].apply(convert_utc_to_greece)
            st.dataframe(df)
        else:
            st.info("Δεν υπάρχουν ακόμα δεδομένα.")
    except Exception as e:
        st.error(f"Σφάλμα φόρτωσης analytics: {e}")
