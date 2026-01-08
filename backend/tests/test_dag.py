import pytest

from main import is_dag, Node, Edge


def test_is_dag_true_simple_line():
    nodes = [Node(id="a", type="input"), Node(id="b", type="text"), Node(id="c", type="output")]
    edges = [
        Edge(source="a", target="b"),
        Edge(source="b", target="c"),
    ]

    assert is_dag(nodes, edges) is True


def test_is_dag_detects_cycle():
    nodes = [
        Node(id="a", type="input"),
        Node(id="b", type="text"),
    ]
    edges = [
        Edge(source="a", target="b"),
        Edge(source="b", target="a"),  # cycle
    ]

    assert is_dag(nodes, edges) is False


def test_is_dag_ignores_edges_without_nodes():
    nodes = [Node(id="a", type="input")]
    edges = [
        Edge(source="missing", target="a"),
        Edge(source="a", target="missing"),
    ]

    assert is_dag(nodes, edges) is True
