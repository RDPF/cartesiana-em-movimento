from .air import AirPlugin
from .line import IntegerLinePlugin
from .path import PathPlugin
from .robot import RobotPlugin

PLUGINS = {
    "path": PathPlugin,
    "robot": RobotPlugin,
    "air": AirPlugin,
    "line1d": IntegerLinePlugin,
}
