from renderer import Renderer
from parser import Parser
from graph import Graph


def main() -> None:
    p = Parser()
    p.parse_config("config.txt")
    graph = p.build_graph()

    # print("og graph: ")
    # graph.output()
    # residual = graph.build_time_expanded(5)
    # print("time expanded residual graph: ")
    # residual.output()

    nb_iter = graph.solve()
    if nb_iter is None:
        print("No path from start to end")
        return
    time_expanded_graph = graph.build_time_expanded(nb_iter)
    time_expanded_graph.min_cost_max_flow()

    move_list = graph.extract_paths(time_expanded_graph, nb_iter)
    move_list = [Graph.order_turn(rnd) for rnd in move_list]
    move_list = graph.relabel_turns(move_list)
    lines = graph.format_turns(move_list)
    print("\n".join(lines))

    print("Sol:", nb_iter)

    renderer = Renderer(graph, move_list)
    renderer.run()


if __name__ == "__main__":
    main()
