from vertex import Vertex, VertexError
from vertex_type import VertexType
from graph import Graph, GraphError
from edge import EdgeError


class ParserError(Exception):
    '''
    Raised when a config file has an invalid line

    it adds the line detected as a prefix to the message
    '''
    def __init__(self, line_no: int | None,
                 message: str = "Unknown Parser Error") -> None:
        if line_no is not None:
            prefix = f"Line {line_no}: "
        else:
            prefix = ""
        super().__init__(f"{prefix}{message}")


class ZoneData():
    '''
    Data needed to build a Vertex
    '''
    def __init__(self) -> None:
        self.name: str
        self.x: int
        self.y: int
        self.special: str = ""
        self.v_type: VertexType = VertexType.NORMAL
        self.color: str | None = None
        self.max_drones: int = 1
        self.line: int


class ConnectionData():
    '''
    Data needed to build an edge
    '''
    def __init__(self) -> None:
        self.src: str
        self.dst: str
        self.max_link_capacity: int = 1
        self.line: int


class Parser():
    '''
    Parsing was divided into 2 functions

    parse_config checks the format of the config file, and stores the parsed
    data in class fields

    build_config builds the graph from class fields while
    checking for graph logicerrors raised from graph,
    vertex and edges related functions
    '''
    def __init__(self) -> None:
        '''parse_config will fill those fields'''
        self.data: list[ZoneData | ConnectionData] = []
        self.data_is_parsed: bool = False
        self.nb_of_drones: int | None = None

    def parse_config(self, filename: str) -> None:
        '''
        Only checks the format of the config file and stores data
        in class fields.

        Updates fields everytime it is rerun.
        '''
        # resetting stuff
        self.data = []
        self.data_is_parsed = False
        # parsing
        first_line_done: bool = False
        line_counter: int = 0
        try:
            with open(filename, "r") as file:
                for raw in file:
                    line_counter += 1
                    line = raw.split("#", 1)[0].strip()
                    if line == "":
                        continue
                    pair = line.split(":", 1)
                    if len(pair) != 2:
                        raise ParserError(
                            line_counter,
                            "Line in config file did not follow the format: "
                            "<type>: <data>",
                        )
                    d_type: str = pair[0].strip()
                    data: str = pair[1].strip()
                    if first_line_done is False:
                        if d_type != "nb_drones":
                            raise ParserError(
                                line_counter,
                                "First effective line did not follow format: "
                                "nb_drones: <int>",
                            )
                        try:
                            self.nb_of_drones = int(data)
                        except ValueError:
                            raise ParserError(
                                line_counter,
                                "nb_drones value should be an int",
                            )
                        if self.nb_of_drones < 1:
                            raise ParserError(
                                line_counter,
                                "nb_drones should be >= 1",
                            )
                        first_line_done = True
                        continue
                    match d_type:
                        case "start_hub" | "end_hub" | "hub":
                            z = ZoneData()
                            if d_type == "start_hub":
                                z.special = "start"
                            elif d_type == "end_hub":
                                z.special = "end"
                            # splitting metadata and mandatory data
                            hub_data = data.split("[")
                            len_hub_data = len(hub_data)
                            if len_hub_data > 2:
                                raise ParserError(
                                    line_counter,
                                    "Format should be <hub_type>: "
                                    "<name> <x_coord> <y_coord> "
                                    "(optional: [<metadata>])",
                                )
                            # mandatory data
                            mandatory = hub_data[0].split()
                            if len(mandatory) != 3:
                                raise ParserError(
                                    line_counter,
                                    "Mandatory hub fields should be: "
                                    "<name> <x_coord> <y_coord>",
                                )
                            if "-" in mandatory[0]:
                                raise ParserError(
                                    line_counter,
                                    "Hub names cannot contain dashes",
                                )
                            z.name = mandatory[0]
                            try:
                                z.x = int(mandatory[1])
                                z.y = int(mandatory[2])
                            except ValueError:
                                raise ParserError(
                                    line_counter,
                                    "X and y coordinates should be integers",
                                )
                            # metadata
                            if len_hub_data == 2:
                                if not hub_data[1].endswith(']'):
                                    raise ParserError(
                                        line_counter,
                                        "Missing closing brackets in metadata",
                                    )
                                hub_data[1] = hub_data[1].removesuffix("]")
                                metadata = hub_data[1].split()
                                for block in metadata:
                                    try:
                                        key, value = block.split("=")
                                    except ValueError:
                                        raise ParserError(
                                            line_counter,
                                            "Metadata blocks format should be:"
                                            " <key>=<value>",
                                        )
                                    match key:
                                        case "color":
                                            z.color = value
                                        case "max_drones":
                                            try:
                                                z.max_drones = int(value)
                                            except ValueError:
                                                raise ParserError(
                                                    line_counter,
                                                    "max_drones value "
                                                    "should be an int",
                                                )
                                        case "zone":
                                            v_type = VertexType
                                            match value:
                                                case "normal":
                                                    z.v_type = v_type.NORMAL
                                                case "blocked":
                                                    z.v_type = v_type.BLOCKED
                                                case "restricted":
                                                    z.v_type = (
                                                        v_type.RESTRICTED
                                                    )
                                                case "priority":
                                                    z.v_type = v_type.PRIORITY
                                                case _:
                                                    raise ParserError(
                                                        line_counter,
                                                        "Invalid metadata zone"
                                                        f" type: {value}",
                                                    )
                                        case _:
                                            raise ParserError(
                                                line_counter,
                                                f"Invalid metadata type: {key}"
                                            )
                            z.line = line_counter
                            self.data.append(z)
                        case "connection":
                            c = ConnectionData()
                            c_data = data.split("[")
                            if len(c_data) > 2:
                                raise ParserError(
                                    line_counter,
                                    "Format should be: connection: <src>-<dst>"
                                    " (optional: [max_link_capacity=<value>])",
                                )
                            # mandatory data
                            mandatory = c_data[0].split("-")
                            if len(mandatory) != 2:
                                raise ParserError(
                                    line_counter,
                                    "Mandatory connection fields should be: "
                                    "<src>-<dst>",
                                )
                            c.src = mandatory[0].strip()
                            c.dst = mandatory[1].strip()
                            # metadata
                            if len(c_data) == 2:
                                if not c_data[1].endswith(']'):
                                    raise ParserError(
                                        line_counter,
                                        "Missing closing brackets in metadata",
                                    )
                                c_data[1] = c_data[1].removesuffix("]")
                                metadata = c_data[1].split()
                                for block in metadata:
                                    try:
                                        key, value = block.split("=")
                                    except ValueError:
                                        raise ParserError(
                                            line_counter,
                                            "Metadata blocks format should be:"
                                            " <key>=<value>",
                                        )
                                    match key:
                                        case "max_link_capacity":
                                            try:
                                                val = int(value)
                                                c.max_link_capacity = int(val)
                                            except ValueError:
                                                raise ParserError(
                                                    line_counter,
                                                    "max_link_capacity value "
                                                    "should be an int",
                                                )
                                        case _:
                                            raise ParserError(
                                                line_counter,
                                                f"Invalid metadata type: {key}"
                                            )
                            c.line = line_counter
                            self.data.append(c)
                        case _:
                            lc = line_counter
                            raise ParserError(lc, "Invalid line type")
        except OSError:
            raise ParserError(None, "File not Found")
        if first_line_done is False:
            raise ParserError(
                None,
                "The config file is empty/full of whitespaces or comments",
            )
        self.data_is_parsed = True

    def build_graph(self) -> Graph:
        '''
        builds the graph and catches GraphError errors and turns them
        into parser error. Returns the graph.
        '''
        if self.data_is_parsed is False:
            raise ParserError(
                None,
                "You should call Parser.parse_config "
                "before Parser.build_config",
            )
        graph = Graph()
        for d in self.data:
            if isinstance(d, ZoneData):
                try:
                    graph.add_vertex(
                        Vertex(
                            d.name,
                            d.x,
                            d.y,
                            d.v_type,
                            d.color,
                            d.max_drones,
                        ),
                        d.special,
                    )
                except (VertexError, GraphError) as e:
                    raise ParserError(d.line, str(e))
            elif isinstance(d, ConnectionData):
                try:
                    graph.add_edge(d.src, d.dst, d.max_link_capacity)
                except (EdgeError, GraphError) as e:
                    raise ParserError(d.line, str(e))
        if graph.start is None:
            raise ParserError(None, "Graph has no start zone")
        elif graph.end is None:
            raise ParserError(None, "Graph has no end zone")
        if self.nb_of_drones is None:
            raise ParserError(None, "Number of drones was never parsed")
        graph.nb_of_drones = self.nb_of_drones
        graph.start.cur_drones = self.nb_of_drones
        if graph.bfs_find_path() == []:
            raise ParserError(None, "No valid path between start and end hubs")
        return graph
