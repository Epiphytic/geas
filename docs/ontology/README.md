# Geas repository ontology

Start at `urn:geas:repo:specification` to browse the software. For example,
find the capability whose `tx:command` is `"topic-export"`, follow the inverse
of `tx:partOf` to the Turtle exporter, then follow `tx:verifiedBy` to its tests.
The prefix `tx:` expands to `urn:geas:repo:`.

| Graph | Contents | Tix destination | Source |
| --- | --- | --- | --- |
| [Vocabulary](vocabulary.ttl) | Classes and properties | `/spec/repository/` | `vocabulary` |
| [Specification](specification.ttl) | Observable behavior, CLI commands, implementation and test links | `/spec/repository/` | `specification` |
| [History](history.ttl) | Git changes, GitHub merge metadata and decisions linked by `tx:affects` | `/history/repository/` | `history` |

These graphs document Geas itself. The research ontologies under
[`ontology/`](../../ontology/) have their own evidence and promotion rules.

## Maintaining the graphs

Preserve capability IRIs when names change. Update behavior and evidence together.
Pin evidence to a commit containing the cited implementation. Keep one history
entry per pull request, using GitHub merge metadata once merged. Link decisions
to primary sources and keep prior decisions when they are superseded.

From the repository root, validate the graphs and check CLI coverage with
`uv run pytest -q tests/test_repository_graphs.py`. To check Tix compatibility
locally, append `--preflight` to each import below.

## Publishing to Tix

Use a checkout enrolled in the intended Tix deployment for project `geas`.
Publish reviewed Git files with the same destination and source names each time.

```sh
tix --project geas import turtle /spec/repository/ vocabulary docs/ontology/vocabulary.ttl
tix --project geas import turtle /spec/repository/ specification docs/ontology/specification.ttl
tix --project geas import turtle /history/repository/ history docs/ontology/history.ttl
```

Inspect conflicts before updating an existing remote source. Keep task imports
separate from these three graphs. For a first migration from the live Geas
Beads database, run `bd export | tix --project geas import beads /task/repository/ beads -`.
Check counts, dependencies and completion states before retiring any local data.
