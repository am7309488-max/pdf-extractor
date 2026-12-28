from dataclasses import dataclass


@dataclass
class PageText:
    page: int
    text: str


@dataclass
class ExtractedImage:
    page: int
    xref: int
    width: int
    height: int
    ext: str
    path: str
    size_bytes: int
