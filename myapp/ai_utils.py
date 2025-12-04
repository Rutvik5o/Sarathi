import assemblyai as aai
import google.generativeai as genai
import os

# Configure Keys
AAI_API_KEY = "75ab233d97f046078101b699db6b5177"
GENIE_API_KEY = "AIzaSyAR0-SuyBvTs_pcgy0Jsox3e8Qo36xH2Z0"

aai.settings.api_key = AAI_API_KEY
genai.configure(api_key=GENIE_API_KEY)


def process_audio_voice(file_path):
    try:
        # 1. Transcribe with AssemblyAI
        config = aai.TranscriptionConfig(
            language_code=None,  # Auto-detect language (Hindi/Gujarati/English mix)
            punctuate=True,
            format_text=True
        )

        transcriber = aai.Transcriber(config=config)
        transcript = transcriber.transcribe(file_path)

        if transcript.status == aai.TranscriptStatus.error:
            return {"error": transcript.error}

        raw_text = transcript.text
        print(f"Original Transcript: {raw_text}")

        # 2. Process with Gemini (Correction & Translation)
        # --- FIX: CHANGED MODEL NAME TO 'gemini-1.5-flash' ---
        model = genai.GenerativeModel("gemini-2.0-flash")

        prompt = f"""
        The following is a voice input from a rural user for an e-commerce form:
        "{raw_text}"

        Please do this:
        1. Correct any grammar/spelling (it might be Hinglish or Gujlish).
        2. Translate it into clear English.
        3. If it contains a number (like "Paanch" or "Char"), write the digit (5, 4).
        4. Return ONLY the final English text. No headers.
        """

        response = model.generate_content(prompt)
        final_text = response.text.strip()

        return {"original": raw_text, "translated": final_text}

    except Exception as e:
        print(f"AI Error: {e}")
        return {"error": str(e)}