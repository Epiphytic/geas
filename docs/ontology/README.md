# Geas repository ontology

Start at `urn:geas:repo:specification` to browse the software. For example,
find the capability whose `tx:command` is `"topic-export"`, follow the inverse
of `tx:partOf` to the Turtle exporter, then follow `tx:verifiedBy` to its tests.
The prefix `tx:` expands to `urn:geas:repo:`.

| Graph | Contents | Tix destination | Source |
| --- | --- | --- | --- |
| [Vocabulary](vocabulary.ttl) | Classes and properties | `/spec/repository/` | `vocabulary` |
| [Specification](specification.ttl) | Observable behavior, CLI commands, implementation and test links | `/spec/repository/` | `specification` |
| [History](history.ttl) | Git changes, GitHub merge metadata and decisions linked by `tx:affects` | `/history/repository/` | `history-v2` |
| [PR 22](history-pr22.ttl) | Repository graphs and review policy | `/history/repository/` | `history-pr22-v2` |

These graphs document Geas itself. The research ontologies under
[`ontology/`](../../ontology/) have their own evidence and promotion rules.

Load all four Turtle files together. On Tix, select `history-v2` and
`history-pr22-v2` for the current history. They supersede the immutable
`history` and `history-pr22` sources. The original history incorrectly attributed
skill write-back to PR 18. PR 19 introduced it. The revised [PR 22 entry](history-pr22.ttl)
also covers the review policy and omits the transient open status.

## Maintaining the graphs

Preserve capability IRIs when names change. Update behavior and evidence together.
Pin evidence to a commit containing the cited implementation. Keep one history
IRI per pull request. After merge, append its GitHub merge commit, merge time
and merged state in a new file and Tix source such as `history-pr22-merged`
using the same subject (`tx:pr22`). Leave provisional state out of new records. Link decisions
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
tix --project geas import turtle /history/repository/ history-v2 docs/ontology/history.ttl
tix --project geas import turtle /history/repository/ history-pr22-v2 docs/ontology/history-pr22.ttl
```

Skip previously published immutable history sources. Keep task imports
separate from the RDF imports. The initial migration to project `geas` on
`https://tix.dev.epiphytic.org` used `/task/repository/` and source `beads`.
The export exceeded the CLI's 64 KiB input limit. It was split into two JSONL
batches, keeping the `geas-xh0` epic and its children together and all other
issues together. Each batch contained every dependency target it referenced.
Replaying the same batches with `tix --project geas import beads /task/repository/ beads -`
on standard input skips unchanged records. Review later changes in Tix before
reimporting local data.
