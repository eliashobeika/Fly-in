*This project has been created as part of the 42 curriculum by ehobeika.*

# Fly-in

## Description

Fly-in is a Python drone routing and simulation project. Given a map representing a network of connected zones and a fleet of drones, the goal is to find an efficient way to move every drone from the starting zone to the destination in the fewest possible simulation turns.

The system handles multiple drones moving simultaneously while respecting zone occupancy limits, connection capacities, movement costs, and special zone types such as restricted, priority, and blocked zones.

The project includes a map parser, a routing and scheduling system, a simulation engine, and a graphical representation of the drone movements.

## Instructions

### Requirements

- Python 3.10+
- pip
- Pygame CE 2.5.8
- pygame-widgets 1.3.2

### Installation

Install the project dependencies using:

```bash
make install
```

Alternatively, create a virtual environment first:

```bash
python3 -m venv venv
source venv/bin/activate
make install
```

### Running the project

```bash
make run
```

By default, the program uses `config.txt`.

To specify another map file:

```bash
make run path=maps/example.txt
```

### Debugging

Run the program using Python's built-in debugger:

```bash
make debug
```

You can also specify a map file:

```bash
make debug path=maps/example.txt
```

### Makefile targets

- `make install` — install project dependencies, including flake8 and mypy.
- `make run` — execute the main script with the default configuration.
- `make debug` — execute the main script under Python's built-in debugger (`pdb`).
- `make clean` — remove Python and mypy cache files.
- `make lint` — run flake8 and mypy with the mandatory flags.
- `make lint-strict` — run flake8 and mypy in strict mode.

## Map file format

Maps describe the drone network using zones and bidirectional connections.

Example:

```text
nb_drones: 5

start_hub: hub 0 0 [color=green]
end_hub: goal 10 10 [color=yellow]
hub: roof1 3 4 [zone=restricted color=red]
hub: roof2 6 2 [zone=normal color=blue]
hub: corridorA 4 3 [zone=priority color=green max_drones=2]

connection: hub-roof1
connection: hub-corridorA
connection: roof1-roof2
connection: roof2-goal
connection: corridorA-goal
```

### Zone definitions

- `start_hub` — starting zone shared by all drones initially.
- `end_hub` — destination zone where delivered drones are removed from the simulation.
- `hub` — regular zone.

### Zone types

| Type | Description |
|---|---|
| `normal` | Standard zone; movement costs 1 turn. |
| `restricted` | Movement costs 2 turns. |
| `priority` | Movement costs 1 turn and is preferred during pathfinding. |
| `blocked` | Inaccessible zone that drones cannot enter. |

### Optional metadata

Zone metadata can be specified inside brackets:

- `zone` — zone type (default: `normal`).
- `color` — color used for visual representation.
- `max_drones` — maximum number of drones allowed in a zone simultaneously (default: `1`).

Connection metadata supports:

- `max_link_capacity` — maximum number of drones that can traverse a connection simultaneously (default: `1`).

Comments can be added using `#`.

## Simulation output

The simulation produces step-by-step drone movements, with each line representing one simulation turn.

Each movement follows the format:

```text
D<ID>-<destination>
```

For example:

```text
D1-roof1 D2-corridorA
D1-roof2 D2-goal
D1-goal
```

Drones that do not move during a turn are omitted. Movements towards restricted zones can also be represented using their connection while the drone is in transit.

## Graphical representation

The project includes a graphical interface built using Pygame CE.

The visualization represents the network as a collection of connected zones positioned according to their coordinates in the input map.

The interface provides:

- **Zone visualization:** Displays zones and their connections, with colors used to represent zone metadata.
- **Drone representation:** Displays individual drones and their current positions in the network.
- **Movement animation:** Animates drone movements throughout the simulation, making simultaneous movements and scheduling easier to follow.
- **Simulation playback:** Visually follows the progression of the routing solution, including movement and waiting between turns.

The graphical representation makes it easier to understand how drones navigate the network, how paths overlap, and how capacity constraints affect their movements.

## Algorithm and implementation strategy

In order to solve the scheduling problem of this exercise, we have to introduce time to the equation, so the first step is to turn the graph that we obtained after parsing user input into a time expanded one. e.g.

![Regular graph](1.png)

for T=1 becomes: 

![Time expanded graph](2.png)

To find the optimal T we must run max flow repeatedly at different T's to find the minimum possible T that gives us an output more than the starting number of drones. The first step to do that is to create a new start and end, this is necessary since a drone can arrive at end at any time. e.g.

![Source and sink added](3.png)

Before running max flow, we have to take care of the project's constraints, like max drones, since max_flow assumes each vertex has maximum capacity, we must work around that, we do so by creating 2 separate in and out gates as such:

![Vertex in normal graph](4.png)

becomes

![Vertex in time expanded graph](5.png)

Finally, we have to take care of vertex type restrictions, first, we simply omit blocked vertices from the time expanded graph, as for priority, we give them a cost of 999 compared to a normal vertex's 1000, this is to make sure the algorithm doesn't prefer a longer priority chain rather than a shorter non prioritized path, unless that chain is over 1000 vertices, which is unrealistic for the sizes of the graphs we're using.

Finally, restricted zones have 2000 cost and also are connected to the next vertex +2 time, instead of +1, as such:

![Restricted Zone](6.png)

**Note:** This implementation assumes drones moving to a restricted zone arrive at the start of the next turn and thus free the connection for the rest of this turn. If we wanted to keep the connection busy for the rest of the turn, we would need to only connect to restricted node when the timestamp is even (or alternatively odd) (0 to 2, not 1 to 3, 2 to 4...). The solution wouldn't be optimal anymore, but it would still easily pass any benchmark in the subject.

After that, the time expanded graph is complete, we run regular max flow with bfs repeatedly in an exponential search (keep multiplying by 2) until we get an output >= nb_of_drones, at which point we do a binary search to find the optimal T, and then finally, we run min cost max flow using bellman ford to fill the capacities correctly, considering requirements. 

Path extraction is done drone by drone, path by path to easily label each drone. After that, the output is correct, but for the visual representation to make sense, a final topological sort is done on the move list to make sure drones leave a zone before others enter it, for the turn by turn visualization to make sense.

**Note:** The time expanded graph needs residual edges for max flow and min cost max flow to work, which are already implemented.

## Resources

- [Python documentation](https://docs.python.org/3/)
- [Pygame CE documentation](https://pyga.me/docs/)
- [pygame-widgets documentation](https://pygamewidgets.readthedocs.io/)
- [Abdul Bari](https://youtu.be/FtN3BYH2Zes?si=Z6WeXl7S6x5x5QwN)
- [Back to Back SWE](https://youtu.be/oHy3ddI9X3o?si=sCLXRKiqHYUKEJAI)
- [Dr Ralph El Khoury](https://www.researchgate.net/profile/Ralph-El-Khoury-3)

**AI usage:** AI (Claude) was used as a development and debugging aid throughout the project. It helped explain graph algorithms and concepts, investigate issues in graph scheduling and drone movement, debug animation logic, and resolve Python tooling and type-checking issues. AI (ChatGPT) was also used to help draft this README. The code structure and implementation nuances were made by the student. AI suggestions were reviewed and evaluated against the actual implementation rather than being accepted blindly.
