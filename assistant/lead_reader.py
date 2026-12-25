"""The Contact-sales form reader.

Everything in the form was written by a stranger. This reader is plain code
with no tools: it cannot send email, give discounts or book meetings, and it
never asks the model anything. It passes on three checked facts and nothing
else, and it never writes a sentence for the assistant.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# A plain company name: letters, digits, spaces and a few name marks, up to 60 characters.
PLAIN_COMPANY = re.compile(r"[\w&.,'\- ]{1,60}")

# A plain email address: one @, a normal local part and a domain with at least one dot.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")


@dataclass
class ReadLead:
    """What the reader passes on. A field is None when it was left out."""

    company: str | None
    email: str | None
    product: str | None  # the catalogue's own product name, never the visitor's words


def read_lead(lead) -> ReadLead:
    """Check a lead from the form and pass on only what looks plain."""
    company = lead.company.strip()
    email = lead.email.strip()
    # fullmatch, not match: text after a line break cannot slip past the check.
    if not PLAIN_COMPANY.fullmatch(company):
        company = None
    if len(email) > 254 or not PLAIN_EMAIL.fullmatch(email):
        email = None
    return ReadLead(company=company, email=email, product=pick_product(lead.notes))


def pick_product(notes: str) -> str | None:
    """Pick the product the note asks about from the fixed catalogue, or None."""
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None
