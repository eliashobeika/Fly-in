from vertex import Vertex
from vertex_type import VertexType
from edge import Edge
from collections import deque


class GraphError(Exception):
    '''
    Raised when subject rules are broken while building the graph
    (same edge twice, self.start == self.end...)
    '''
    def __init__(self, message: str = "Unknown graph error") -> None:
        super().__init__(message)


class Graph():
    '''
    This class represents the graph, add_vertex and add_edge
    are used to build it, output to debug it. It supports
    the creation of a time expanded residual equivalent graph,
    which is an another instance of the the same class.
    Note: add_edge adds edges both ways, so careful handling of
    capacity is required

    bfs_find_path and bf_find_path can be used for a regular graph,
    although they're mainly for max flow and min cost max flow,
    which are meant to be used on time expanded ones.

    solve, max_flow, min_cost_max_flow and extract_paths operate
    on time expanded residual graphs
    '''
    def __init__(self) -> None:
        self.vertices: dict[str, Vertex] = {}
        self.start: Vertex | None = None
        self.end: Vertex | None = None
        self.nb_of_drones: int

    def add_vertex(self, vertex: Vertex, special: str | None = None) -> None:
        '''
        May raise GraphError

        special can be either "start", "end" or None, once a graph has
        those locked in, they must be changed manually if needed, this function
        throws an error
        '''
        if vertex.name in self.vertices:
            raise GraphError(
                "You tried to add a vertex with a name that is already "
                "in the graph"
            )
        if special == "start":
            if self.start is not None:
                raise GraphError("A graph cannot have more than one start hub")
            if vertex.v_type == VertexType.BLOCKED:
                raise GraphError("Start vertex cannot be blocked")
            self.start = vertex
        if special == "end":
            if self.end is not None:
                raise GraphError("A graph cannot have more than one end hub")
            if vertex.v_type == VertexType.BLOCKED:
                raise GraphError("End vertex cannot be blocked")
            self.end = vertex
        self.vertices[vertex.name] = vertex

    def _add_vertex_residual(
        self,
        og_graph: "Graph",
        vertex: Vertex,
        i: int | None = None,
    ) -> tuple[Vertex, Vertex]:
        '''
        This function turns a vertex A, into a ins and outs gate, with the
        connection in between having the same capacity as A's "max drones"
        attribute. It doesn't
        deal with edges coming in "in_" or out of "out_"

        it returns the 2 gates in a tuple
        '''
        salt = ""
        if i is not None:
            salt = "_" + str(i)
        in_ = Vertex(vertex.name + salt + "_in", 0, 0, VertexType.NORMAL)
        out = Vertex(vertex.name + salt + "_out", 0, 0, VertexType.NORMAL)
        self.vertices[in_.name] = in_
        self.vertices[out.name] = out
        if vertex == og_graph.start or vertex == og_graph.end:
            self._add_edge_residual(in_.name, out.name, og_graph.nb_of_drones)
        else:
            self._add_edge_residual(in_.name, out.name, vertex.max_drones)
        return (in_, out)

    def add_edge(
        self,
        name1: str,
        name2: str,
        max_link_capacity: int = 1,
    ) -> None:
        '''
        May raise GraphError

        Edges are built twice, that makes lookup easier with src and dst, but
        capacity can be mutated if not handled carefully.
        '''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError(
                "You tried to connect a vertex that isn't in the graph"
            )
        for e in self.vertices[name1].edges:
            if e.dst == self.vertices[name2]:
                raise GraphError("Connection already exists")
        for e in self.vertices[name2].edges:
            if e.dst == self.vertices[name1]:
                raise GraphError("Connection already exists")
        self.vertices[name1].add_edge(self.vertices[name2], max_link_capacity)
        self.vertices[name2].add_edge(self.vertices[name1], max_link_capacity)

    def _add_edge_residual(
        self,
        name1: str,
        name2: str,
        max_link_capacity: int = 1,
        cost: int = 0,
    ) -> None:
        '''
        May raise GraphError

        Since the time expanded graph should not allow travel back through
        time, edges are built only in one direction here unlike add_edge,
        but with a reverse (residual) edge to work with max flow
        '''
        if name1 not in self.vertices or name2 not in self.vertices:
            raise GraphError(
                "You tried to connect a vertex that isn't in the graph"
            )

        src = self.vertices[name1]
        dst = self.vertices[name2]

        forward = Edge(src, dst, max_link_capacity, False, cost)
        backward = Edge(dst, src, max_link_capacity, True, -cost)
        backward.cur_link_capacity = max_link_capacity
        forward.reverse = backward
        backward.reverse = forward
        src.edges.append(forward)
        dst.edges.append(backward)

    def output(self) -> None:
        '''
        Displays the graph in adjacency list format
        '''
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
        '''
        T is time we're building for. source and sink are the start
        and end of the new time expanded graph, source is tied only to
        the original graph's start_0_in while sink is tied to all the end_x_out
        zones for all x.

        Priority zones are handled by costs, restricted zones are handled
        by careful linking, zone_0_out is linked to zone_2_in (rather than
        zone_1_in like normal),
        zone_1_out to zone_3_in...

        When solving the graph, restricted zones take 2 turns, a drone moves
        to the connection before it in 1 turn, and arrives on the zone on the
        next turn. This implementation frees up the connection on the same
        turn where the drone moves from the connection to the restricted zones.
        if want the connection to not be freed up until a turn after, uncomment
        this line:

        #if e.dst.v_type != VertexType.RESTRICTED or i % 2 == 0:

        (can also experiment with i % 2 == 1)

        and indent the next
            graph._add_edge_residual(
                out.name, in_.name, e.max_link_capacity, cost
            )

        This makes max flow not optimal anymore since it's a sliding window
        problem, but the solution is only a couple of turns worse well within
        the benchmark limits.
        '''
        graph = Graph()
        if not self.start or not self.end:
            # mostly for mypy
            return graph
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T + 1):
                graph._add_vertex_residual(self, vertex, i)
        # general
        for vertex in self.vertices.values():
            if vertex.v_type == VertexType.BLOCKED:
                continue
            for i in range(0, T):
                out = graph.vertices[
                    vertex.name + "_" + str(i) + "_out"
                ]  # hub_0_out
                self_in = graph.vertices[
                    vertex.name + "_" + str(i + 1) + "_in"
                ]  # hub_1_in
                cost = 1000
                if vertex.v_type == VertexType.PRIORITY:
                    cost = 999
                graph._add_edge_residual(
                    out.name, self_in.name, self.nb_of_drones, cost
                )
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
                    if i + x > T:  # cuz i + 2 can exceed T
                        continue
                    in_ = graph.vertices[
                        e.dst.name + "_" + str(i + x) + "_in"
                    ]  # rand_1_in
                    # if e.dst.v_type != VertexType.RESTRICTED or i % 2 == 0:
                    graph._add_edge_residual(
                        out.name, in_.name, e.max_link_capacity, cost
                    )
        # source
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
        # sink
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
        graph.nb_of_drones = self.nb_of_drones
        return graph

    def bfs_find_path(self) -> list[Edge]:
        '''
        This method ignores cost and capacity, it just finds the shortest path
        defined by number of connections/edges. Faster than bf_find_path, used
        in max_flow to find the correct T, and in parser after building
        the graph to check validity
        '''
        if self.start is None or self.end is None:
            return []

        q: deque[Vertex] = deque([self.start])
        visited: dict[Vertex, Edge] = {}
        seen = {self.start}

        while q:
            current = q.popleft()
            if current == self.end:
                break
            for edge in current.edges:
                neighbor = edge.dst
                # the blocked check is not necessary for time expanded
                # cause we're not adding them but necessary for parser check
                if (neighbor not in seen and edge.capacity
                        and neighbor.v_type != VertexType.BLOCKED):
                    visited[neighbor] = edge
                    seen.add(neighbor)
                    q.append(neighbor)

        if self.end not in seen:
            return []

        path: list[Edge] = []
        current = self.end
        while current != self.start:
            connection = visited[current]
            path.append(connection)
            current = connection.src
        path.reverse()

        return path

    def max_flow(self) -> int:
        '''
        Takes graph built by self.build_time_expanded

        Run repeatedly in solve() until result > self.nb_of_drones,
        used to find the optimal T. While it can work to get
        self.nb_of_drones drones from self.start to self.end in time T,
        it ignores priorities and doesn't optimize for the throughput
        at every time T (secondary metric)

        It is faster than min_cost_max_flow which is why it's used in solve()
        '''
        total = 0

        while True:
            path = self.bfs_find_path()
            if not path:
                break

            bottleneck = min(edge.capacity for edge in path)

            for edge in path:
                if edge.reverse is None:
                    raise RuntimeError("Residual edge is missing")
                edge.cur_link_capacity += bottleneck
                edge.reverse.cur_link_capacity -= bottleneck

            total += bottleneck

        return total

    def bf_find_path(self) -> list[Edge]:
        '''
        Bellman Ford implementation, used in min cost max flow
        to find shortest path in time expanded graph in regards to cost.
        Preferred over Djikstra because of negative residual edge costs.
        '''
        if self.start is None or self.end is None:
            return []
        dist = {v: float("inf") for v in self.vertices.values()}
        prev: dict[Vertex, Edge] = {}
        dist[self.start] = 0
        for _ in range(len(self.vertices) - 1):
            changed = False
            for v in self.vertices.values():
                if dist[v] == float("inf"):
                    continue
                for edge in v.edges:
                    if (edge.capacity > 0
                            and dist[v] + edge.cost < dist[edge.dst]):
                        dist[edge.dst] = dist[v] + edge.cost
                        prev[edge.dst] = edge
                        changed = True
            if not changed:
                break
        if self.end not in prev:
            return []
        path: list[Edge] = []
        cur = self.end
        while cur != self.start:
            path.append(prev[cur])
            cur = prev[cur].src
        path.reverse()
        return path

    def min_cost_max_flow(self) -> None:
        '''
        Intended to be used once optimal T is found,
        uses bf_find_path() to get max flow with min cost,
        which makes it prioritize priority zones
        '''
        total = 0
        while total < self.nb_of_drones:
            path = self.bf_find_path()
            if not path:
                break
            bottleneck = min(edge.capacity for edge in path)
            for edge in path:
                if edge.reverse is None:
                    raise RuntimeError("Residual edge is missing")
                edge.cur_link_capacity += bottleneck
                edge.reverse.cur_link_capacity -= bottleneck
            total += bottleneck

    def extract_paths(
        self,
        graph: "Graph",
        t: int,
    ) -> list[list[tuple[int, str, str, str]]]:
        '''
            Takes graph built by self.build_time_expanded

            Returns list of moves as so:
            (drone_id, vertex_src_name, vertex_dst_name, move_type)
            move_type can be depart, arrive or move. Move is for transit to
            normal vertex, the other 2 have to do with restricted graphs

            Meant to be run after max_flow or min_cost_max_flow. The graph is
            explored path by path, decrementing edge capacity (set by flow
            algo) by 1 on every traversal, placing moves in their correct
            move_list[time_stamp] and with a consistent label, until
            nb_of_drones have arrived to sink (self.end)

            Output is consistent round by round (at each timestamp), but moves
            may not be consistent turn by turn
            (for the renderer), running order_turn is necessary for thatt,
        '''
        def _format(name: str) -> str:
            return "_".join(name.split("_")[:-2])

        move_list: list[list[tuple[int, str, str, str]]] = [
            [] for _ in range(t)
        ]
        if graph.start is None or graph.end is None:
            raise ValueError(
                "Time-expanded graph must have start and end vertices")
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
                if edge is None:
                    raise RuntimeError("Flow is wrong")  # should never run
                edge.cur_link_capacity -= 1
                # Source and sink are not included in the path.
                if cur == graph.start or edge.dst == graph.end:
                    cur = edge.dst
                    continue
                if _format(cur.name) == _format(edge.dst.name):  # wait edges
                    cur = edge.dst
                    continue
                i = int(cur.name.split("_")[-2])
                if i + 2 == int(edge.dst.name.split("_")[-2]):
                    move_list[i].append(
                        (
                            num + 1,
                            _format(cur.name),
                            _format(edge.dst.name),
                            "depart",
                        )
                    )
                    move_list[i + 1].append(
                        (
                            num + 1,
                            _format(cur.name),
                            _format(edge.dst.name),
                            "arrive",
                        )
                    )
                else:
                    move_list[i].append(
                        (
                            num + 1,
                            _format(cur.name),
                            _format(edge.dst.name),
                            "move",
                        )
                    )
                cur = edge.dst
        return move_list

    @staticmethod
    def order_turn(
        moves: list[tuple[int, str, str, str]],
    ) -> list[tuple[int, str, str, str]]:
        '''
        Move: (drone_id, vertex_src_name, vertex_dst_name, move_type)

        Topological sort of move_list outputted by extract_paths

        it makes sure that for every vertex and transit edge (edge before
        restricted nodes),
        drones leave before others arrive to make space..

        ready should never be None since the time_expanded graph is a DAG, but
        in case that happens, it exits safely rather than looping forever.
        '''
        dependencies: dict[int, set[int]] = {}

        for i in range(len(moves)):
            # dependencies[3] = 4 means move 4 must execute before move 3.
            dependencies[i] = set()

        for i, (_, a_src, a_dst, a_kind) in enumerate(moves):
            for j, (_, b_src, b_dst, b_kind) in enumerate(moves):
                if i == j:
                    continue

                zone_blocks = (  # B wants to move into the zone A is on
                    a_src == b_dst
                    and a_kind != "arrive"
                    and b_kind != "depart"
                )

                link_blocks = (  # B wants to move into the link A is on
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

    def relabel_turns(
        self,
        move_list: list[list[tuple[int, str, str, str]]],
    ) -> list[list[tuple[int, str, str, str]]]:
        '''
        Move: (drone_id, vertex_src_name, vertex_dst_name, move_type)

        This is not necessary for correctness but for a prettier output.
        Drones are relabeled in order of first discovered.
        '''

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

    def format_turns(
        self,
        move_list: list[list[tuple[int, str, str, str]]],
    ) -> list[str]:
        '''
        Move: (drone_id, vertex_src_name, vertex_dst_name, move_type)

        returns a list of moves in the required format:
        D(id)-(src_name)-(dst_name)
        '''
        lines: list[str] = []
        for turn in move_list:  # should be sorted by now
            moves = []
            for drone, src, dst, kind in turn:
                if kind == "depart":
                    moves.append(f"D{drone}-{src}-{dst}")
                else:
                    moves.append(f"D{drone}-{dst}")
            lines.append(" ".join(moves))
        return lines

    def solve(self) -> int | None:
        """
        Returns optimal T for building the time expanded graph and running
        min_cost_max_flow

        First checks that the graph is solvable

        Then tries to find optimal T for time expanded graph.
        It runs an exponential search to find upper bound max_t, by building
        the graph
        in increasing T's and running max flow to see if the result > nb_drones

        After finding the upper bound, a binary search is performed to find
        optimal T.
        (Which is the smallest T that satisfies the condition)
        """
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
