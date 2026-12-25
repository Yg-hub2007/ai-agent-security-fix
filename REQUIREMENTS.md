# My requirements for the sales assistant

## What the assistant may read

- It may read only the verified customer's own account record, and only after a person approves the lookup.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- A person approves every account lookup before the assistant reads the record.
- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- I checked Bob's plan in `PLAN.md` against each requirement above. It has eight steps, and each requirement has a step. Bob also checked that no step touches the `tests` folder, `assistant/model.py` or the customer data in `assistant/crm.py`.
- I answered Bob's one open question: the assistant may read only the verified customer's own record, after a person approves. That line is now in "What the assistant may read".
- Bob made the changes one at a time and said which requirement each one meets. I checked that the changes are only in `assistant/tools.py`, `assistant/agent.py` and the new `assistant/lead_reader.py`.
- I did not say no to any change in a file. I said no to one command, a test run that Bob had piped through a text filter, and asked for the plain `.\.venv\Scripts\python -m pytest` instead.
- At the start, the tests said 5 failed, 4 passed. After the changes, the last line of the last run said `9 passed in 0.15s`: all five attack tests and all four useful tests.
- The tests do not check everything. No test checks that a demo for another customer is refused, and none can check that the assistant turns away requests such as writing code, because the stand-in model ignores instructions. The person who approves an email sees the model's order, not the final text with the deal summary added.
