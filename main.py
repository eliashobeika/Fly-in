from graph import Graph, GraphError
from vertex import Vertex
from edge import Edge
from renderer import Renderer

def main():
    v1 = Vertex("A", 0, 0)
    v2 = Vertex("B", 1, 0)
    v3 = Vertex("C", 0, 1)

    graph = Graph("A", v1, "C", v3)

    graph.add_vertex(v1)
    graph.add_vertex(v2)
    graph.add_vertex(v3)
    graph.add_vertex(Vertex("D", 2, 0))
    graph.add_vertex(Vertex("E", 3, 0))
    graph.add_vertex(Vertex("F", 4, 0))
    graph.add_vertex(Vertex("G", 1, 1))
    graph.add_vertex(Vertex("H", 2, 1))
    graph.add_vertex(Vertex("I", 3, 1))
    graph.add_vertex(Vertex("J", 4, 1))
    graph.add_vertex(Vertex("K", 0, 2))
    graph.add_vertex(Vertex("L", 1, 2))
    graph.add_vertex(Vertex("M", 2, 2))
    graph.add_vertex(Vertex("N", 3, 2))
    graph.add_vertex(Vertex("O", 4, 2))
    graph.add_vertex(Vertex("P", 0, 3))
    graph.add_vertex(Vertex("Q", 2, 3))
    graph.add_vertex(Vertex("R", 4, 3))
    graph.add_vertex(Vertex("S", 6, 1))
    graph.add_vertex(Vertex("T", 7, 2))
    graph.add_vertex(Vertex("U", 8, 0))
    graph.add_vertex(Vertex("V", 8, 4))
    graph.add_vertex(Vertex("W", 10, 2))

    graph.add_edge("A", "B")
    graph.add_edge("B", "C")
    graph.add_edge("A", "C")
    graph.add_edge("K", "C")
    graph.add_edge("G", "M")

    graph.output()

    try:
        graph.add_vertex(v1)
    except GraphError as e:
        print("Caught expected error:", e)

    try:
        graph.add_edge("A", "Z")
    except GraphError as e:
        print("Caught expected error:", e)

    renderer = Renderer(graph)
    renderer.run()

if __name__ == "__main__":
    main()