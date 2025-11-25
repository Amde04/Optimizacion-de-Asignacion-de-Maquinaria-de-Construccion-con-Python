import networkx as nx
import matplotlib.pyplot as plt
from pulp import LpProblem, LpMinimize, LpVariable, lpSum, LpBinary, value


machines = {
    "Excavadora CAT 320": {"cost_per_hour": 950, "hours": 6},
    "Retroexcavadora John Deere 310L": {"cost_per_hour": 700, "hours": 5},
    "Compactadora Bomag BW120": {"cost_per_hour": 600, "hours": 4},
    "Grua Liebherr LTM1050": {"cost_per_hour": 1500, "hours": 3},
}

tasks = {
    "Excavar zanja para tubería": {"required_hours": 4},
    "Nivelación de terreno": {"required_hours": 3},
    "Compactación de base": {"required_hours": 2},
    "Izaje de estructura metálica": {"required_hours": 3},
}

edges = [
    ("Excavadora CAT 320", "Excavar zanja para tubería"),
    ("Retroexcavadora John Deere 310L", "Excavar zanja para tubería"),
    ("Retroexcavadora John Deere 310L", "Nivelación de terreno"),
    ("Compactadora Bomag BW120", "Compactación de base"),
    ("Excavadora CAT 320", "Nivelación de terreno"),
    ("Grua Liebherr LTM1050", "Izaje de estructura metálica"),
]

G = nx.Graph()
G.add_nodes_from(machines.keys(), bipartite=0)
G.add_nodes_from(tasks.keys(), bipartite=1)
G.add_edges_from(edges)

plt.figure(figsize=(12, 6))

pos = {}

pos_machines = {m: (0, i) for i, m in enumerate(machines)}
pos_tasks = {t: (2, i) for i, t in enumerate(tasks)}

pos.update(pos_machines)
pos.update(pos_tasks)

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=2500,
    node_color=["#4FA3F7" if n in machines else "#F7C14F" for n in G.nodes()],
    font_size=9,
    width=2,
)

plt.title("Conexiones Máquina → Tarea (Grafo Bipartito)")
plt.show()

model = LpProblem("Asignacion_Optima_Maquinaria", LpMinimize)

assign = LpVariable.dicts("Asignar", edges, 0, 1, LpBinary)

model += lpSum(assign[(m, t)] * machines[m]["cost_per_hour"] * tasks[t]["required_hours"] for (m, t) in edges)

for t in tasks:
    model += lpSum(assign[(m, t)] for (m, t) in edges if (m, t) in edges) == 1

for m in machines:
    model += lpSum(assign[(m, t)] * tasks[t]["required_hours"] for (m, t) in edges if (m, t) in edges) <= machines[m]["hours"]

model.solve()

print("\n=== ASIGNACIÓN ÓPTIMA ===")
total_cost = 0

for (m, t) in edges:
    if value(assign[(m, t)]) == 1:
        cost = machines[m]["cost_per_hour"] * tasks[t]["required_hours"]
        total_cost += cost
        print(f"✅ {m} → {t}  | Costo: ${cost}")

print(f"\n💰 Costo total mínimo: ${total_cost}")
