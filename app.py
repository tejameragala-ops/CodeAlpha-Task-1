
import html
import requests
import streamlit as st
from gtts import gTTS

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Language Translator",
    page_icon="🌐",
    layout="centered"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.main {
    max-width: 900px;
    margin: auto;
}
.hero {
    text-align: center;
    padding: 20px 0;
}
.hero h1 {
    font-size: 36px;
    font-weight: 800;
}
.hero p {
    color: #9CA3AF;
    font-size: 16px;
}
.stButton button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LANGUAGE OPTIONS ----------------

languages = {
    "Auto Detect": "autodetect",
    "English": "en",
    "Telugu": "te",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese": "zh-CN",
    "Arabic": "ar",
    "Russian": "ru"
}

API_URL = "https://api.mymemory.translated.net/get"


# ---------------- TRANSLATION FUNCTION ----------------

def split_text(text, max_bytes=450):
    """Split long text into smaller UTF-8-safe chunks."""
    chunks = []
    remaining = text.strip()

    while remaining:
        if len(remaining.encode("utf-8")) <= max_bytes:
            chunks.append(remaining)
            break

        piece = remaining

        while len(piece.encode("utf-8")) > max_bytes:
            piece = piece[:-1]

        boundary = piece.rfind(" ")

        if boundary > 0:
            piece = piece[:boundary]

        if not piece:
            raise ValueError("Unable to split the text safely.")

        chunks.append(piece)
        remaining = remaining[len(piece):].strip()

    return chunks


def translate_text(text, source, target):
    translated_parts = []

    for chunk in split_text(text):
        response = requests.get(
            API_URL,
            params={
                "q": chunk,
                "langpair": f"{source}|{target}"
            },
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        if result.get("responseStatus") != 200:
            raise RuntimeError(
                result.get("responseDetails", "Translation service unavailable.")
            )

        translated = result.get("responseData", {}).get(
            "translatedText", ""
        )

        if not translated:
            raise RuntimeError("No translated text was returned.")

        translated_parts.append(html.unescape(translated))

    return " ".join(translated_parts)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🌐 AI Language Translator</h1>
    <p>Break language barriers with simple and fast translation.</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ---------------- LANGUAGE SELECTION ----------------

col1, col2 = st.columns(2)

with col1:
    source_language = st.selectbox(
        "🌍 Translate From",
        list(languages.keys())
    )

with col2:
    target_language = st.selectbox(
        "🎯 Translate To",
        [x for x in languages if x != "Auto Detect"],
        index=0
    )

# ---------------- TEXT INPUT ----------------

user_text = st.text_area(
    "Enter your text",
    placeholder="Type something you want to translate...",
    height=180
)

st.caption(f"Characters entered: {len(user_text)}")

# ---------------- TRANSLATE BUTTON ----------------

if st.button("🚀 Translate Now", use_container_width=True):

    if not user_text.strip():
        st.warning("Please enter some text first.")

    else:
        source_code = languages[source_language]
        target_code = languages[target_language]

        if source_code == target_code:
            st.warning("Please select two different languages.")

        else:
            try:
                with st.spinner("Translating your text..."):

                    translated_text = translate_text(
                        user_text,
                        source_code,
                        target_code
                    )

                st.session_state["translated_text"] = translated_text
                st.session_state["target_code"] = target_code

                st.success("Translation completed successfully!")

            except Exception as error:
                st.session_state.pop("translated_text", None)
                st.error(f"Translation failed: {error}")
                st.info(
                    "The free translation service has usage limits. "
                    "Please try again later if its quota is exhausted."
                )

# ---------------- TRANSLATION RESULT ----------------

if st.session_state.get("translated_text"):

    st.divider()
    st.subheader("✨ Translated Result")

    translated_text = st.session_state["translated_text"]

    st.text_area(
        "Your translated text",
        value=translated_text,
        height=150
    )

    st.download_button(
        "⬇️ Download Translation",
        data=translated_text,
        file_name="translated_text.txt",
        mime="text/plain",
        use_container_width=True
    )

    # ---------------- TEXT TO SPEECH ----------------

    st.subheader("🔊 Listen to Translation")

    if st.button("Generate Audio", use_container_width=True):

        try:
            with st.spinner("Generating audio..."):

                audio = gTTS(
                    text=translated_text,
                    lang=st.session_state["target_code"]
                )

                audio.save("translated_audio.mp3")

                with open("translated_audio.mp3", "rb") as file:
                    audio_bytes = file.read()

            st.audio(audio_bytes, format="audio/mpeg")

            st.download_button(
                "⬇️ Download Audio",
                data=audio_bytes,
                file_name="translated_audio.mp3",
                mime="audio/mpeg",
                use_container_width=True
            )

        except Exception:
            st.warning(
                "Audio is unavailable for this language "
                "or the audio service is temporarily unavailable."
            )

# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div style="text-align:center; color:gray;">
    Developed by Meragala Teja<br>
    CodeAlpha Artificial Intelligence Internship
</div>
""", unsafe_allow_html=True)

st.caption("Powered by Streamlit, MyMemory Translation API and gTTS.")
