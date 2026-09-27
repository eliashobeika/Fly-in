from graph import Graph, GraphError
from vertex import Vertex
from edge import Edge

def main():
    v1 = Vertex("A")
    v2 = Vertex("B")
    v3 = Vertex("C")

    graph = Graph("A", v1, "C", v3)

    graph.add_vertex(v1)
    graph.add_vertex(v2)
    graph.add_vertex(v3)

    graph.add_edge("A", "B")
    graph.add_edge("B", "C")

    graph.output()

    try:
        graph.add_vertex(v1)
    except GraphError as e:
        print("Caught expected error:", e)

    try:
        graph.add_edge("A", "Z")
    except GraphError as e:
        print("Caught expected error:", e)

if __name__ == "__main__":
    main()