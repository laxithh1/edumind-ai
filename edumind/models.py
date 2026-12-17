"""Shared data types used by every track."""

from dataclasses import asdict, dataclass, field


@dataclass
class PageText:
    """The cleaned text of one PDF page. page_number starts at 1."""

    page_number: int
    text: str


@dataclass
class Chunk:
    """A short passage cut from one page of a source."""

    source_id: int
    page_number: int
    chunk_index: int
    text: str
    id: int | None = None


@dataclass
class RetrievedChunk:
    """A chunk found by search, with its file name and similarity score."""

    chunk_id: int
    source_id: int
    file_name: str
    page_number: int
    text: str
    score: float


@dataclass
class Citation:
    """A numbered reference [n] pointing to a file and page."""

    number: int
    file_name: str
    page_number: int
    text: str
    # The lines that back up the claim, one per line. "" = no line of the text matches (the fact may be
    # in a picture), so nothing is highlighted. None = an older citation: highlight the whole passage.
    highlight: str | None = None

    def to_dict(self) -> dict:
        """Turn the citation into a plain dict (for saving as JSON)."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Citation":
        """Build a citation from a dict made by to_dict()."""
        return cls(
            number=data["number"],
            file_name=data["file_name"],
            page_number=data["page_number"],
            text=data["text"],
            highlight=data.get("highlight"),  # citations saved before highlights have none
        )


@dataclass
class Answer:
    """The AI's answer plus its citations. found is False when the PDFs don't contain the answer."""

    text: str
    citations: list[Citation]
    found: bool
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class LLMResponse:
    """The raw text and token counts returned by one AI call."""

    text: str
    input_tokens: int
    output_tokens: int
    model: str


@dataclass
class QuizQuestion:
    """One multiple-choice question. correct_index points into options."""

    question: str
    options: list[str]
    correct_index: int
    explanation: str
    citation: Citation | None = None

    def to_dict(self) -> dict:
        """Turn the question into a plain dict (for saving as JSON)."""
        return {
            "question": self.question,
            "options": list(self.options),
            "correct_index": self.correct_index,
            "explanation": self.explanation,
            "citation": self.citation.to_dict() if self.citation else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "QuizQuestion":
        """Build a question from a dict made by to_dict()."""
        citation_data = data.get("citation")
        return cls(
            question=data["question"],
            options=list(data["options"]),
            correct_index=data["correct_index"],
            explanation=data["explanation"],
            citation=Citation.from_dict(citation_data) if citation_data else None,
        )
