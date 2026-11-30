
from typing import Literal

from pydantic import BaseModel, Field


# ============================================================
# ANALYSIS REQUEST
# Compatible with the existing React Native frontend.
# ============================================================

class AnalyzeRequest(BaseModel):
    input_type: Literal["text", "image", "url"] = Field(
        ...,
        description="Type of input to analyze."
    )

    content: str = Field(
        ...,
        description="Text content, URL, or image payload."
    )
