"""
translator_service.py
---------------------
Reusable translation logic for the CodeAlpha Language Translation Tool.

This module contains NO Streamlit code so that it can be unit-tested and
reused from any front-end. It supports two backends:

1. Microsoft Azure Translator (used automatically when the three
   AZURE_TRANSLATOR_* environment variables are configured).
2. deep-translator's free Google backend (used as a zero-config demo default).

Heavy / optional third-party imports (``requests`` and ``deep_translator``)
are done INSIDE the functions that need them, so this module always imports
cleanly even when those packages are not installed.
"""

import os

from dotenv import load_dotenv

# Load variables from a local .env file (if present) into the environment.
# This is a no-op when there is no .env file, so it is safe to call at import.
load_dotenv()


# ---------------------------------------------------------------------------
# Supported languages
# ---------------------------------------------------------------------------
# Human-readable name -> language code understood by both backends.
# These codes work with deep-translator's GoogleTranslator and with the
# Azure Translator REST API.
LANGUAGES = {
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Hindi": "hi",
    "Chinese (Simplified)": "zh-CN",
    "Arabic": "ar",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",
    "Portuguese": "pt",
    "Italian": "it",
    "Dutch": "nl",
    "Turkish": "tr",
    "Bengali": "bn",
    "Urdu": "ur",
    "Tamil": "ta",
    "Telugu": "te",
    "Gujarati": "gu",
    "Marathi": "mr",
}

# Source languages include everything above PLUS an "Auto Detect" option
# (placed first) that lets the backend detect the input language.
SOURCE_LANGUAGES = {"Auto Detect": "auto", **LANGUAGES}


class TranslationError(Exception):
    """Raised when a translation cannot be completed.

    The message is always user-friendly so the UI layer can show it directly
    with ``st.error(...)`` instead of dumping a raw traceback.
    """


def azure_configured() -> bool:
    """Return True only when all three Azure Translator settings are present.

    We require a non-empty key, region, and endpoint. If any is missing the
    application falls back to the free deep-translator demo backend.
    """
    key = os.getenv("AZURE_TRANSLATOR_KEY", "").strip()
    region = os.getenv("AZURE_TRANSLATOR_REGION", "").strip()
    endpoint = os.getenv("AZURE_TRANSLATOR_ENDPOINT", "").strip()
    return bool(key) and bool(region) and bool(endpoint)


def _translate_with_azure(text, source_code, target_code):
    """Translate using the Azure Translator REST API.

    Returns a dict: {'translated', 'engine', 'detected_source'}.
    Raises TranslationError on any failure.
    """
    # Imported here so the module loads without 'requests' installed.
    import requests

    key = os.getenv("AZURE_TRANSLATOR_KEY", "").strip()
    region = os.getenv("AZURE_TRANSLATOR_REGION", "").strip()
    endpoint = os.getenv("AZURE_TRANSLATOR_ENDPOINT", "").strip().rstrip("/")

    url = endpoint + "/translate"

    # api-version is required; 'to' is the target language. 'from' is only
    # supplied when the user did NOT choose Auto Detect.
    params = {"api-version": "3.0", "to": target_code}
    if source_code and source_code != "auto":
        params["from"] = source_code

    headers = {
        "Ocp-Apim-Subscription-Key": key,
        "Ocp-Apim-Subscription-Region": region,
        "Content-Type": "application/json",
    }

    # The API expects a list of objects, each with a 'Text' field.
    body = [{"Text": text}]

    try:
        response = requests.post(
            url, params=params, headers=headers, json=body, timeout=20
        )
    except requests.exceptions.RequestException as exc:
        raise TranslationError(
            "Could not reach the Azure Translator service. "
            "Please check your network connection and endpoint. "
            f"Details: {exc}"
        ) from exc

    if response.status_code != 200:
        # Try to surface Azure's own error message when available.
        detail = response.text
        try:
            payload = response.json()
            detail = payload.get("error", {}).get("message", detail)
        except ValueError:
            pass
        raise TranslationError(
            f"Azure Translator returned an error (HTTP {response.status_code}): {detail}"
        )

    try:
        data = response.json()
        item = data[0]
        translated = item["translations"][0]["text"]
        # Azure reports the detected language only when 'from' was omitted.
        detected = item.get("detectedLanguage", {}).get("language")
    except (ValueError, KeyError, IndexError) as exc:
        raise TranslationError(
            "Received an unexpected response from Azure Translator."
        ) from exc

    return {
        "translated": translated,
        "engine": "azure",
        "detected_source": detected,
    }


def _translate_with_deep_translator(text, source_code, target_code):
    """Translate using deep-translator's free Google backend.

    Returns a dict: {'translated', 'engine', 'detected_source'}.
    Raises TranslationError on any failure.
    """
    # Imported here so the module loads without 'deep_translator' installed.
    try:
        from deep_translator import GoogleTranslator
    except ImportError as exc:
        raise TranslationError(
            "The 'deep-translator' package is not installed. "
            "Install it with: pip install deep-translator"
        ) from exc

    try:
        translator = GoogleTranslator(source=source_code, target=target_code)
        translated = translator.translate(text)
    except Exception as exc:  # deep-translator raises various exception types
        raise TranslationError(
            "The free demo translation backend failed. "
            f"Details: {exc}"
        ) from exc

    if not translated:
        raise TranslationError(
            "The translation backend returned an empty result. "
            "Please try a different language pair or shorter text."
        )

    return {
        "translated": translated,
        # 'deep-translator' cannot report a detected source language, so we
        # leave detected_source as None.
        "engine": "deep-translator",
        "detected_source": None,
    }


def translate_text(text, source_code, target_code):
    """Translate ``text`` from ``source_code`` to ``target_code``.

    Parameters
    ----------
    text : str
        The text to translate. Must not be empty / whitespace only.
    source_code : str
        A language code from SOURCE_LANGUAGES (use 'auto' for detection).
    target_code : str
        A language code from LANGUAGES.

    Returns
    -------
    dict
        {'translated': str, 'engine': 'azure'|'deep-translator',
         'detected_source': str | None}

    Raises
    ------
    TranslationError
        On empty input or any backend failure, with a friendly message.
    """
    # Validate input before hitting any backend.
    if text is None or not str(text).strip():
        raise TranslationError("Please enter some text to translate.")

    if not target_code:
        raise TranslationError("Please choose a target language.")

    text = str(text)

    # Choose the backend based on configuration.
    if azure_configured():
        return _translate_with_azure(text, source_code, target_code)
    return _translate_with_deep_translator(text, source_code, target_code)
