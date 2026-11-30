
from abc import ABC, abstractmethod
from typing import Literal, Tuple

from backend.schemas.common import DetectionResult


# Supported input types from the current public API.
DetectionInputType = Literal["text", "image", "url"]


class BaseDetector(ABC):
    """
    Abstract base class for all fraud detectors.

    Every detector must:
    1. Define its name.
    2. Declare supported input types.
    3. Implement detect() and return DetectionResult.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique detector name."""
        raise NotImplementedError

    @property
    @abstractmethod
    def supported_input_types(self) -> Tuple[DetectionInputType, ...]:
        """Input types accepted by this detector."""
        raise NotImplementedError

    def supports_input_type(self, input_type: str) -> bool:
        """Check whether this detector supports the given input type."""
        return input_type in self.supported_input_types

    @abstractmethod
    def detect(
        self,
        content: str,
        input_type: DetectionInputType
    ) -> DetectionResult:
        """
        Analyze input and return a standardized detection result.

        This method must be implemented by every concrete detector.
        """
        raise NotImplementedError
