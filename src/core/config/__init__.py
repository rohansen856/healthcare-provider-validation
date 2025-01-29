try:
    from .settings import *
except ImportError:
    from .simple_config import *