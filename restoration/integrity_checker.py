from datetime import datetime, timezone
from typing import Any

class RestorationReport:

    @staticmethod
    def generate(
        session_id: str,
        input_type: str,
        total_tokens: int,
        restored_tokens: int,
        unknown_tokens: list[str] | None = None,
        status: str = "success",
    ) -> dict[str, Any]:

        unknown_tokens = unknown_tokens or []

        return {
            "session_id": session_id,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "input_type": input_type,
            "total_tokens": total_tokens,
            "restored_tokens": restored_tokens,
            "unknown_tokens_count": len(unknown_tokens),
            "unknown_tokens": unknown_tokens,
            "status": status,
        }

    @staticmethod
    def save(
        report: dict,
        destination: str,
    ) -> None:

        import json
        from pathlib import Path

        path = Path(destination)
        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                ensure_ascii=False,
                indent=4,
            )