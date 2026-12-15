# Exemple réel : jour 8, partie 2. Rendu final : voix posée sur le montage (script=), corrections Whisper (F), ancres sur des mots (WA), nappes de sons (BEDS), positions des sous-titres plan par plan.
# Prise de voix et nappe attendues dans travail/j8/ (voir exemple_j8_p2_plan.py).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendu_final import *
import exemple_j8_p2_plan as p2
from exemple_j8_script import S2v2
F = [('se|trouve', 'Ce|trou'), ('littéralement.', 'Littéralement.'), ('où|il|aspire.', 'ou|il|aspire.'), ('Keiguna', 'Caiguna'),
     ('Keiguna,', 'Caiguna,'), ('Blow|Hall,', 'Blowhole,'), ("l'air|highway.", "l'Eyre|Highway."), ('pleine', 'plaine'),
     ('nul|arbor,', 'Nullarbor,'), ("A|l'entrée", "À|l'entrée"), ('miles|straight,', 'Mile|Straight,'), ('8e', 'Huitième'),
     ('9e', 'neuvième'), ('Cochlebisi.', 'Cocklebiddy.'), ('reste|non-officiel.', 'horaire|non|officiel,'),
     ('reste|non-officiel,', 'horaire|non|officiel,'), ('roadhouse.', 'roadhouses.'), ('Dis-ne', 'Dis-le'),
     ('mène|claque.', 'met|une|claque.'), ('10e', 'Dixième'), ('Brumbis|Run.', "Brumby's|Run."), ('Brumbis,', 'brumby,'),
     ('Mundrabila.', 'Mundrabilla.'), ('Mundrabila', 'Mundrabilla'), ('11e', 'Onzième'), ('Wateringroll,', 'Watering|Hole,'),
     ('2|570', '2 570'), ('copilot', 'copilote'), ('roadtrip.', 'road trip.')]
WA = [(27.9, 'Keiguna', 29), (31.3, 'Cochlebisi', 29), (59.5, 'Brumbis', 55), (66.7, 'Wateringroll', 60)]
BEDS = [(os.path.join(SONS, 'vent_plaine_cc0.mp3'), 0.2, 27.2, 0.45, 0.0), (os.path.join(SONS, 'vent_plaine_cc0.mp3'), 34.0, 85.0, 0.35, 8.0)]
run_part(p2, p2.J8 + '/voice/v2_b.m4a', p2.J8 + '/work_v2', p2.J8 + '/out/J8_P2_final_v3.mp4', WA, {}, F, BEDS,
         script=S2v2, only_audio='--audio' in sys.argv,
         sub_overrides={0: 960, 1: 1140, 2: 600, 3: 430, 4: 600, 5: 1330, 6: 1140, 7: 875, 8: 875, 9: 600, 10: 1330, 11: 1140, 12: 600, 13: 600, 14: 875, 15: 600, 16: 875, 17: 430, 18: 430, 19: 430})
