"""
app.py
------
Streamlit front-end for the CodeAlpha Language Translation Tool.

Run with:
    streamlit run app.py

The heavy translation logic lives in ``translator_service.py`` so this file
stays focused on the user interface.
"""

import streamlit as st

from translator_service import (
    LANGUAGES,
    SOURCE_LANGUAGES,
    TranslationError,
    azure_configured,
    translate_text,
)


def main():
    st.set_page_config(
        page_title="Language Translation Tool",
        page_icon="🌐",
        layout="centered",
    )

    st.title("🌐 Language Translation Tool")
    st.write(
        "Translate text between many languages. By default this demo uses the "
        "free deep-translator (Google) backend. If Azure Translator credentials "
        "are configured, it automatically switches to Microsoft Azure Translator."
    )

    # -------------------------------------------------------------------
    # Sidebar: explain the two backends and how to switch.
    # -------------------------------------------------------------------
    with st.sidebar:
        st.header("Backend")
        if azure_configured():
            st.success("Azure Translator is configured and active.")
        else:
            st.info("Using the free deep-translator (Google) demo backend.")

        st.markdown(
            "**How to switch to Azure Translator**\n\n"
            "Set these environment variables (for example in a `.env` file):\n\n"
            "- `AZURE_TRANSLATOR_KEY`\n"
            "- `AZURE_TRANSLATOR_REGION`\n"
            "- `AZURE_TRANSLATOR_ENDPOINT`\n\n"
            "When all three are set, the app uses Azure automatically. "
            "Otherwise the free demo backend is used."
        )
        st.caption(
            "Security note: no API keys are stored in the code. Secrets are read "
            "from environment variables / a gitignored .env file only."
        )

    # -------------------------------------------------------------------
    # Input area
    # -------------------------------------------------------------------
    input_text = st.text_area(
        "Text to translate",
        height=160,
        placeholder="Type or paste the text you want to translate...",
    )

    col1, col2 = st.columns(2)

    with col1:
        source_name = st.selectbox(
            "From (source language)",
            options=list(SOURCE_LANGUAGES.keys()),
            index=0,  # 'Auto Detect' is first in SOURCE_LANGUAGES.
        )

    with col2:
        target_names = list(LANGUAGES.keys())
        # Default the target language to Hindi when available.
        default_target_index = (
            target_names.index("Hindi") if "Hindi" in target_names else 0
        )
        target_name = st.selectbox(
            "To (target language)",
            options=target_names,
            index=default_target_index,
        )

    translate_clicked = st.button("Translate", type="primary")

    # -------------------------------------------------------------------
    # Handle the translate action. The whole handler is wrapped so the app
    # never crashes with a raw traceback.
    # -------------------------------------------------------------------
    if translate_clicked:
        try:
            # Friendly validation before doing any work.
            if not input_text or not input_text.strip():
                st.error("Please enter some text to translate.")
                return

            source_code = SOURCE_LANGUAGES[source_name]
            target_code = LANGUAGES[target_name]

            with st.spinner("Translating..."):
                result = translate_text(input_text, source_code, target_code)

            st.subheader("Translation")
            # A read-only text area is copy-friendly for the user.
            st.text_area(
                "Result",
                value=result["translated"],
                height=160,
            )

            # Small caption noting which engine was used and the detected
            # source language (only Azure can report detection).
            engine = result.get("engine")
            if engine == "azure":
                engine_label = "Microsoft Azure Translator"
            else:
                engine_label = "deep-translator (Google) demo backend"

            caption = f"Engine used: {engine_label}."
            detected = result.get("detected_source")
            if detected:
                caption += f" Detected source language: {detected}."
            st.caption(caption)

        except TranslationError as exc:
            # Expected, friendly translation errors.
            st.error(str(exc))
        except Exception as exc:  # noqa: BLE001 - last-resort safety net
            # Unexpected errors: still show a friendly message, never crash.
            st.error(f"An unexpected error occurred: {exc}")


if __name__ == "__main__":
    main()
