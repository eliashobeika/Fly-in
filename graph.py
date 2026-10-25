from vertex import Vertex
from vertex_type import VertexType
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

    def _add_vertex_residual(self, og_graph: "Graph", vertex: Vertex, i: int | None = None):
        '''this is assumed to run before _add_edge_residual, thus the edge stuff has to be dealt with by the latter, i is for time expanded in particular'''
        salt = ""
        if i != None:
            salt = "_" + str(i)
        in_ = Vertex(vertex.name + salt + "_in", 0, 0, VertexType.NORMAL)
        out = Vertex(vertex.name + salt +"_out", 0, 0, VertexType.NORMAL)
        self.vertices[in_.name] = in_
        self.vertices[out.name] = out
        if vertex == og_graph.start or vertex == og_graph.end:
            self._add_edge_residual(in_.name, out.name, og_graph.nb_of_drones)
        else:
            self._add_edge_residual(in_.name, out.name, vertex.max_drones)
        return (in_, out)

    def add_edge(self, name1: str, name2: str, max_link_capacity: int = 1):
        '''bidirectional_edges'''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        self.vertices[name1].add_edge(self.vertices[name2], max_link_capacity)
        self.vertices[name2].add_edge(self.vertices[name1], max_link_capacity)
    
    def _add_edge_residual(self, name1: str, name2: str, max_link_capacity: int = 1, cost: int = 0):
        '''unidirectional_edges, must be run on in and out edges in residual graph'''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError("You tried to connect a vertex that isn't in the graph")
        
        src = self.vertices[name1]
        dst = self.vertices[name2]

        forward = Edge(src, dst, max_link_capacity, False, cost)
        backward = Edge(dst, src, max_link_capacity, True, -cost)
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
                if not edge.is_reverse:
                    if not flag:
                        flag = True
                        print(edge.dst.name, end="")
                    else:
                        print(", " + edge.dst.name, end="")
            print()

    def build_time_expanded(self, T: int = 1) -> "Graph":
        graph = Graph()
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T + 1):
                graph._add_vertex_residual(self, vertex, i)
        #general
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T):
                out = graph.vertices[vertex.name + "_" + str(i) + "_out"] #hub_0_out
                self_in = graph.vertices[vertex.name + "_" + str(i + 1) + "_in"] #hub_1_in
                cost = 1000
                if vertex.v_type == VertexType.PRIORITY:
                    cost = 999
                graph._add_edge_residual(out.name, self_in.name, self.nb_of_drones, cost)
                for e in vertex.edges:
                    if e.dst.v_type == VertexType.BLOCKED:
                        continue
                    x = 1
                    cost = 1000
                    if e.dst.v_type == VertexType.RESTRICTED:
                        x = 2
                        cost = 2000
                    elif e.dst.v_type == VertexType.PRIORITY:
                        cost = 999
                    if i + x > T: #cuz i + 2 can exceed T
                        continue
                    in_ = graph.vertices[e.dst.name + "_" + str(i + x) + "_in"] #rand_1_in
                    #if e.dst.v_type != VertexType.RESTRICTED or i % 2 == 0:
                    graph._add_edge_residual(out.name,in_.name, e.max_link_capacity, cost)
        #source
        name: str = "a"
        while True:
            try:
                source = Vertex(name, 0, 0)
                break
            except GraphError:
                name += "a"
        graph.vertices[source.name] = source
        source.cur_drones = self.nb_of_drones
        start = graph.vertices[self.start.name + "_0_in"]
        graph._add_edge_residual(source.name, start.name, self.nb_of_drones)
        #sink
        ends: list[Vertex] = []
        name = "b"
        while True:
            try:
                sink = Vertex(name, 0, 0)
                break
            except GraphError:
                name += "b"
        graph.vertices[sink.name] = sink
        for i in range(0, T + 1):
            ends.append(graph.vertices[self.end.name + "_" + str(i) + "_out"])
        for end in ends:
            graph._add_edge_residual(end.name, sink.name, self.nb_of_drones)
        
        graph.start = source
        graph.end = sink
        return graph

    def bfs_find_path(self) -> list[Edge]:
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
            path = self.bfs_find_path()
            if not path:
                break

            bottleneck = min(edge.capacity for edge in path)

            for edge in path:
                edge.cur_link_capacity += bottleneck
                edge.reverse.cur_link_capacity -= bottleneck

            total += bottleneck

        return total

    def extract_paths(self, graph: "Graph", t: int):
        def _format(name: str) -> str:
            return "_".join(name.split("_")[:-2])
        
        move_list: list[list[tuple[int, str, str, str]]] = [[] for _ in range(t)]
        for num in range(self.nb_of_drones):
            cur: Vertex = graph.start
            while cur != graph.end:
                edge: Edge | None = None
                for e in cur.edges:
                    if e.is_reverse:
                        continue
                    if e.cur_link_capacity == 0:
                        continue
                    edge = e
                    break
                if edge == None:
                    raise RuntimeError("Flow is wrong") #should never run
                edge.cur_link_capacity -= 1
                if cur == graph.start or edge.dst == graph.end: #source and sink are not included in path 
                    cur = edge.dst
                    continue
                if _format(cur.name) == _format(edge.dst.name): #wait edges
                    cur = edge.dst
                    continue
                i = int(cur.name.split("_")[-2])
                if i + 2 == int(edge.dst.name.split("_")[-2]):
                    move_list[i].append((num + 1, _format(cur.name), _format(edge.dst.name), "depart"))
                    move_list[i + 1].append((num + 1, _format(cur.name), _format(edge.dst.name), "arrive"))
                else:
                    move_list[i].append((num + 1, _format(cur.name), _format(edge.dst.name), "move"))
                cur = edge.dst
        return move_list

    @staticmethod
    def order_turn(moves: list[tuple[int, str, str, str]]) -> list[tuple[int, str, str, str]]:
        dependencies: dict[int, set[int]] = {}

        for i in range(len(moves)):
            dependencies[i] = set() #dependencies[3] = 4, means move 4 must execute before move 3

        for i, (_, a_src, a_dst, a_kind) in enumerate(moves):
            for j, (_, b_src, b_dst, b_kind) in enumerate(moves):
                if i == j:
                    continue

                zone_blocks = ( #B wants to move into the zone A is on
                    a_src == b_dst
                    and a_kind != "arrive"
                    and b_kind != "depart"
                )

                link_blocks = ( #B wants to move into the link A is on
                    {a_src, a_dst} == {b_src, b_dst}
                    and a_kind == "arrive"
                    and b_kind == "depart"
                )

                if zone_blocks or link_blocks:
                    dependencies[j].add(i)  # j depends on i

        ordered = []
        remaining = set(range(len(moves)))

        while remaining:
            ready = []

            for i in remaining:
                if not (dependencies[i] & remaining):
                    ready.append(i)

            if not ready:
                break  # Cycle: no valid ordering

            for i in ready:
                ordered.append(moves[i])
                remaining.remove(i)

        return ordered

    def relabel_turns(self, move_list: list[list[tuple[int, str, str, str]]]) -> list[list[tuple[int, str, str, str]]]:
        # takes the ordered move_list btw
        label_swap: dict[int, int] = {}
        counter: int = 1
        new_move_list: list[list[tuple[int, str, str, str]]] = []
        for round in move_list:
            new_round: list[tuple[int, str, str, str]] = []
            for move in round:
                num, src, dst, kind = move
                if num not in label_swap:
                    label_swap[num] = counter
                    counter += 1
                new_round.append((label_swap[num], src, dst, kind))
            new_move_list.append(new_round)
        return new_move_list

    def format_turns(self, move_list: list[tuple[int, str, str, str]]) -> list[str]:
        lines: list[str] = []
        for turn in move_list: #should be sorted by now
            moves = []
            for drone, src, dst, kind in turn:
                if kind == "depart":
                    moves.append(f"D{drone}-{src}-{dst}")
                else:
                    moves.append(f"D{drone}-{dst}")
            lines.append(" ".join(moves))
        return lines

    def solve(self) -> int:
        if self.bfs_find_path() == []:
            return None

        max_t = 1
        while self.build_time_expanded(max_t).max_flow() < self.nb_of_drones:
            max_t *= 2

        lo = max_t // 2 + 1
        hi = max_t
        while lo < hi:
            mid = lo + (hi - lo) // 2
            if self.build_time_expanded(mid).max_flow() >= self.nb_of_drones:
                hi = mid
            else:
                lo = mid + 1
        return lo
        