class BaseController:
    """Hardware adapter contract. Implement verified report encoding per model."""
    name = "Generic Controller"

    def connect(self, device_info):
        raise NotImplementedError

    def set_rgb(self, red: int, green: int, blue: int):
        raise NotImplementedError

    def disconnect(self):
        raise NotImplementedError
