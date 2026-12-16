"""Print a TCGplayer card's price history for the last month and save it to a CSV."""

import argparse
import csv
import os
import re
import sys

import requests

API = "https://api.scavio.dev/api/v1/tcgplayer"
TIMEOUT = 60  # seconds
COLUMNS = ["date", "market_price", "quantity_sold", "low_sale_price", "high_sale_price"]


def fail(message):
    sys.exit(f"Error: {message}")


def call(endpoint, body, not_found):
    """POST to one endpoint and return its data. A 5xx answer is retried once."""
    key = os.environ.get("SCAVIO_API_KEY", "").strip()
    if not key:
        fail("SCAVIO_API_KEY is not set.")
    if not key.isascii():
        fail("SCAVIO_API_KEY has a character that cannot be in a key, such as a curly quote.")
    headers = {"Authorization": f"Bearer {key}"}

    for attempt in range(2):
        try:
            response = requests.post(f"{API}/{endpoint}", json=body, headers=headers, timeout=TIMEOUT)
        except requests.Timeout:
            fail(f"no answer from the API after {TIMEOUT} seconds. Try again.")
        except requests.RequestException as error:
            fail(f"could not reach the API ({type(error).__name__}).")
        if response.status_code < 500:
            break

    status = response.status_code
    if status == 401:
        fail("the API key is not valid (401). Check SCAVIO_API_KEY.")
    if status == 402:
        fail("no credits left (402).")
    if status == 429:
        fail("too many requests at once (429). Wait a moment and try again.")
    if status == 404:
        fail(f"{not_found} (404).")
    try:
        answer = response.json()
    except ValueError:
        answer = {}
    if status != 200 or "data" not in answer:
        fail(f"{answer.get('error', 'unexpected answer from the API')} ({status})")
    return answer["data"]


def title(card):
    """Card name, set and number. Some names already end with the number."""
    parts = [card["name"], card["set_name"]]
    if card["number"] and card["number"] not in card["name"]:
        parts.append(card["number"])
    return ", ".join(parts)


def find_card(name, game):
    """Return the first card that search gives for this name, and list the others."""
    body = {"query": name, "game": game, "product_type": "cards", "limit": 5}
    cards = call("search", body, "nothing found")["products"]
    if not cards:
        fail(f"no card found for '{name}' in game '{game}'.")
    for card in cards[1:]:
        print(f"Other match: {title(card)}")
    return cards[0]


def pick_sku(skus, condition, printing):
    """Return the version with this condition and printing. If several fit, take the one that sold most."""
    matches = [
        sku for sku in skus
        if sku["condition"].lower() == condition.lower()
        and (printing is None or sku["printing"].lower() == printing.lower())
    ]
    if not matches:
        options = sorted({f"{sku['condition']} / {sku['printing']}" for sku in skus})
        fail(f"no history for that condition and printing. Available: {', '.join(options)}.")
    return max(matches, key=lambda sku: sku["total_quantity_sold"])


def to_row(bucket):
    """Turn one day of history into text cells. A missing price is an empty cell."""
    cells = []
    for column in COLUMNS:
        value = bucket[column]
        if value is None:
            cells.append("")
        elif column.endswith("price"):
            cells.append(f"{value:.2f}")
        else:
            cells.append(str(value))
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", help='card name; add the set or number to narrow it, e.g. "charizard base set"')
    parser.add_argument("--game", default="pokemon", help="pokemon (default), magic, yugioh, lorcana-tcg, ...")
    parser.add_argument("--condition", default="Near Mint", help="default: Near Mint")
    parser.add_argument("--printing", help="e.g. Normal or Holofoil; default: the one that sold most")
    args = parser.parse_args()

    card = find_card(args.card, args.game)
    history = call(
        "price-history",
        {"product_id": card["product_id"], "range": "month"},
        f"no sales history for {title(card)} in the last month",
    )
    sku = pick_sku(history["skus"], args.condition, args.printing)
    rows = [to_row(bucket) for bucket in sku["buckets"]]

    print(title(card))
    print(f"{sku['condition']}, {sku['printing']}, {sku['language']}. Prices in USD.\n")
    for row in [COLUMNS] + rows:
        print("  ".join((cell or "-").rjust(max(len(name), 10)) for cell, name in zip(row, COLUMNS)))
    print(f"\nCopies sold in these {len(rows)} days: {sum(b['quantity_sold'] for b in sku['buckets'])}")

    label = re.sub(r"[^a-z0-9]+", "-", f"{sku['condition']} {sku['printing']}".lower()).strip("-")
    filename = f"{card['product_id']}-{label}.csv"
    with open(filename, "w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows([COLUMNS] + rows)
    print(f"Saved to {filename}")


if __name__ == "__main__":
    main()
