from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse


@dataclass(slots=True)
class Settings:
    output_dir: Path = field(default_factory=lambda: Path("output"))
    max_pages: int = 10
    max_upload_bytes: int = 1_000_000
    allowed_hosts: tuple[str, ...] = (
        "quotes.toscrape.com",
        "localhost",
        "127.0.0.1",
    )

    def __post_init__(self) -> None:
        self.output_dir = Path(self.output_dir)
        if not 1 <= self.max_pages <= 100:
            raise ValueError("max_pages must be between 1 and 100")
        if self.max_upload_bytes < 1:
            raise ValueError("max_upload_bytes must be positive")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def is_allowed_url(self, url: str) -> bool:
        parsed = urlparse(url)
        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname in self.allowed_hosts
        )
