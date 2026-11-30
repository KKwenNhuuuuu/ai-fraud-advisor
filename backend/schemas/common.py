
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# RISK LEVEL
# ============================================================

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ============================================================
# PUBLIC FRAUD TYPE
# Must remain compatible with the current frontend API.
# ============================================================

class FraudType(str, Enum):
    IDENTITY_THEFT = "IDENTITY_THEFT"
    SMS_PHISHING = "SMS_PHISHING"
    QR_SCAM = "QR_SCAM"
    OTHER = "OTHER"


# ============================================================
# INTERNAL FRAUD TYPE
# Used by the detection and risk analysis layers.
# ============================================================

class InternalFraudType(str, Enum):
    IDENTITY_THEFT = "IDENTITY_THEFT"
    SMS_PHISHING = "SMS_PHISHING"
    QR_SCAM = "QR_SCAM"
    PAYMENT_SCAM = "PAYMENT_SCAM"
    IMPERSONATION = "IMPERSONATION"
    OTHER = "OTHER"


# ============================================================
# DETECTION EVIDENCE
# Describes why a detector considers an input suspicious.
# ============================================================

class DetectionEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str = Field(
        ...,
        min_length=1,
        description="Explanation of the detected evidence."
    )

    matched_text: Optional[str] = Field(
        default=None,
        description="Exact text or pattern matched by the detector."
    )

    source: Optional[str] = Field(
        default=None,
        description="Source of evidence, such as SMS, URL, or QR."
    )


# ============================================================
# DETECTION RESULT
# Standard output shared by all detection modules.
# ============================================================

class DetectionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    detector_name: str = Field(
        ...,
        min_length=1,
        description="Name of the detector producing this result."
    )

    fraud_type: InternalFraudType = Field(
        ...,
        description="Internal fraud category."
    )

    is_suspicious: bool = Field(
        ...,
        description="Whether suspicious signals were detected."
    )

    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Detector confidence between 0 and 1."
    )

    evidence: List[DetectionEvidence] = Field(
        default_factory=list,
        description="Evidence supporting the detection result."
    )

    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional detector-specific information."
    )
