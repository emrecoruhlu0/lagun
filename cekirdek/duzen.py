"""Eskiden kökte duran dosyaların yeni klasörleri. Paketleyiciler bu adları kullanır."""
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
KLASOR = {'.html': 'raporlar', '.png': 'medya', '.mp4': 'medya', '.csv': 'veri', '.pkl': 'veri',
          '.json': 'veri', '.md': 'belgeler', '.cmd': 'baslat', '.zip': 'paketler', '.py': 'cekirdek'}


def yer(ad):
    """'brain.py' -> KOK/cekirdek/brain.py"""
    if ad == 'lagoon_ui.html':
        return KOK/'cekirdek'/ad
    return KOK/KLASOR[Path(ad).suffix]/ad
