from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class Xbox360State:
    buttons: int = 0
    left_trigger: int = 0
    right_trigger: int = 0
    left_x: int = 0
    left_y: int = 0
    right_x: int = 0
    right_y: int = 0

class VirtualControllerBackend(ABC):
    @abstractmethod
    def connect(self): ...

    @abstractmethod
    def update(self, state: Xbox360State): ...

    @abstractmethod
    def disconnect(self): ...
