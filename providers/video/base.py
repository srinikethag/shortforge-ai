"""Stub video assembler: writes placeholder output file from VideoAssemblyRequest."""

from pathlib import Path

from domain.interfaces import VideoAssemblerProvider
from domain.models import VideoAssemblyRequest, VideoExport


class StubVideoAssemblerProvider(VideoAssemblerProvider):
    """Creates a placeholder output file; no real assembly."""

    def assemble(self, request: VideoAssemblyRequest) -> VideoExport:
        Path(request.output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(request.output_path).write_bytes(b"")
        return VideoExport(
            path=request.output_path,
            width=request.width,
            height=request.height,
            duration_seconds=1.0,
        )
