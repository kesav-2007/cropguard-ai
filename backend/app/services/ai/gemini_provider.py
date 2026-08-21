import json
import logging
import httpx
from typing import Dict, Any, List, Optional
from app.config import settings
from app.services.ai.ai_provider import AIProvider
from app.schemas.analysis import AIAssessmentResponse

logger = logging.getLogger(__name__)

# Verified supported Gemini API models for REST generateContent
SUPPORTED_GEMINI_MODELS = ["gemini-3.5-flash", "gemini-3.1-flash-lite"]

def _sanitize_url(url: str) -> str:
    """Removes API key query parameter from URL string for safe logging."""
    if "key=" in url:
        base = url.split("key=")[0]
        return f"{base}key=***"
    return url

class GeminiProvider(AIProvider):
    """
    Google Gemini AI Provider for converting structured satellite & drone evidence into explainable verification reports.
    Configurable via GEMINI_MODEL setting.
    """

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.GEMINI_MODEL or "gemini-3.5-flash"

    def _get_candidate_models(self) -> List[str]:
        """Returns ordered list of candidate models starting with configured model."""
        configured = settings.GEMINI_MODEL or self.model_name or "gemini-3.5-flash"
        candidates = [configured]
        for m in SUPPORTED_GEMINI_MODELS:
            if m not in candidates:
                candidates.append(m)
        return candidates

    def test_connection(self) -> Dict[str, Any]:
        """
        Safely test the Gemini connection without displaying or logging the API key.
        Returns ONLY:
        {
          "configured": true/false,
          "reachable": true/false,
          "model": "configured-model"
        }
        """
        api_key = settings.GEMINI_API_KEY or self.api_key
        configured_model = settings.GEMINI_MODEL or self.model_name or "gemini-3.5-flash"

        if not api_key or api_key.startswith("your_"):
            return {
                "configured": False,
                "reachable": False,
                "model": configured_model
            }

        candidate_models = self._get_candidate_models()
        for model in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            payload = {
                "contents": [{"parts": [{"text": "Ping"}]}]
            }
            try:
                with httpx.Client(timeout=10.0) as client:
                    resp = client.post(url, json=payload)
                    if resp.status_code == 200:
                        return {
                            "configured": True,
                            "reachable": True,
                            "model": model,
                            "Gemini configured": True
                        }
                    else:
                        logger.warning(
                            f"Gemini connection test for model '{model}' returned HTTP {resp.status_code} "
                            f"at {_sanitize_url(url)}"
                        )
            except Exception as exc:
                logger.warning(
                    f"Gemini connection test exception for model '{model}': {type(exc).__name__}"
                )

        return {
            "configured": True,
            "reachable": False,
            "model": configured_model,
            "Gemini configured": True
        }

    def _build_prompt(self, evidence_data: Dict[str, Any]) -> str:
        prompt = (
            "You are assisting an agricultural insurance review system for Andhra Pradesh farmers.\n"
            "Analyze the following multi-source satellite, drone, and field area evidence.\n"
            "Do not invent facts.\n"
            "Do not create measurements that are not provided.\n"
            "Do not equate NDVI or RGB vegetation indicators directly with crop loss percentages.\n"
            "Consider crop type, claimed damage, satellite indices, drone high-resolution indicators, area consistency, and cross-source consistency.\n\n"
            "AREA CONSISTENCY GUIDANCE:\n"
            "- Declared cultivated area is supplied by the farmer/claim.\n"
            "- Boundary area is calculated from the submitted field polygon.\n"
            "- Area mismatch (MINOR_MISMATCH or MISMATCH) is a verification signal to evaluate.\n"
            "- Area mismatch alone must NOT prove fraud.\n"
            "- Do NOT automatically reject a claim solely because of an area mismatch.\n"
            "- Recommend additional verification (OFFICER_REVIEW or FIELD_VERIFICATION) when appropriate.\n\n"
            "DRONE EVIDENCE GUIDANCE:\n"
            "- Drone RGB evidence provides an independent high-resolution observation.\n"
            "- RGB Excess Green Index (ExG) is a visible vegetation indicator, NOT true satellite NDVI.\n"
            "- Drone affected percentage is an image-derived estimate.\n"
            "- Satellite (Sentinel-1/2) and drone measurements may differ due to resolution, timing, and observation angle.\n"
            "- High agreement between independent satellite and drone sources increases overall consistency confidence.\n"
            "- Disagreement between sources should trigger additional verification (OFFICER_REVIEW or FIELD_VERIFICATION) rather than automatic rejection.\n"
            "- AI must NEVER directly approve or reject insurance claims.\n\n"
            f"INPUT EVIDENCE JSON:\n{json.dumps(evidence_data, indent=2)}\n\n"
            "Return ONLY a valid JSON object matching this exact schema:\n"
            "{\n"
            '  "severity": "LOW | MODERATE | HIGH | INCONCLUSIVE",\n'
            '  "evidenceSummary": ["bullet 1", "bullet 2"],\n'
            '  "consistencyWithClaim": "LOW | MODERATE | HIGH",\n'
            '  "recommendedAction": "NO_ACTION | OFFICER_REVIEW | FIELD_VERIFICATION | ADDITIONAL_DRONE_DATA",\n'
            '  "limitations": ["bullet 1", "bullet 2"],\n'
            '  "confidence": 0.88\n'
            "}"
        )
        return prompt

    def evaluate_claim_evidence(self, evidence_data: Dict[str, Any]) -> AIAssessmentResponse:
        claim_id = evidence_data.get("claimId", "CLM-2026-000001")
        prompt = self._build_prompt(evidence_data)
        is_demo_mode = settings.SATELLITE_MODE == "demo" or settings.DRONE_MODE == "demo"
        api_key = settings.GEMINI_API_KEY or self.api_key
        configured_model = settings.GEMINI_MODEL or self.model_name or "gemini-3.5-flash"

        if api_key and not api_key.startswith("your_"):
            models_to_try = self._get_candidate_models()

            for model in models_to_try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"response_mime_type": "application/json", "temperature": 0.2}
                }
                try:
                    with httpx.Client(timeout=15.0) as client:
                        resp = client.post(url, json=payload)
                        if resp.status_code == 200:
                            text_resp = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                            parsed = json.loads(text_resp)
                            logger.info(f"Successfully generated AI assessment using Gemini model '{model}'.")
                            return AIAssessmentResponse(
                                claimId=claim_id,
                                severity=parsed.get("severity", "MODERATE"),
                                evidenceSummary=parsed.get("evidenceSummary", []),
                                consistencyWithClaim=parsed.get("consistencyWithClaim", "HIGH"),
                                recommendedAction=parsed.get("recommendedAction", "OFFICER_REVIEW"),
                                limitations=parsed.get("limitations", []),
                                confidence=float(parsed.get("confidence", 0.88)),
                                confidenceLabel="AI interpretation confidence",
                                model=model,
                                isDemo=is_demo_mode,
                                aiInputEvidence=evidence_data,
                                disclaimer="AI-Assisted Assessment — Human Review Required"
                            )
                        else:
                            # Log sanitized HTTP status & error category without revealing API key
                            error_summary = "Unknown Error"
                            try:
                                err_json = resp.json()
                                error_summary = err_json.get("error", {}).get("message", resp.text[:150])
                            except Exception:
                                error_summary = resp.text[:150]

                            logger.warning(
                                f"Gemini API call failed for model '{model}' with HTTP {resp.status_code}: {error_summary} "
                                f"at {_sanitize_url(url)}"
                            )
                except Exception as exc:
                    logger.warning(
                        f"Gemini API request error for model '{model}': {type(exc).__name__} ({str(exc)[:100]})"
                    )

        logger.warning(f"All Gemini API model attempts failed or API key not configured. Falling back to local Rule Engine.")

        # Fallback / Offline Rule-Based Interpreter for Combined Satellite + Drone
        s2 = evidence_data.get("sentinel2") or {}
        s1 = evidence_data.get("sentinel1") or {}
        drone = evidence_data.get("drone") or {}
        comparison = evidence_data.get("comparison") or {}

        ndvi_change_pct = s2.get("ndviChangePercent", 0.0)
        water_pct = s1.get("waterAffectedAreaPercent", 0.0)
        drone_affected_pct = drone.get("affectedPercentage", 0.0)

        summary_bullets = []
        limitations = [
            "Satellite resolution is 10m (Sentinel-2) / 20m (Sentinel-1 SAR). Drone resolution is 5cm.",
            "RGB drone imagery calculates visible vegetation indicators (VGI / ExG), not true NDVI.",
            "AI interpretation confidence represents LLM interpretation metric, not insurance approval probability."
        ]

        if ndvi_change_pct < -30.0:
            summary_bullets.append(f"Sentinel-2 vegetation-condition indicator detected an NDVI drop of {ndvi_change_pct}%.")
        elif ndvi_change_pct < -10.0:
            summary_bullets.append(f"Sentinel-2 vegetation-condition indicator detected a moderate NDVI drop of {ndvi_change_pct}%.")
        else:
            summary_bullets.append("Sentinel-2 vegetation health index remained stable.")

        if water_pct > 30.0:
            summary_bullets.append(f"Sentinel-1 SAR radar detected {water_pct}% satellite-detected water-affected area on field polygon.")

        if drone:
            summary_bullets.append(f"High-resolution drone imagery (5cm) detected {drone_affected_pct}% potentially affected visible area.")
            if comparison.get("consistencyRating") == "HIGH_CONSISTENCY":
                summary_bullets.append("Satellite and drone observations show HIGH consistency across independent observation dates.")

        if water_pct > 40.0 or drone_affected_pct > 40.0:
            severity = "HIGH"
            consistency = "HIGH"
            rec_action = "FIELD_VERIFICATION"
        elif water_pct > 20.0 or drone_affected_pct > 20.0:
            severity = "MODERATE"
            consistency = "MODERATE"
            rec_action = "OFFICER_REVIEW"
        else:
            severity = "LOW"
            consistency = "LOW"
            rec_action = "OFFICER_REVIEW"

        return AIAssessmentResponse(
            claimId=claim_id,
            severity=severity,
            evidenceSummary=summary_bullets,
            consistencyWithClaim=consistency,
            recommendedAction=rec_action,
            limitations=limitations,
            confidence=0.90,
            confidenceLabel="AI interpretation confidence",
            model=f"{configured_model} (Rule Engine Fallback)",
            isDemo=is_demo_mode,
            aiInputEvidence=evidence_data,
            disclaimer="AI-Assisted Assessment — Human Review Required"
        )
