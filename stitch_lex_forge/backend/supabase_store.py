
"""Supabase persistence for LexForge analysis results."""

import httpx

from .config import settings


def _headers():
    key = settings.supabase_secret_key
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def _url(table):
    return f"{settings.supabase_url}/rest/v1/{table}"


def save_analysis_to_supabase(
    matter_code: str,
    feature_name: str,
    feature_description: str,
    jurisdictions: list,
    frameworks: list,
    status: str,
    bundle: dict,
):
    """Save a matter and its analysis to Supabase."""

    if not settings.is_supabase_configured:
        return {"saved": False, "reason": "Supabase not configured"}

    with httpx.Client(timeout=20) as client:
        # Create or update the matter using its unique LexForge ID.
        matter_response = client.post(
            _url("lexforge_matters") + "?on_conflict=matter_code",
            headers={
                **_headers(),
                "Prefer": "resolution=merge-duplicates,return=representation",
            },
            json={
                "matter_code": matter_code,
                "matter_name": feature_name,
                "feature_description": feature_description,
                "jurisdictions": jurisdictions,
                "frameworks": frameworks,
                "status": status,
            },
        )
        matter_response.raise_for_status()

        rows = matter_response.json()
        if not rows:
            raise RuntimeError("Supabase did not return the saved matter.")

        supabase_matter_id = rows[0]["id"]

        # Save the complete analysis bundle.
        analysis_response = client.post(
            _url("lexforge_analyses"),
            headers=_headers(),
            json={
                "matter_id": supabase_matter_id,
                "analysis_data": bundle,
            },
        )
        analysis_response.raise_for_status()

        # Save conflicts separately when present in the bundle.
        conflicts = bundle.get("conflicts", [])
        if conflicts:
            conflict_response = client.post(
                _url("lexforge_conflicts"),
                headers=_headers(),
                json={
                    "matter_id": supabase_matter_id,
                    "conflict_data": conflicts,
                },
            )
            conflict_response.raise_for_status()

        return {
            "saved": True,
            "matter_id": supabase_matter_id,
        }
