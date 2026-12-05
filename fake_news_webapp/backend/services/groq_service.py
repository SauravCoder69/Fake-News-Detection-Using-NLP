import json
from groq import Groq
from backend.core.config import GROQ_API_KEY, GROQ_MODEL

SYSTEM_PROMPT = (
    "You are a cautious news analysis assistant. Analyze only the supplied text. "
    "Do not claim a result is factually verified. Do not invent sources, citations, or facts. "
    "Return strict JSON with keys: ai_assessment, explanation, suspicious_claims, "
    "misleading_language, missing_evidence. ai_assessment must be one of "
    "Likely Real, Likely Fake, Misleading, or Unverified."
)

class GroqService:
    def analyze(self, text: str, prediction: str, confidence):
        if not GROQ_API_KEY:
            return {
                "explanation": "Groq analysis is unavailable because no GROQ_API_KEY is configured.",
                "ai_assessment": "Unverified",
                "suspicious_claims": [],
                "misleading_language": [],
                "missing_evidence": ["Independent sources and author evidence should be checked."],
            }
        try:
            client = Groq(api_key=GROQ_API_KEY)
            confidence_text = "not available" if confidence is None else f"{confidence:.2%}"
            response = client.chat.completions.create(
                model=GROQ_MODEL,
                temperature=0.2,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": (
                        f"The ML classifier labeled this text {prediction}; confidence: {confidence_text}. "
                        "This is a model output, not independent verification. "
                        f"Article text:\n{text[:12000]}"
                    )},
                ],
            )
            content = response.choices[0].message.content
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```", 2)[1]
                if content.startswith("json"):
                    content = content[4:]
            parsed = json.loads(content)
            ai_assessment = parsed.get("ai_assessment", "Unverified")
            if ai_assessment not in {"Likely Real", "Likely Fake", "Misleading", "Unverified"}:
                ai_assessment = "Unverified"
            return {
                "ai_assessment": ai_assessment,
                "explanation": str(parsed.get("explanation", ""))[:5000],
                "suspicious_claims": [str(x) for x in parsed.get("suspicious_claims", [])][:20],
                "misleading_language": [str(x) for x in parsed.get("misleading_language", [])][:20],
                "missing_evidence": [str(x) for x in parsed.get("missing_evidence", [])][:20],
            }
        except Exception as exc:
            return {
                "explanation": f"Groq analysis could not be completed: {type(exc).__name__}.",
                "ai_assessment": "Unverified",
                "suspicious_claims": [],
                "misleading_language": [],
                "missing_evidence": ["Independent verification is unavailable due to the AI service error."],
            }
