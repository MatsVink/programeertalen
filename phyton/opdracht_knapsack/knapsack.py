from typing import List, Dict, Tuple, Optional
from copy import deepcopy
import csv
import random
from abc import ABC, abstractmethod


class Resources:
    """Klasse voor het beheren van gewicht en volume beperkingen."""

    def __init__(self, weight: float, volume: float) -> None:
        self._weight = weight
        self._volume = volume

    def __add__(self, other: 'Resources') -> 'Resources':
        return Resources(self._weight + other._weight,
                         self._volume + other._volume)

    def __sub__(self, other: 'Resources') -> 'Resources':
        return Resources(self._weight - other._weight,
                         self._volume - other._volume)

    def __le__(self, other: 'Resources') -> bool:
        return (self._weight <= other._weight and
                self._volume <= other._volume)

    def get_weight(self) -> float:
        """Geeft het gewicht terug."""
        return self._weight

    def get_volume(self) -> float:
        """Geeft het volume terug."""
        return self._volume


class Item:
    """Klasse voor een item met naam, punten en resources."""

    def __init__(self, name: str, points: float, resources: Resources) -> None:
        self._name = name
        self._points = points
        self._resources = resources

    def get_name(self) -> str:
        """Geeft de naam van het item terug."""
        return self._name

    def get_points(self) -> float:
        """Geeft de punten van het item terug."""
        return self._points

    def get_resources(self) -> Resources:
        """Geeft de resources van het item terug."""
        return self._resources


class Items:
    """Klasse voor het beheren van een verzameling items."""

    def __init__(self) -> None:
        self._items: List[Item] = []

    def add_item(self, item: Item) -> None:
        """Voegt een item toe aan de verzameling."""
        self._items.append(item)

    def get_items(self) -> List[Item]:
        """Geeft een kopie van de itemlijst terug."""
        return self._items.copy()

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, index: int) -> Item:
        return self._items[index]


class Knapsack:
    """Klasse voor een knapsack met resourcebeperkingen."""

    def __init__(self, max_resources: Resources) -> None:
        self._max_resources = max_resources
        self._items: Dict[str, Item] = {}
        self._current_resources = Resources(0, 0)
        self._total_points = 0.0

    def can_add_item(self, item: Item) -> bool:
        """Controleert of een item toegevoegd kan worden."""
        if item.get_name() in self._items:
            return False
        new_resources = self._current_resources + item.get_resources()
        return new_resources <= self._max_resources

    def add_item(self, item: Item) -> bool:
        """Voegt een item toe als dat mogelijk is."""
        if not self.can_add_item(item):
            return False
        self._items[item.get_name()] = item
        self._current_resources = (self._current_resources +
                                   item.get_resources())
        self._total_points += item.get_points()
        return True

    def remove_item(self, item_name: str) -> bool:
        """Verwijdert een item op basis van naam."""
        if item_name not in self._items:
            return False
        item = self._items[item_name]
        self._current_resources = (self._current_resources -
                                   item.get_resources())
        self._total_points -= item.get_points()
        del self._items[item_name]
        return True

    def get_items(self) -> List[Item]:
        """Geeft de lijst van items in de knapsack terug."""
        return list(self._items.values())

    def get_points(self) -> float:
        """Geeft het totaal aantal punten terug."""
        return self._total_points

    def save(self, filename: str) -> None:
        """Slaat de knapsack-inhoud op in een bestand."""
        with open(filename, 'w') as f:
            f.write(f"points:{self._total_points}\n")
            for item in self._items.values():
                f.write(f"{item.get_name()}\n")


def load_knapsack(filename: str) -> Tuple[Knapsack, Items]:
    """Laadt knapsack en items uit een CSV-bestand."""
    items = Items()
    knapsack = None
    with open(filename, 'r') as file:
        reader = csv.reader(file)
        next(reader)  # Sla header over
        for row in reader:
            if row[0] == 'knapsack':
                knapsack = Knapsack(Resources(float(row[2].strip()),
                                              float(row[3].strip())))
            else:
                items.add_item(Item(row[0], float(row[1].strip()),
                                    Resources(float(row[2].strip()),
                                              float(row[3].strip()))))
    if knapsack is None:
        raise ValueError("Geen knapsack-definitie gevonden in bestand")
    return knapsack, items


class Solver(ABC):
    """Abstracte basisklasse voor knapsack-solvers."""

    def __init__(self) -> None:
        self._best_knapsack: Optional[Knapsack] = None

    @abstractmethod
    def solve(self, knapsack: Knapsack, items: Items) -> None:
        """Lost het knapsack-probleem op."""

    def get_best_knapsack(self) -> Knapsack:
        """Geeft de beste knapsack-oplossing terug."""
        if self._best_knapsack is None:
            raise ValueError("Nog geen oplossing gevonden")
        return self._best_knapsack


class Solver_Random(Solver):
    """Solver die willekeurig items inpakt."""

    def __init__(self, iterations: int) -> None:
        super().__init__()
        self._iterations = iterations

    def solve(self, knapsack: Knapsack, items: Items) -> None:
        best_points = 0.0
        for _ in range(self._iterations):
            current = Knapsack(knapsack._max_resources)
            available_items = items.get_items()
            random.shuffle(available_items)
            for item in available_items:
                current.add_item(item)
            if current.get_points() > best_points:
                self._best_knapsack = current
                best_points = current.get_points()


class Solver_Optimal_Recursive(Solver):
    """Recursieve solver die alle combinaties onderzoekt."""

    def solve(self, knapsack: Knapsack, items: Items) -> None:
        self._best_knapsack = Knapsack(knapsack._max_resources)
        current = Knapsack(knapsack._max_resources)
        self._solve_recursive(current, items.get_items(), 0)

    def _solve_recursive(self, current: Knapsack, items: List[Item],
                         index: int) -> None:
        if index == len(items):
            if current.get_points() > self._best_knapsack.get_points():
                self._best_knapsack = Knapsack(current._max_resources)
                for item in current.get_items():
                    self._best_knapsack.add_item(item)
            return
        self._solve_recursive(current, items, index + 1)
        if current.can_add_item(items[index]):
            current.add_item(items[index])
            self._solve_recursive(current, items, index + 1)
            current.remove_item(items[index].get_name())


class Solver_Optimal_Iterative_Deepcopy(Solver):
    """Iteratieve solver met deepcopy voor alle combinaties."""

    def solve(self, knapsack: Knapsack, items: Items) -> None:
        item_list = items.get_items()
        n = len(item_list)
        best_points = 0.0
        for i in range(2 ** n):
            current = Knapsack(knapsack._max_resources)
            for j in range(n):
                if (i >> j) & 1 and not current.add_item(item_list[j]):
                    break
            if current.get_points() > best_points:
                self._best_knapsack = deepcopy(current)
                best_points = current.get_points()


class Solver_Optimal_Iterative(Solver):
    """Iteratieve solver zonder deepcopy voor efficiëntie."""

    def solve(self, knapsack: Knapsack, items: Items) -> None:
        item_list = items.get_items()
        n = len(item_list)
        best_points = 0.0
        best_combination = []
        for i in range(2 ** n):
            current = Knapsack(knapsack._max_resources)
            current_combination = []
            valid = True
            for j in range(n):
                if (i >> j) & 1:
                    if not current.add_item(item_list[j]):
                        valid = False
                        break
                    current_combination.append(item_list[j])
            if valid and current.get_points() > best_points:
                best_points = current.get_points()
                best_combination = current_combination
        self._best_knapsack = Knapsack(knapsack._max_resources)
        for item in best_combination:
            self._best_knapsack.add_item(item)


class Solver_Random_Improved(Solver):
    """Verbeterde random solver met hill-climbing."""

    def __init__(self, iterations: int) -> None:
        super().__init__()
        self._iterations = iterations

    def solve(self, knapsack: Knapsack, items: Items) -> None:
        best_points = 0.0
        item_list = items.get_items()
        for _ in range(self._iterations):
            current = Knapsack(knapsack._max_resources)
            available_items = item_list.copy()
            while available_items:
                item = random.choice(available_items)
                if current.add_item(item):
                    available_items.remove(item)
                else:
                    break
            improved = True
            while improved:
                improved = False
                random.shuffle(item_list)
                for i in range(len(item_list)):
                    for j in range(len(item_list)):
                        if self._try_swap(current, item_list[i], item_list[j]):
                            improved = True
            if current.get_points() > best_points:
                self._best_knapsack = current
                best_points = current.get_points()

    def _try_swap(self, knapsack: Knapsack, item1: Item, item2: Item) -> bool:
        """Probeert items te wisselen voor verbetering."""
        current_items = [i.get_name() for i in knapsack.get_items()]
        if (item1.get_name() not in current_items and
                item2.get_name() in current_items):
            knapsack.remove_item(item2.get_name())
            if knapsack.add_item(item1):
                return True
            knapsack.add_item(item2)
        return False


def main():
    solver_random = Solver_Random(1000)
    solver_optimal_recursive = Solver_Optimal_Recursive()
    solver_optimal_iterative_deepcopy = Solver_Optimal_Iterative_Deepcopy()
    solver_optimal_iterative = Solver_Optimal_Iterative()
    solver_random_improved = Solver_Random_Improved(5000)

    knapsack_file = "knapsack_small"
    print("=== solving:", knapsack_file)
    solve(solver_random, knapsack_file + ".csv",
          knapsack_file + "_solution_random.csv")
    solve(solver_optimal_recursive, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_recursive.csv")
    solve(solver_optimal_iterative_deepcopy, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_iterative_deepcopy.csv")
    solve(solver_optimal_iterative, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_iterative.csv")
    solve(solver_random_improved, knapsack_file + ".csv",
          knapsack_file + "_solution_random_improved.csv")

    knapsack_file = "knapsack_medium"
    print("=== solving:", knapsack_file)
    solve(solver_random, knapsack_file + ".csv",
          knapsack_file + "_solution_random.csv")
    solve(solver_optimal_recursive, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_recursive.csv")
    solve(solver_optimal_iterative_deepcopy, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_iterative_deepcopy.csv")
    solve(solver_optimal_iterative, knapsack_file + ".csv",
          knapsack_file + "_solution_optimal_iterative.csv")
    solve(solver_random_improved, knapsack_file + ".csv",
          knapsack_file + "_solution_random_improved.csv")

    knapsack_file = "knapsack_large"
    print("=== solving:", knapsack_file)
    solve(solver_random, knapsack_file + ".csv",
          knapsack_file + "_solution_random.csv")
    solve(solver_random_improved, knapsack_file + ".csv",
          knapsack_file + "_solution_random_improved.csv")


def solve(solver, knapsack_file, solution_file):
    """ Uses 'solver' to solve the knapsack problem in file
    'knapsack_file' and writes the best solution to 'solution_file'.
    """
    knapsack, items = load_knapsack(knapsack_file)
    solver.solve(knapsack, items)
    knapsack = solver.get_best_knapsack()
    print(f"saving solution with {knapsack.get_points()} points to "
          f"'{solution_file}'")
    knapsack.save(solution_file)


if __name__ == "__main__":
    main()
