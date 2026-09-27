from vertex import Vertex

class GraphError(Exception):
    def __init__(self, message: str = "Unknown graph error") -> None:
        super().__init__(message)

class Graph():
    def __init__(self, s_name: str, s_data: Vertex, e_name: str, e_data: Vertex):
        self.start: tuple[str, Vertex] = (s_name, s_data)
        self.end: tuple[str, Vertex] = (e_name, e_data)
        self.vertices: dict[str, Vertex] = {}
    
    def add_vertex(self, vertex: Vertex):
        if vertex.name in self.vertices:
            raise GraphError("You tried to add a vertex with a name that is already in the graph")
        self.vertices[vertex.name] = vertex

    def add_edge(self, name1: str, name2: str, max_link_capacity: int = 1):
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        self.vertices[name1].add_edge(self.vertices[name2], max_link_capacity)
        self.vertices[name2].add_edge(self.vertices[name1], max_link_capacity)

    def output(self):
        for vertex in self.vertices.values():
            print(vertex.name + ": " + vertex.edges[0].dst.name, end="")
            for edge in vertex.edges[1:]:
                print(", " + edge.dst.name, end="")
            print()
