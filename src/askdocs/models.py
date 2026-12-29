from dataclasses import dataclass, field, asdict

@dataclass
class Document:
    text: str
    source: str
    page: int | None = None
    section: str | None = None

@dataclass
class Chunk:
    text: str
    source: str
    page: int | None = None
    section: str | None = None
    chunk_id: int = 0
    vector: dict[str, float] = field(default_factory=dict)
    def citation(self) -> str:
        bits = [self.source]
        if self.page: bits.append(f"p.{self.page}")
        if self.section: bits.append(f"§ {self.section}")
        return "[" + ", ".join(bits) + "]"
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)
