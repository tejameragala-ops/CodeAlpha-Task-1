import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
import os


# Page configuration
st.set_page_config(
    page_title="AI Language Translation Tool",
    page_icon="🌐",
    layout="centered"
)


# Language dictionary
languages = {
    "Auto Detect": "auto",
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


# Title
st.title("🌐 AI Language Translation Tool")

st.write(
    "Translate text between multiple languages using "
    "an AI-powered translation service."
)

st.divider()


# Language selection
col1, col2 = st.columns(2)

with col1:
    source_language = st.selectbox(
        "Source Language",
        list(languages.keys()),
        index=0
    )

with col2:
    target_languages = [
        language for language in languages.keys()
        if language != "Auto Detect"
    ]

    target_language = st.selectbox(
        "Target Language",
        target_languages,
        index=0
    )


# Text input
user_text = st.text_area(
    "Enter text to translate",
    placeholder="Type or paste your text here...",
    height=180
)


# Translate button
if st.button("🚀 Translate", use_container_width=True):

    if not user_text.strip():
        st.warning("⚠️ Please enter some text to translate.")

    else:
        try:
            source_code = languages[source_language]
            target_code = languages[target_language]

            translator = GoogleTranslator(
                source=source_code,
                target=target_code
            )

            translated_text = translator.translate(user_text)

            st.session_state["translated_text"] = translated_text
            st.session_state["target_code"] = target_code

        except Exception as e:
            st.error("❌ Translation failed. Please check your internet connection.")
            st.error(str(e))


# Display translated text
if "translated_text" in st.session_state:

    st.subheader("✨ Translated Text")

    translated_text = st.session_state["translated_text"]

    st.success(translated_text)

    st.text_area(
        "Copy Translation",
        value=translated_text,
        height=120
    )


    # Text-to-Speech section
    if st.button("🔊 Generate Audio"):

        try:
            audio_file = "translated_audio.mp3"

            tts = gTTS(
                text=translated_text,
                lang=st.session_state["target_code"]
            )

            tts.save(audio_file)

            with open(audio_file, "rb") as file:
                audio_bytes = file.read()

            st.audio(audio_bytes, format="audio/mp3")

            st.download_button(
                label="⬇️ Download Audio",
                data=audio_bytes,
                file_name="translated_audio.mp3",
                mime="audio/mp3"
            )

        except Exception as e:
            st.warning(
                "⚠️ Audio generation is not available "
                "for this selected language."
            )


# Footer
st.divider()

st.caption(
    "Developed by Meragala Teja | "
    "CodeAlpha Artificial Intelligence Internship"
)