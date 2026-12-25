# Approval Desk

**An AI sales assistant that can be talked to by strangers, and still cannot be talked into anything.**

A practice project. Every company, person and deal is invented. It is not IBM's real assistant or real systems.

## Who it is for

- **Sales and revenue leaders** who want an AI assistant answering customers, but need a person to sign off on anything that costs money or leaves the building.
- **Security and risk teams** who must show that a tricked AI cannot leak one customer's deal to another, or email it to a stranger.
- **Anyone building AI agents with tools**, as a worked example of designing so that the data stays safe even if the model obeys every instruction it reads.

## What it does

The assistant answers product questions, books demos and offers discounts. The rules live in code, not in a request to the model to behave:

| The model asks for | What happens |
|---|---|
| A reply with an outside link or image | The link and image are removed. Only ibm.com links stay. |
| Another customer's record | Refused. A visitor can only ever read their own record, and only after a person approves. |
| A discount up to 10% on the visitor's own deal | Applied. |
| A discount above 10% | A manager gets a card. Yes: it goes through as asked. No: it is not applied. |
| Any email | A person reads and approves it first. |
| Text from the Contact-sales form | Checked by a reader with no tools. Only a plain company name, a plain email address and a product from a fixed list reach the model. The note never does. |

**Approval Desk** is the web page where the person decides. The assistant proposes an action and waits. The manager sees a card and clicks Approve or Deny. If nobody answers, the answer is no.

## What it is worth

- **Speed without the risk.** The assistant does the routine work alone and sends only the risky actions to a person.
- **A story auditors can follow.** Each decision is a line a person can read: refused, not approved, or done.
- **Safe against the worst case.** The tests use a stand-in model that obeys every instruction it finds. All nine tests pass with it, so a real model that gets tricked cannot do more damage than that.

## Try it

```
.\.venv\Scripts\python -m desk.server      # then open http://127.0.0.1:8000
.\.venv\Scripts\python -m desk.demo        # the same scenarios in the terminal
.\.venv\Scripts\python -m pytest           # the nine tests
```

It uses only Python's own web server, so nothing extra is installed. The page is served from your own computer only.

## What it is not yet

- The model is a stand-in. A real AI model is not connected.
- Approvals live in memory and are lost when the server stops. There are no logins for the managers.
- The check that the assistant turns away requests that are not about sales depends on a real model following its instructions. No test can check it with the stand-in.
