"""Three continuations of one intact Sırtlar Denizi checkpoint."""
import sys
from pathlib import Path

# İlk 2B modeller cekirdek/ içinde durur ve kısa adlarıyla içe aktarılır (brain, world...).
# Eski kayıtlar da bu adları bekler.
_core = str(Path(__file__).resolve().parents[1]/'cekirdek')
if _core not in sys.path:
    sys.path.insert(0, _core)
