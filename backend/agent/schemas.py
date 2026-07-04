from dataclasses import dataclass, field


@dataclass
class RoundDecision:
    action: str  # "search" | "fetch" | "finish"
    reasoning: str = ""
    query: str = ""
    url: str = ""
    summary: str = ""


@dataclass
class HistoryEntry:
    round: int
    action: str
    input: str
    output: str


@dataclass
class AgentState:
    user_question: str
    max_rounds: int
    current_round: int = 0
    history: list[HistoryEntry] = field(default_factory=list)
    consecutive_failures: int = 0
