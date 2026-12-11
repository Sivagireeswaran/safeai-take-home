# Grounded or not

A small, deterministic checker that compares each claim in an AI answer with a reference document. It reports the closest evidence and labels the claim as `supported`, `partially_supported`, `contradicted`, or `unsupported`.

## Run it

Requires Python 3.10+ and no dependencies.

```bash
python checker.py --reference "Support is available by email. Refunds are allowed within 30 days." --answer "Refunds are allowed within 30 days."
```

Required facts can be supplied by repeating `--required`; the JSON output then also includes `missing_required_facts`:

```bash
python checker.py --reference reference.txt --answer answer.txt --required "Refunds are allowed within 30 days."
```

The arguments can also be paths to UTF-8 `.txt` files. Output is JSON, one object per answer sentence.

## Test it

```bash
python -m unittest -v
```

The tests cover the three requested examples: supported, unsupported, and partially supported. There is also a contradiction case.

## Examples

Reference: `Refunds are allowed within 30 days of purchase.`

- `Refunds are allowed within 30 days of purchase.` → supported
- `Refunds are always automatic.` → unsupported
- `Customers can request refunds.` → partially supported

## Limitations

This uses token overlap and a small negation heuristic. It can miss paraphrases, misunderstand numbers, and call a claim supported when matching words have a different meaning. A stronger next version would parse structured facts (subjects, predicates, values, and dates) and use explicit contradiction rules.
