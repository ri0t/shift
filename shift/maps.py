from shift.base import BaseObject, ImageMode


class Map(BaseObject):
    def __init__(self, name: str, description: str) -> None:
        self.image_mode = ImageMode.GRAPHIC
        super().__init__(name=name, description=description)
        