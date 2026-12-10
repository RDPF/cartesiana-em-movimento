import sys, tempfile, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from core.cartesian import CartesianEngine
from core.gesture import GestureEngine
from core.rounds import RoundManager
from core.scoring import ScoreManager
from core.models import Challenge

def test_cartesian_roundtrip():
    for year in ('6º ano','7º ano'):
        e=CartesianEngine(year);r=(10,20,410,420)
        for x in range(e.lo,e.hi+1):
            for y in range(e.lo,e.hi+1): assert e.px_to_coord(*e.coord_to_px(x,y,r),r)==(x,y)

def test_round_fresh_state_and_target():
    r=RoundManager();r.start(Challenge('a',(7,8)));r.submit((7,8),True,'test');r.start(Challenge('b',(2,3)))
    assert r.state.index==2 and r.state.attempts==[] and not r.state.finished and r._last_target==(2,3)

def test_round_reset_is_real_reset():
    r=RoundManager();r.start(Challenge('a',1));r.reset();assert r.state.index==0 and r._last_target is None

def test_scoring():
    s=ScoreManager();s.register(True);s.register(False);assert (s.correct,s.attempts,s.streak)==(1,2,0)

def test_gesture_reset_and_hand_swap():
    g=GestureEngine();g.pointer=(.4,.5);g.confirm=True;g._confirm_latched=True;g.set_pointer_hand('Esquerda')
    assert g.pointer_hand=='Esquerda' and g.pointer is None and not g.confirm and g._confirm_latched

def test_plugin_architecture_no_camera_imports():
    forbidden=('cv2','mediapipe','VideoCapture','Hands(')
    for p in (ROOT/'plugins').glob('*.py'):
        txt=p.read_text(encoding='utf8');assert not any(x in txt for x in forbidden),p
