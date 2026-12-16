# TCGplayer API example in Python

This script takes a card name, finds the card on TCGplayer and prints its market price and copies sold for each day of the last month, for one condition and printing. It saves the same rows to a CSV file.

## Run it

You need Python 3.9 or newer and a [Scavio API key](https://dashboard.scavio.dev/sign-up?utm_source=github&utm_medium=readme&utm_campaign=tcgplayer-api-python).

```bash
git clone https://github.com/scavio-ai/tcgplayer-api-python.git
cd tcgplayer-api-python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export SCAVIO_API_KEY="your_key"
python price_history.py "charizard ex 151 199/165"
```

- `--game`: `pokemon` (default), `magic`, `yugioh`, `one-piece-card-game`, `lorcana-tcg` and others.
- `--condition`: `"Near Mint"` (default), `"Lightly Played"`, `"Moderately Played"`, `"Heavily Played"` or `Damaged`.
- `--printing`: for example `Normal` or `Holofoil`. If several printings or languages fit, the one that sold the most is used.

The script uses the first search match and lists up to four others. If it picked the wrong card, add the set name or card number.

## Output

Real output of the command above, run on 2026-12-16:

```text
Other match: Charizard ex - 006/165, SV: Scarlet & Violet 151
Other match: Charizard ex - 183/165, SV: Scarlet & Violet 151
Other match: Mew ex - 151/165, SV: Scarlet & Violet 151
Other match: Mew ex - 151/165, Prize Pack Series Cards
Charizard ex - 199/165, SV: Scarlet & Violet 151
Near Mint, Holofoil, English. Prices in USD.

      date  market_price  quantity_sold  low_sale_price  high_sale_price
2026-12-16        299.31              5          282.99           299.99
2026-12-15        300.28              6          285.00           312.10
2026-12-14        299.87              4          296.96           315.24
2026-12-13        299.91              1          299.99           299.99
2026-12-12        300.37              5          298.81           320.01
2026-12-11        299.05              4          286.01           319.99
2026-12-10        299.99              4          284.99           315.25
2026-12-09        300.27              5          287.00           315.25
2026-12-08        299.38              5          285.51           315.25
2026-12-07        298.79              4          287.00           311.53
2026-12-06        299.35              5          295.83           315.00
2026-12-05        295.83              6          292.23           315.00
2026-12-04        293.45              5          285.00           309.99
2026-12-03        293.15              2          292.20           295.00
2026-12-02        292.42              4          290.73           309.99
2026-12-01        291.99              1          307.43           307.43
2026-11-30        290.73             20          245.49           307.43
2026-11-29        288.86             12          280.00           309.97
2026-11-28        283.04              6          279.59           299.99
2026-11-27        280.90             17          273.38           299.99
2026-11-26        279.59              3          235.50           299.99
2026-11-25        278.80              6          268.00           299.95
2026-11-24        279.38              2          271.35           299.94
2026-11-23        280.14             15          270.18           298.00
2026-11-22        280.58              3          271.49           278.47
2026-11-21        281.98              1          299.98           299.98
2026-11-20        279.23              2          271.69           274.95
2026-11-19        281.34              2          275.00           278.38
2026-11-18        282.62              1          217.19           217.19
2026-11-17        281.13              0               -                -

Copies sold in these 30 days: 156
Saved to 517045-near-mint-holofoil.csv
```

- `date`: the day, newest first. The numbers for the newest day can still change.
- `market_price`: TCGplayer's market price on that day, for this condition and printing.
- `quantity_sold`: copies sold that day.
- `low_sale_price`, `high_sale_price`: the lowest and highest sale price that day, without shipping. A day with no sales shows `-`, and an empty cell in the CSV.

## Cost

One run costs 2 credits: 1 search (1 credit) + 1 price history (1 credit) = 2. Calls that return an error are not charged. A search that finds no card, for example because `--game` is misspelled, still costs 1 credit.

## What it does not do

- It does not list single sales. Each row covers one day.
- It does not show live offers, buylist prices or product reviews.
- It covers the US marketplace only, in US dollars.

For every endpoint, see the [TCGplayer API](https://scavio.dev/tcgplayer-api?utm_source=github&utm_medium=readme&utm_campaign=tcgplayer-api-python).

Not affiliated with TCGplayer.
