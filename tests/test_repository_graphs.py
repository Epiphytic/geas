"""Keep the Tix repository graphs aligned with the Geas command surface."""

import argparse
import re
from graphlib import TopologicalSorter
from pathlib import Path

from rdflib import RDF, RDFS, Graph, Namespace

from research_agent.cli import _build_parser

ROOT = Path(__file__).resolve().parents[1]
TX = Namespace("urn:geas:repo:")


def _check_source(link: str) -> None:
    prefix, separator, path = link.partition("/blob/")
    assert separator and prefix == "https://github.com/Epiphytic/geas"
    revision, relative = path.split("/", 1)
    assert re.fullmatch(r"[0-9a-f]{40}", revision)
    target = (ROOT / relative).resolve()
    assert target.is_relative_to(ROOT) and target.is_file(), link


def test_repository_graphs() -> None:
    graph = Graph()
    directory = ROOT / "docs" / "ontology"
    for path in sorted(directory.glob("*.ttl")):
        graph.parse(path, format="turtle")
    vocabulary = Graph().parse(directory / "vocabulary.ttl", format="turtle")
    for name in graph.objects(None, RDF.type):
        if str(name).startswith(str(TX)):
            assert (name, RDF.type, RDFS.Class) in vocabulary
    for predicate in set(graph.predicates()):
        if str(predicate).startswith(str(TX)):
            assert (predicate, RDF.type, RDF.Property) in vocabulary
    assert (TX.history, RDF.type, TX.History) in graph

    capabilities = set(graph.subjects(RDF.type, TX.Capability))
    assert set(graph.subjects(TX.command)) <= capabilities
    commands = next(
        action.choices
        for action in _build_parser()._actions
        if isinstance(action, argparse._SubParsersAction)
    )
    assert sorted(str(cmd) for cmd in graph.objects(None, TX.command)) == sorted(commands)
    for subject in capabilities:
        assert graph.value(subject, RDFS.label) and graph.value(subject, RDFS.comment)
        seen = set()
        current = subject
        while current != TX.specification:
            assert current in capabilities and current not in seen
            seen.add(current)
            current = graph.value(current, TX.partOf, any=False)
        for relation in (TX.implementedBy, TX.verifiedBy):
            links = list(graph.objects(subject, relation))
            assert links
            for link in links:
                _check_source(str(link))

    entries = set(graph.objects(TX.history, TX.includes))
    assert entries == {
        subject
        for kind in (TX.PullRequest, TX.Commit, TX.Decision)
        for subject in graph.subjects(RDF.type, kind)
    }
    assert (TX.pr19, TX.affects, TX.writeback) in graph
    assert (TX.pr18, TX.affects, TX.writeback) not in graph
    order = TopologicalSorter()
    for entry in entries:
        targets = set(graph.objects(entry, TX.affects))
        assert targets and targets <= capabilities | {TX.specification}
        previous = set(graph.objects(entry, TX.follows))
        assert previous <= entries
        order.add(entry, *previous)
        if (entry, RDF.type, TX.Decision) in graph:
            assert graph.value(entry, TX.recordedIn) in entries
            evidence = list(graph.objects(entry, TX.evidence))
            assert evidence
            for link in evidence:
                _check_source(str(link))
        else:
            assert graph.value(entry, TX.url)
    order.prepare()  # Raises CycleError for circular history.
