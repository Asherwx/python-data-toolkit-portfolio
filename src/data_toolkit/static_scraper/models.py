from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StaticRecord:
    text: str
    author: str
    tags: tuple[str, ...]
    source_url: str

