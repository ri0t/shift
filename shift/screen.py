import logging

from shift.base import BaseObject, ImageMode

logger = logging.getLogger(__name__)

class Screen(BaseObject):
    def __init__(self, name: str, description: str) -> None:
        self.image_mode = ImageMode.GRAPHIC
        super().__init__(name=name, description=description)
        
        logger.debug(f"Loaded screen {self.name}")