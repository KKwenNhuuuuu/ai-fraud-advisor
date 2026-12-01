
import logging

from fastapi import APIRouter, HTTPException, status

from backend.schemas.request import AnalyzeRequest
from backend.schemas.response import AnalyzeResponse
from backend.services.analysis_service import AnalysisService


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
