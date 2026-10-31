from renderer import Renderer
from parser import Parser
from graph import Graph
import sys

def main() -> None:
    try:
        filename = sys.argv[1]

        p = Parser()
        p.parse_config(filename)
        graph = p.build_graph()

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
    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()
