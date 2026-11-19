# Contributing to The Indian Trader

Thanks for helping. Small, focused changes are easiest to review.

## Getting set up

```bash
git clone https://github.com/shanthoshkv/the-indian-trader
cd the-indian-trader
pip install -e .   # Python 3.11+, standard library only at runtime
```

## Check your change

```bash
python -m unittest discover -s tests -v   # offline, no network
# without installing: PYTHONPATH=src python -m unittest discover -s tests (PowerShell: $env:PYTHONPATH = "src")
```

## Pull requests

1. Open an issue first for anything bigger than a bug fix or doc tweak.
2. Branch from `main`, keep the diff small, one concern per PR.
3. Make sure the check above passes and CI is green.
4. Describe what changed and why. Add a line to `CHANGELOG.md` under **Unreleased** for user-visible changes.

## Good first issues

Look for the [`good first issue`](https://github.com/shanthoshkv/the-indian-trader/labels/good%20first%20issue) label. Comment on one to claim it.

## Questions

Use [Discussions](https://github.com/shanthoshkv/the-indian-trader/discussions) for questions and ideas, Issues for bugs and concrete requests.

By contributing you agree your work is released under this repository's license.
