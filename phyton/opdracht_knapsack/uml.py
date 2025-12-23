def generate_uml():
    uml = """
@startuml
skinparam monochrome true

' Classes
class Resources {
  -_weight: float
  -_volume: float
  +__init__(weight: float, volume: float)
  +__add__(other: Resources): Resources
  +__sub__(other: Resources): Resources
  +__le__(other: Resources): bool
  +get_weight(): float
  +get_volume(): float
}

class Item {
  -_name: str
  -_points: float
  -_resources: Resources
  +__init__(name: str, points: float, resources: Resources)
  +get_name(): str
  +get_points(): float
  +get_resources(): Resources
}

class Items {
  -_items: List[Item]
  +__init__()
  +add_item(item: Item)
  +get_items(): List[Item]
  +__len__(): int
  +__getitem__(index: int): Item
}

class Knapsack {
  -_max_resources: Resources
  -_items: Dict[str, Item]
  -_current_resources: Resources
  -_total_points: float
  +__init__(max_resources: Resources)
  +can_add_item(item: Item): bool
  +add_item(item: Item): bool
  +remove_item(item_name: str): bool
  +get_items(): List[Item]
  +get_points(): float
  +save(filename: str)
}

abstract class Solver {
  -_best_knapsack: Optional[Knapsack]
  +__init__()
  +{abstract} solve(knapsack: Knapsack, items: Items)
  +get_best_knapsack(): Knapsack
}

class Solver_Random {
  -_iterations: int
  +__init__(iterations: int)
  +solve(knapsack: Knapsack, items: Items)
}

class Solver_Optimal_Recursive {
  +__init__()
  +solve(knapsack: Knapsack, items: Items)
  -_solve_recursive(current: Knapsack, items: List[Item], index: int)
}

class Solver_Optimal_Iterative_Deepcopy {
  +__init__()
  +solve(knapsack: Knapsack, items: Items)
}

class Solver_Optimal_Iterative {
  +__init__()
  +solve(knapsack: Knapsack, items: Items)
}

class Solver_Random_Improved {
  -_iterations: int
  +__init__(iterations: int)
  +solve(knapsack: Knapsack, items: Items)
  -_try_swap(knapsack: Knapsack, item1: Item, item2: Item): bool
}

' Relaties
Resources -right-> Item : _resources
Resources -down-> Knapsack : _max_resources, _current_resources
Item -right-> Items : _items *
Item -down-> Knapsack : _items
Knapsack -down-> Solver : solve(), get_best_knapsack()
Items -down-> Solver : solve()
Solver <|-- Solver_Random
Solver <|-- Solver_Optimal_Recursive
Solver <|-- Solver_Optimal_Iterative_Deepcopy
Solver <|-- Solver_Optimal_Iterative
Solver <|-- Solver_Random_Improved

@enduml
"""
    # Schrijf naar een bestand of print voor kopiëren
    with open("knapsack_uml.txt", "w") as f:
        f.write(uml)
    print("PlantUML-code gegenereerd in 'knapsack_uml.txt'. Plak deze in een PlantUML-editor!")

if __name__ == "__main__":
    generate_uml()