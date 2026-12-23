from datetime import datetime
from temporal import availability,IST
def test_windows(monkeypatch):
 monkeypatch.setenv('SIMULATED_MEAL_HOURS','1')
 d={'name':'Masala Dosa (Combo)'}
 assert availability(d,datetime(2026,12,22,10,59,tzinfo=IST))['available']
 assert not availability(d,datetime(2026,12,22,11,0,tzinfo=IST))['available']
 assert availability({'name':'Paneer Biryani'},datetime(2026,12,22,15,29,tzinfo=IST))['available']
 assert not availability({'name':'Paneer Biryani'},datetime(2026,12,22,15,30,tzinfo=IST))['available']
def test_disabled(monkeypatch):
 monkeypatch.delenv('SIMULATED_MEAL_HOURS',raising=False)
 assert availability({'name':'Masala Dosa'},datetime(2026,12,22,12,tzinfo=IST))['available']

def test_notice(monkeypatch):
 from temporal import requested_period_notice
 monkeypatch.setenv('SIMULATED_MEAL_HOURS','1')
 assert 'today at 11:00' in requested_period_notice('Order lunch',datetime(2026,12,22,9,tzinfo=IST))
 assert requested_period_notice('Order lunch',datetime(2026,12,22,12,tzinfo=IST)) is None
 assert requested_period_notice('Do not order lunch',datetime(2026,12,22,9,tzinfo=IST)) is None
