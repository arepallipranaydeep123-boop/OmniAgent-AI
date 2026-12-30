from abc import ABC, abstractmethod


class BaseAdapter(ABC):

    @abstractmethod
    def open_app(self) -> dict:
        pass

    @abstractmethod
    def search(self, query: str) -> dict:
        pass

    @abstractmethod
    def prepare(self, task: dict) -> dict:
        pass