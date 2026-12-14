"""Small, app-used data structures and algorithms for BUNORA."""

from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Generic, Iterable, TypeVar


T = TypeVar("T")
K = TypeVar("K")


@dataclass
class CategoryNode:
    name: str
    products: list[dict] = field(default_factory=list)
    children: list["CategoryNode"] = field(default_factory=list)


def build_category_tree(products: Iterable[dict], categories: Iterable[str]) -> CategoryNode:
    root = CategoryNode("BUNORA Menu")
    for category in categories:
        root.children.append(
            CategoryNode(category, products=[product for product in products if product["category"] == category])
        )
    return root


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        return self._items.pop()

    def __bool__(self) -> bool:
        return bool(self._items)


class Queue(Generic[T]):
    def __init__(self) -> None:
        self._items: deque[T] = deque()

    def enqueue(self, item: T) -> None:
        self._items.append(item)

    def dequeue(self) -> T:
        return self._items.popleft()

    def __bool__(self) -> bool:
        return bool(self._items)


def linear_search(items: Iterable[T], predicate: Callable[[T], bool]) -> list[T]:
    return [item for item in items if predicate(item)]


def merge_sort(items: Iterable[T], key: Callable[[T], K], reverse: bool = False) -> list[T]:
    values = list(items)
    if len(values) < 2:
        return values
    middle = len(values) // 2
    left = merge_sort(values[:middle], key, reverse)
    right = merge_sort(values[middle:], key, reverse)
    result: list[T] = []
    left_index = right_index = 0
    while left_index < len(left) and right_index < len(right):
        left_key = key(left[left_index])
        right_key = key(right[right_index])
        take_left = left_key >= right_key if reverse else left_key <= right_key
        if take_left:
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1
    result.extend(left[left_index:])
    result.extend(right[right_index:])
    return result
