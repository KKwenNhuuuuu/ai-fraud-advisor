
import logging

from fastapi import APIRouter, HTTPException, status

from backend.schemas.request import AnalyzeRequest
from backend.schemas.response import AnalyzeResponse
from backend.services.analysis_service import AnalysisService
from backend.database import save_knowledge_item


logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize the analysis service once when the API module is loaded.
analysis_service = AnalysisService()


@router.post(
    "/api/analyze",
    response_model=AnalyzeResponse,
)
def analyze_fraud(payload: AnalyzeRequest):
    content = payload.content.strip()
    input_type = payload.input_type

    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Content cannot be empty.",
        )

    # if input_type == "image":
    #     raise HTTPException(
    #         status_code=status.HTTP_501_NOT_IMPLEMENTED,
    #         detail="Image analysis is not implemented yet.",
    #     )

    try:
        result = analysis_service.analyze(
            content=content,
            input_type=input_type,
        )

        # Automatically store high-risk and critical incidents into community knowledge_base
        risk_level = result.riskLevel
        if risk_level in ("HIGH", "CRITICAL"):
            try:
                title = f"Phát hiện cảnh báo {risk_level}: {result.fraudType}"
                metadata = {
                    "reasons": result.reasons,
                    "actionSteps": result.actionSteps,
                    "fraudType": result.fraudType,
                }
                save_knowledge_item(
                    title=title,
                    content=content,
                    input_type=input_type,
                    risk_level=risk_level,
                    identity_theft_risk=result.identityTheftRisk,
                    source="COMMUNITY_SCAN",
                    metadata=metadata,
                )
            except Exception:
                logger.exception(
                    "[Database Auto-Save Warning] Failed to store high-risk scan"
                )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except NotImplementedError as exc:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=str(exc),
        ) from exc

    except Exception:
        logger.exception("Unexpected error during fraud analysis.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred during fraud analysis.",
        )
