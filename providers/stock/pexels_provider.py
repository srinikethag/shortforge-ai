import logging
import time
from pathlib import Path
from typing import List

import requests

from config import Config
from domain.interfaces import StockVideoProvider
from domain.models import StockClip

_PEXELS_BASE_URL = "https://api.pexels.com/videos/search"
_RETRY_DELAYS = (1, 2, 4)
_MAX_RETRIES = 3
_TIMEOUT = 15


class PexelsStockProvider(StockVideoProvider):
    def __init__(self, config: Config, logger: logging.Logger | None = None):
        self._config = config
        self._logger = logger or logging.getLogger(__name__)

    def _check_api_allowed(self):
        if not self._config.enable_api_calls:
            raise RuntimeError("API calls disabled. Cannot fetch stock videos.")
        if not self._config.pexels_api_key:
            raise RuntimeError("PEXELS_API_KEY not set.")

    def fetch_clips(
        self, query: str, count: int, output_dir: str
    ) -> List[StockClip]:

        self._check_api_allowed()

        headers = {
            "Authorization": self._config.pexels_api_key
        }

        params = {
            "query": query,
            "per_page": count,
            "orientation": self._config.stock_video_orientation,
        }

        last_error = None

        for attempt in range(_MAX_RETRIES):
            try:
                response = requests.get(
                    _PEXELS_BASE_URL,
                    headers=headers,
                    params=params,
                    timeout=_TIMEOUT,
                )

                if response.status_code != 200:
                    raise RuntimeError(
                        f"Pexels API error {response.status_code}: {response.text}"
                    )

                data = response.json()
                videos = data.get("videos", [])

                if not videos:
                    raise RuntimeError("No videos returned from Pexels.")

                Path(output_dir).mkdir(parents=True, exist_ok=True)

                clips: List[StockClip] = []

                for i, video in enumerate(videos[:count]):
                    video_files = video.get("video_files", [])

                    # pick highest quality portrait or fallback
                    selected_file = None
                    for vf in video_files:
                        if vf.get("width", 0) >= 720:
                            selected_file = vf
                            break
                    if not selected_file and video_files:
                        selected_file = video_files[0]

                    if not selected_file:
                        continue

                    video_url = selected_file["link"]
                    local_path = Path(output_dir) / f"clip_{i}.mp4"

                    self._download_video(video_url, local_path)

                    clips.append(
                        StockClip(
                            path=str(local_path),
                            duration_seconds=None,
                            source_url=video_url,
                        )
                    )

                if not clips:
                    raise RuntimeError("No clips downloaded successfully.")

                self._logger.info("Pexels: downloaded %s clips", len(clips))
                return clips

            except Exception as e:
                last_error = e
                self._logger.warning(
                    "Pexels attempt %s/%s failed: %s",
                    attempt + 1,
                    _MAX_RETRIES,
                    e,
                )
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_RETRY_DELAYS[attempt])

        raise last_error or RuntimeError("Pexels fetch failed")

    def _download_video(self, url: str, path: Path):
        with requests.get(url, stream=True, timeout=_TIMEOUT) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
