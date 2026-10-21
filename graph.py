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
        name: str = "a"
        while True:
            try:
                source = Vertex(name, 0, 0)
                break
            except GraphError:
                name += "a"
        graph.vertices["source"] = source
        source.cur_drones = self.nb_of_drones
        for i in range(0, T + 1):
            start = graph.vertices[self.start.name + "_" + str(i) + "_in"]
            graph._add_edge_residual("source", start.name, self.nb_of_drones)
        #sink
        ends: list[Vertex] = []
        name = "b"
        while True:
            try:
                sink = Vertex(name, 0, 0)
                break
            except GraphError:
                name += "b"
        graph.vertices["sink"] = sink
        for i in range(0, T + 1):
            ends.append(graph.vertices[self.end.name + "_" + str(i) + "_out"])
        for end in ends:
            graph._add_edge_residual(end.name, "sink", self.nb_of_drones)
        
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
        move_list: list[list[tuple[str, str, int, str]]] = []
        move_buffer: list[tuple[str, str, int, str]] = []
        for i in range(t):
            cur_moves: list[tuple[str, str, int, str]] = []
            cur_moves += move_buffer
            move_buffer = []
            for vertex in self.vertices.values():
                name: str = vertex.name + "_" + str(i) + "_out"
                if name not in graph.vertices:
                    continue
                for e in graph.vertices[name].edges:
                    if e.dst == graph.end or e.is_reverse: #graph.end here is sink
                        continue
                    flow: int = e.cur_link_capacity
                    if flow == 0:
                        continue
                    src_name: str = vertex.name
                    dst_name: str = "_".join(e.dst.name.split("_")[:-2])
                    dst_turn = int(e.dst.name.split("_")[-2])
                    if src_name == dst_name:
                        continue
                    if dst_turn - i == 2:
                        cur_moves.append((src_name, dst_name, flow, "depart"))
                        move_buffer.append((src_name, dst_name, flow, "arrive"))
                    else:
                        cur_moves.append((src_name, dst_name, flow, "move"))
            move_list.append(cur_moves)
        return move_list

    @staticmethod
    def order_turn(moves):
        count = len(moves)

        # must_come_after[i] = indexes of moves that can only run once move i has run
        must_come_after = [[] for _ in range(count)]

        # waiting_on[j] = how many moves still have to run before move j can run
        waiting_on = [0] * count

        for i, a in enumerate(moves):
            for j, b in enumerate(moves):
                if i == j:
                    continue

                # Zone rule: a must vacate a zone before b enters it
                a_leaves_its_zone = a[3] != "arrive"   # an arriving drone is already on the link
                b_enters_a_zone = b[3] != "depart"     # a departing drone doesn't land anywhere yet
                zone_blocks = a_leaves_its_zone and b_enters_a_zone and a[0] == b[1]

                # Link rule: a drone arriving frees the link, so it must run
                # before a drone departing onto that same link (undirected, hence the sets)
                same_link = {a[0], a[1]} == {b[0], b[1]}
                link_blocks = a[3] == "arrive" and b[3] == "depart" and same_link

                if zone_blocks or link_blocks:
                    must_come_after[i].append(j)
                    waiting_on[j] += 1

        runnable = [i for i in range(count) if waiting_on[i] == 0]
        ordered = []

        while runnable:
            i = runnable.pop()
            ordered.append(moves[i])
            for j in must_come_after[i]:
                waiting_on[j] -= 1
                if waiting_on[j] == 0:
                    runnable.append(j)

        # len(ordered) < count means a cycle (e.g. a swap)
        return ordered

    def format_turns(self, move_list):
        start = self.start.name
        drone_count = self.nb_of_drones
        # Drones waiting in each zone, oldest first (all drones begin in the start zone)
        drones_at_zone = {start: deque(range(1, drone_count + 1))}
        # Drones currently travelling along a restricted link, keyed by (src, dst)
        drones_on_link = {}
        lines = []

        for turn in move_list:          # already sorted
            parts = []
            for src, dst, flow, kind in turn:
                for _ in range(flow):
                    if kind == "arrive":
                        drone = drones_on_link[(src, dst)].popleft()
                    else:
                        drone = drones_at_zone[src].popleft()

                    if kind == "depart":
                        # Drone is now on the link, so it's reported by connection name
                        drones_on_link.setdefault((src, dst), deque()).append(drone)
                        parts.append(f"D{drone}-{src}-{dst}")
                    else:
                        # "move" or "arrive": drone lands in dst
                        drones_at_zone.setdefault(dst, deque()).append(drone)
                        parts.append(f"D{drone}-{dst}")
            lines.append(" ".join(parts))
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
        