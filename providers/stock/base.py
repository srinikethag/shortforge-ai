"""Stub stock provider: creates placeholder clip files."""

from pathlib import Path

from domain.interfaces import StockVideoProvider
from domain.models import StockClip


class StubStockVideoProvider(StockVideoProvider):
    """Writes minimal placeholder files; returns list of StockClip."""

    def fetch_clips(
        self, query: str, count: int, output_dir: str
    ) -> list[StockClip]:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        clips = []
        for i in range(min(count, 5)):
            path = str(Path(output_dir) / f"clip_{i}.mp4")
            Path(path).write_bytes(b"")
            clips.append(
                StockClip(path=path, duration_seconds=2.0, source_url=None)
            )
        return clips
