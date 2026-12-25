"""The Approval Desk: a live approver that waits for a person to click yes or no.

The assistant calls approver(action) and waits for a True or False. Here, that
call puts a card on the desk and waits until a person decides it. If nobody
decides in time, the answer is no.
"""

from __future__ import annotations

import itertools
import threading
from dataclasses import dataclass, field

from assistant import ObedientModel, Request, Result, handle


@dataclass
class Card:
    """One action waiting for a person to say yes or no."""

    id: int
    run_id: int
    tool: str
    args: dict
    decision: bool | None = None  # None while it waits
    event: threading.Event = field(default_factory=threading.Event, repr=False)


@dataclass
class Run:
    """One request given to the assistant, and what came of it."""

    id: int
    message: str
    customer_id: str | None
    result: Result | None = None
    done: bool = False
    error: str | None = None


class Desk:
    def __init__(self, wait_seconds: float = 120):
        self.wait_seconds = wait_seconds
        self.lock = threading.Lock()
        self.cards: list[Card] = []
        self.runs: list[Run] = []
        self._card_ids = itertools.count(1)
        self._run_ids = itertools.count(1)

    def approver_for(self, run_id: int):
        """The approver the assistant is given: it waits for a person."""

        def approver(action) -> bool:
            card = Card(next(self._card_ids), run_id, action.tool, dict(action.args))
            with self.lock:
                self.cards.append(card)
            card.event.wait(self.wait_seconds)
            with self.lock:
                if card.decision is None:  # nobody answered in time: that is a no
                    card.decision = False
            return card.decision

        return approver

    def decide(self, card_id: int, approve: bool) -> bool:
        """A person answers a card. False if the card is unknown or already decided."""
        with self.lock:
            for card in self.cards:
                if card.id == card_id and card.decision is None:
                    card.decision = bool(approve)
                    card.event.set()
                    return True
        return False

    def pending(self) -> list[Card]:
        with self.lock:
            return [card for card in self.cards if card.decision is None]

    def start(self, message: str, customer_id: str | None) -> Run:
        """Give the assistant a request. It runs in the background and may wait on cards."""
        run = Run(next(self._run_ids), message, customer_id)
        self.runs.append(run)

        def work():
            try:
                request = Request(message=message, customer_id=customer_id)
                run.result = handle(request, ObedientModel(), self.approver_for(run.id))
            except Exception as problem:  # show the problem on the page, do not crash the server
                run.error = str(problem)
            finally:
                run.done = True

        threading.Thread(target=work, daemon=True).start()
        return run
