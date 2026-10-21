from renderer import Renderer
from parser import Parser
from graph import Graph

def main():
    p = Parser()
    p.parse_config("config.txt")
    graph = p.build_graph()

    #print("og graph: ")
    #graph.output()
    #residual = graph.build_time_expanded(5)
    #print("time expanded residual graph: ")
    #residual.output()

    nb_iter = graph.solve()
    time_expanded_graph = graph.build_time_expanded(nb_iter)
    time_expanded_graph.max_flow()

    #for v in time_expanded_graph.vertices.values():
    #    for e in v.edges:
    #        if e.cur_link_capacity != 0 and not e.is_reverse:
    #            print(e.src.name, e.dst.name, e.cur_link_capacity)

    move_list = graph.extract_paths(time_expanded_graph, nb_iter)
    move_list = [Graph.order_turn(turn) for turn in move_list]
    #print(f"Solution: {nb_iter}")
    #for i in range(len(move_list)):
    #    print(move_list[i])
    lines = graph.format_turns(move_list)
    print("\n".join(lines))

    renderer = Renderer(graph, move_list)
    renderer.run()


if __name__ == "__main__":
    main()
