# import logging
# from typing import Any, Dict, List, Optional

# import numpy as np

# from backend.database import get_knowledge_items, get_user_reports

# logger = logging.getLogger(__name__)


# class RAGService:
#     """Retrieve similar community scam knowledge using existing embeddings."""

#     def __init__(self, semantic_detector):
#         # Reuse the encoder already loaded by SemanticDetector.
#         self.encoder = getattr(semantic_detector, "encoder", None)

#     def retrieve(
#         self,
#         query: str,
#         limit: int = 3,
#         min_similarity: float = 0.35,
#     ) -> List[Dict[str, Any]]:
#         if self.encoder is None or not query or not query.strip():
#             return []

#         try:
#             knowledge_items = get_knowledge_items(limit=300)
#             user_reports = get_user_reports(limit=200)

#             candidates = []

#             for item in knowledge_items:
#                 if item.get("risk_level") not in ("HIGH", "CRITICAL"):
#                     continue

#                 source = (item.get("source") or "COMMUNITY_SCAN").strip()

#                 candidates.append({
#                     "id": item["id"],
#                     "title": item.get("title") or "",
#                     "content": item.get("content") or "",
#                     "risk_level": item.get("risk_level"),
#                     "source": source,
#                     "record_type": "COMMUNITY_KNOWLEDGE",
#                     "verified": source.upper() == "VERIFIED_DATA",
#                 })

#             for report in user_reports:
#                 if report.get("risk_level") not in ("HIGH", "CRITICAL"):
#                     continue

#                 candidates.append({
#                     "id": report["id"],
#                     "title": report.get("title") or "",
#                     "content": report.get("content") or "",
#                     "risk_level": report.get("risk_level"),
#                     "source": report.get("source") or "USER_REPORT",
#                     "record_type": "UNVERIFIED_USER_REPORT",
#                     "verified": False,
#                 })

#             candidates = [
#                 item for item in candidates
#                 if item["content"].strip()
#             ]

#             if not candidates:
#                 return []

#             documents = [
#                 (item["title"] + "\n" + item["content"])[:1500]
#                 for item in candidates
#             ]

#             query_embedding = self.encoder.encode(
#                 [query[:3000]],
#                 convert_to_numpy=True,
#                 normalize_embeddings=True,
#                 show_progress_bar=False,
#             )

#             document_embeddings = self.encoder.encode(
#                 documents,
#                 convert_to_numpy=True,
#                 normalize_embeddings=True,
#                 show_progress_bar=False,
#                 batch_size=32,
#             )

#             similarities = np.dot(
#                 document_embeddings,
#                 query_embedding[0],
#             )

#             ranked = []

#             for item, score in zip(candidates, similarities):
#                 similarity = float(score)

#                 if similarity < min_similarity:
#                     continue

#                 ranked.append({
#                     **item,
#                     "similarity": round(similarity, 4),
#                 })

#             ranked.sort(
#                 key=lambda item: item["similarity"],
#                 reverse=True,
#             )

#             # Keep only a few short, relevant records for Gemini.
#             results = ranked[:limit]

#             for item in results:
#                 item["content"] = item["content"][:600]
#                 item["title"] = item["title"][:150]

#             return results

#         except Exception:
#             logger.exception("RAG retrieval failed.")
#             return []

import logging
from typing import Any, Dict, List

import numpy as np

from backend.database import get_knowledge_items, get_user_reports

logger = logging.getLogger(__name__)


class RAGService:
    """Retrieve similar community scam knowledge using shared embeddings."""

    def __init__(self, semantic_detector):
        # Keep the detector reference, not a snapshot of its encoder.
        self.semantic_detector = semantic_detector

    def retrieve(
        self,
        query: str,
        limit: int = 3,
        min_similarity: float = 0.35,
    ) -> List[Dict[str, Any]]:
        if (
            self.semantic_detector is None
            or not query
            or not query.strip()
        ):
            return []

        try:
            knowledge_items = get_knowledge_items(limit=300)
            user_reports = get_user_reports(limit=200)

            candidates = []

            for item in knowledge_items:
                if item.get("risk_level") not in ("HIGH", "CRITICAL"):
                    continue

                source = (item.get("source") or "COMMUNITY_SCAN").strip()

                candidates.append({
                    "id": item["id"],
                    "title": item.get("title") or "",
                    "content": item.get("content") or "",
                    "risk_level": item.get("risk_level"),
                    "source": source,
                    "record_type": "COMMUNITY_KNOWLEDGE",
                    "verified": source.upper() == "VERIFIED_DATA",
                })

            for report in user_reports:
                if report.get("risk_level") not in ("HIGH", "CRITICAL"):
                    continue

                candidates.append({
                    "id": report["id"],
                    "title": report.get("title") or "",
                    "content": report.get("content") or "",
                    "risk_level": report.get("risk_level"),
                    "source": report.get("source") or "USER_REPORT",
                    "record_type": "UNVERIFIED_USER_REPORT",
                    "verified": False,
                })

            candidates = [
                item for item in candidates
                if item["content"].strip()
            ]

            if not candidates:
                return []

            # Load the shared encoder only when RAG has documents to search.
            encoder = self.semantic_detector.get_encoder()
            if encoder is None:
                return []

            documents = [
                (item["title"] + "\n" + item["content"])[:1500]
                for item in candidates
            ]

            query_embedding = encoder.encode(
                [query[:3000]],
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )

            document_embeddings = encoder.encode(
                documents,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
                batch_size=32,
            )

            similarities = np.dot(
                document_embeddings,
                query_embedding[0],
            )

            ranked = []

            for item, score in zip(candidates, similarities):
                similarity = float(score)

                if similarity < min_similarity:
                    continue

                ranked.append({
                    **item,
                    "similarity": round(similarity, 4),
                })

            ranked.sort(
                key=lambda item: item["similarity"],
                reverse=True,
            )

            results = ranked[:limit]

            for item in results:
                item["content"] = item["content"][:600]
                item["title"] = item["title"][:150]

            return results

        except Exception:
            logger.exception("RAG retrieval failed.")
            return []