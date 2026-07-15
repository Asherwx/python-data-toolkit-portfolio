from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DynamicRecord:
    title: str
    value: str
    source_url: str

