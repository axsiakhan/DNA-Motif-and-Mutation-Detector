# DNA Motif and Mutation Detection

A Python program that stores DNA sequences in a Trie (prefix tree) and searches them for exact matches, shared prefixes and single-base mutations. Built by Team TrieMasters.

## Features

- Insert, search for and delete sequences
- Find all sequences that start with a given prefix
- Find stored sequences that differ from a query by exactly one base
- Compare Trie performance with brute-force search
- View the Trie as a tree (desktop version)

## Requirements

Python 3.6 or later, with no extra packages. The desktop version uses Tkinter.

## How to run

```bash
python "app (2).py"   # desktop version
python main.py        # command-line version
python tests.py       # test script
```

## How it works

The Trie is a nested dictionary. Each key is a base (`A`, `T`, `C` or `G`), and `$` marks the end of a stored sequence. Mutation detection tries every single-base substitution and looks each one up.

## Time complexity

`n` is the query length, `m` the number of stored sequences and `t` the number of nodes below a prefix.

| Operation | Trie | Brute force |
|---|---|---|
| Insert | O(n) | |
| Exact search | O(n) | O(mn) |
| Prefix search | O(n + t) | O(mn) |
| Mutation detection | O(n²) | O(mn) |
| Delete | O(n) | |

## Known issues

- `delete()` in `trie.py` raises `KeyError` for a sequence that was never inserted, so `tests.py` stops at that step. Both apps check that a sequence exists before deleting.
- The command-line menu crashes if the choice is not a number.
- Sequences are not saved after the program closes.

## Team

Aasia Khan, Zainab Sajjad and Onaiza Mansoor.
