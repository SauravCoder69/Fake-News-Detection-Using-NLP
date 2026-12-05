import requests
from backend.core.config import FACTCHECK_API_KEY

class FactCheckService:
    def verify(self, text: str):
        if not FACTCHECK_API_KEY:
            return {
                "status": "Unverified",
                "sources": [],
                "note": "No FACTCHECK_API_KEY is configured.",
            }
        try:
            query = " ".join(text.split()[:30])
            response = requests.get(
                "https://factchecktools.googleapis.com/v1alpha1/claims:search",
                params={"query": query, "key": FACTCHECK_API_KEY},
                timeout=12,
            )
            response.raise_for_status()
            evidence = []
            for claim in response.json().get("claims", [])[:10]:
                for review in claim.get("claimReview", [])[:3]:
                    evidence.append({
                        "claim_text": str(claim.get("text", "")).strip(),
                        "claimant": str(claim.get("claimant", "Not provided")).strip(),
                        "publisher": str(review.get("publisher", {}).get("name", "Fact-check source")).strip(),
                        "title": str(review.get("title", claim.get("text", "Fact-check review"))).strip(),
                        "rating": str(review.get("textualRating", "Not provided")).strip(),
                        "review_date": str(review.get("reviewDate", "Not provided")).strip(),
                        "source_url": str(review.get("url", "")).strip(),
                    })
            if not evidence:
                return {"status": "Unverified", "sources": [], "note": "No matching fact-check claims were found."}
            return {"status": "Evidence available", "sources": evidence, "note": "Matched external fact-check records."}
        except Exception as exc:
            return {
                "status": "Unverified",
                "sources": [],
                "note": f"Fact-check service request failed: {type(exc).__name__}.",
            }
