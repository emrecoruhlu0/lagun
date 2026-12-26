from pathlib import Path
s=Path("lagoon_ui.html").read_text(encoding="utf-8-sig").replace("Sindirilen besin kuyruğu","Midedeki besin")
Path("lagoon_ui.html").write_text(s,encoding="utf8")
Path("Lagun.html").write_text(s.replace("/*RECORDING*/null",Path("lagoon-data.txt").read_text()),encoding="utf8")
