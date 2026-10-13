from vertex import Vertex, VertexType

class GraphError(Exception):
    def __init__(self, message: str = "Unknown graph error") -> None:
        super().__init__(message)

class Graph():
    def __init__(self):
        self.vertices: dict[str, Vertex] = {}
        self.start: Vertex | None = None
        self.end: Vertex | None = None
        self.move_list: list[list[tuple[str, str]]]
    
    def add_vertex(self, vertex: Vertex, special: str | None = None):
        if vertex.name in self.vertices:
            raise GraphError("You tried to add a vertex with a name that is already in the graph")
        if special == "start":
            if self.start != None:
                raise GraphError("A graph cannot have more than one start hub")
            if vertex.v_type == VertexType.BLOCKED:
                raise GraphError("Start vertex cannot be blocked")
            self.start = vertex
        if special == "end":
            if self.end != None:
                raise GraphError("A graph cannot have more than one end hub")
            if vertex.v_type == VertexType.BLOCKED:
                raise GraphError("End vertex cannot be blocked")
            self.end = vertex
        self.vertices[vertex.name] = vertex

    def add_edge(self, name1: str, name2: str, max_link_capacity: int = 1):
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        self.vertices[name1].add_edge(self.vertices[name2], max_link_capacity)
        self.vertices[name2].add_edge(self.vertices[name1], max_link_capacity)
        
    def output(self):
        for vertex in self.vertices.values():
            if len(vertex.edges) != 0:
                print(vertex.name + ": " + vertex.edges[0].dst.name, end="")
                for edge in vertex.edges[1:]:
                    print(", " + edge.dst.name, end="")
                print()
