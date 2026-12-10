import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from core.rounds import RoundManager
from core.models import Challenge
from core.gesture import GestureEngine
from core.scoring import ScoreManager

def test_finished_round_rejects_duplicate_submission():
    r=RoundManager();r.start(Challenge('x',(1,2)))
    assert r.submit((1,2),True,'gesture') is not None
    assert r.submit((1,2),True,'gesture') is None
    assert len(r.state.attempts)==1

def test_new_round_has_no_attempt_leak():
    r=RoundManager();r.start(Challenge('a',1));r.submit(0,False,'mouse');r.start(Challenge('b',2))
    assert r.state.index==2 and r.state.attempts==[] and not r.state.finished

def test_session_reset_changes_session_and_clears_target():
    r=RoundManager();sid=r.session_id;r.start(Challenge('a',1));r.reset()
    assert r.session_id==sid+1 and r.state.index==0 and r._last_target is None

def test_input_mode_transition_clears_transient_state():
    g=GestureEngine();g.pointer=(.8,.2);g.confirm=True;g._confirm_latched=True;g.set_mode('Teclado')
    assert g.mode=='Teclado' and g.pointer is None and not g.confirm and g._confirm_latched
    g.pointer=(.1,.1);g.set_mode('Mouse');assert g.pointer is None

def test_score_reset_is_session_clean():
    s=ScoreManager();s.register(True);s.register(False);s.reset()
    assert (s.correct,s.attempts,s.streak,s.points)==(0,0,0,0)

def test_plugins_use_owned_binding_api():
    for p in (ROOT/'plugins').glob('*.py'):
        txt=p.read_text(encoding='utf8')
        if p.name in ('common.py','line.py'):
            assert '.bind_all(' not in txt.replace('self.bind_all(','')
