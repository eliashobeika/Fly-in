from vertex import Vertex, VertexType
from edge import Edge
from collections import deque

class GraphError(Exception):
    def __init__(self, message: str = "Unknown graph error") -> None:
        super().__init__(message)

class Graph():
    def __init__(self):
        self.vertices: dict[str, Vertex] = {}
        self.start: Vertex | None = None
        self.end: Vertex | None = None
        self.move_list: list[list[tuple[str, str]]] = []
        self.nb_of_drones: int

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

    def _add_vertex_residual(self, vertex: Vertex, i: int | None = None):
        '''this is assumed to run before _add_edge_residual, thus the edge stuff has to be dealt with by the latter, i is for time expanded in particular'''
        salt = ""
        if i != None:
            salt = "_" + str(i)
        in_ = Vertex(vertex.name + salt + "_in", 0, 0, VertexType.NORMAL)
        out = Vertex(vertex.name + salt +"_out", 0, 0, VertexType.NORMAL)
        self.vertices[in_.name] = in_
        self.vertices[out.name] = out
        self._add_edge_residual(in_.name, out.name, vertex.max_drones)
        return (in_, out)

    def add_edge(self, name1: str, name2: str, max_link_capacity: int = 1):
        '''bidirectional_edges'''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        self.vertices[name1].add_edge(self.vertices[name2], max_link_capacity)
        self.vertices[name2].add_edge(self.vertices[name1], max_link_capacity)
    
    def _add_edge_residual(self, name1: str, name2: str, max_link_capacity: int = 1):
        '''unidirectional_edges, must be run on in and out edges in residual graph'''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        
        src = self.vertices[name1]
        dst = self.vertices[name2]

        forward = Edge(src, dst, max_link_capacity)
        backward = Edge(dst, src, max_link_capacity, True)
        backward.cur_link_capacity = max_link_capacity
        forward.reverse = backward
        backward.reverse = forward
        src.edges.append(forward)
        dst.edges.append(backward)

    def output(self):
        for vertex in self.vertices.values():
            print(vertex.name + ": ", end="")
            flag: bool = False
            for edge in vertex.edges:
                if edge.capacity != 0: #dont show reverse edges
                    if not flag:
                        flag = True
                        print(edge.dst.name, end="")
                    else:
                        print(", " + edge.dst.name, end="")
            print()

    def build_time_expanded(self, T: int = 2) -> "Graph":
        graph = Graph()
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T + 1):
                graph._add_vertex_residual(vertex, i)
        #general
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T):
                out = graph.vertices[vertex.name + "_" + str(i) + "_out"] #hub_0_out
                self_in = graph.vertices[vertex.name + "_" + str(i + 1) + "_in"] #hub_1_in
                graph._add_edge_residual(out.name, self_in.name, self.nb_of_drones)
                for e in vertex.edges:
                    if e.dst.v_type == VertexType.BLOCKED:
                        continue
                    x = 1
                    if e.dst.v_type == VertexType.RESTRICTED:
                        x = 2
                    if i + x > T: #cuz i + 2 can exceed T
                        continue
                    in_ = graph.vertices[e.dst.name + "_" + str(i + x) + "_in"] #rand_1_in
                    graph._add_edge_residual(out.name,in_.name, e.max_link_capacity)
        #source
        start: Vertex = graph.vertices[self.start.name + "_0_in"]
        source: Vertex = Vertex("source", 0, 0)
        graph.vertices["source"] = source
        source.cur_drones = self.nb_of_drones
        graph._add_edge_residual("source", start.name, self.nb_of_drones)
        #sink
        ends: list[Vertex] = []
        sink = Vertex("sink", 0, 0)
        graph.vertices["sink"] = sink
        for i in range(0, T + 1):
            ends.append(graph.vertices[self.end.name + "_" + str(i) + "_out"])
        for end in ends:
            graph._add_edge_residual(end.name, "sink", self.nb_of_drones)
        
        graph.start = source
        graph.end = sink
        return graph

    def bfs_find_path(self) -> list[Edge]:
        #guard
        if self.start == self.end:
            return []

        #solve
        q: deque[Vertex] = deque([self.start])
        visited: dict[Vertex, Edge | None] = {self.start: None} #vertex is key and the edge it came from is value
        
        while q:
            curr = q.popleft()
            if curr == self.end:
                break
            for edge in curr.edges:
                neighbor = edge.dst
                if neighbor not in visited and edge.capacity:
                    visited[neighbor] = edge
                    q.append(neighbor)
        
        if self.end not in visited:
            return []
        
        path: list[Edge] = []
        curr: Vertex = self.end
        while(curr != self.start):
            connection = visited[curr]
            path.append(connection)
            curr = connection.src
        path.reverse()

        return path

    def max_flow(self) -> int:
        total = 0

        while True:
            path = self.bfs_find_path()       # shortest augmenting path, or [] if none
            if not path:                            # no path with spare capacity: done
                break

            bottleneck = min(edge.capacity for edge in path)   # tightest edge limits the flow

            for edge in path:
                edge.cur_link_capacity += bottleneck           # forward edge: less room left
                edge.reverse.cur_link_capacity -= bottleneck   # reverse edge: more room (can undo)

            total += bottleneck

        return total
    
    def solve(self):
        T = 0
        num = 0
        while num < self.nb_of_drones:
            T += 1
            graph = self.build_time_expanded(T)
            num = graph.max_flow()
        return T