from pathlib import Path
from simulation.loaders.object_loader import ObjectLoader

ROOT = Path(__file__).resolve().parents[2]


loader = ObjectLoader()

rock = loader.load(
    str(ROOT / "objects/rock.ob")
)


assert rock.name == "Rock"

assert rock.char == "#"

assert rock.resource_max == 100

assert rock.resource == 100


print(
    "Object loader tests passed"
)
