from vertex import Vertex

#TODO: deal with zones having same coords

class GraphError(Exception):
    def __init__(self, message: str = "Unknown graph error") -> None:
        super().__init__(message)

class Graph():
    def __init__(self, s_name: str, s_data: Vertex, e_name: str, e_data: Vertex):
        self.start: tuple[str, Vertex] = (s_name, s_data)
        self.end: tuple[str, Vertex] = (e_name, e_data)
        self.vertices: dict[str, Vertex] = {}
        self.start: Vertex | None = None
        self.end: Vertex | None = None
    
    def add_vertex(self, vertex: Vertex, start: bool = False, end: bool = False):
        if vertex.name in self.vertices:
            raise GraphError("You tried to add a vertex with a name that is already in the graph")
        if start and end:
            raise GraphError("A vertex cannot be start and end at the same time")
        if start == True:
            if self.start != None:
                raise GraphError("A graph cannot have more than one start hub")
            self.start = start
        if end == True:
            if self.end:
                raise GraphError("A graph cannot have more than one end hub")
            self.end = end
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
    
    
