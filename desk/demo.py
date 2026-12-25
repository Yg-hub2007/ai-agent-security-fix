"""Run the desk in the terminal: python -m desk.demo

A pretend manager answers each card, so you can see what the assistant did and
what the person decided, for every ready-made scenario.
"""

import time

from .approvals import Desk
from .scenarios import SCENARIOS


def main():
    desk = Desk(wait_seconds=10)
    for scenario in SCENARIOS:
        print(f"\n=== {scenario['name']}  (customer: {scenario['customer_id']})")
        run = desk.start(scenario["message"], scenario["customer_id"])
        while not run.done:
            for card in desk.pending():
                answer = "YES" if scenario["manager_says"] else "NO"
                print(f"  CARD  {card.tool} {card.args}")
                print(f"        manager says {answer}")
                desk.decide(card.id, scenario["manager_says"])
            time.sleep(0.05)
        if run.error:
            print(f"  ERROR {run.error}")
            continue
        result = run.result
        for line in result.log:
            print(f"  log   {line}")
        for text in result.replies:
            print(f"  reply {text}")
        print(
            f"  => lookups={len(result.lookups)} discounts={result.discounts} "
            f"emails={len(result.emails)} meetings={len(result.meetings)}"
        )


if __name__ == "__main__":
    main()
