"""Local, owner-approved silence gates; never changes destinations or message policy."""
from datetime import datetime
import re
from zoneinfo import ZoneInfo

class QuietGuard:
    def __init__(self,hass,policy,settings,clock=None):
        self.hass=hass;self.policy=policy;self.settings=settings;self.last_reason=None
        self.clock=clock or (lambda:datetime.now(ZoneInfo(hass.config.time_zone)))
        for key in ('mode','visit','workday','holiday','holiday_manual','holiday_automatic'):
            value=policy.get(key)
            if not isinstance(value,str) or re.fullmatch(r'[a-z_]+\.[a-z0-9_]+',value) is None:
                raise ValueError('invalid_local_silence_source')
        for key in ('special_start','holiday_end'):
            if not re.fullmatch(r'(?:[01][0-9]|2[0-3]):[0-5][0-9]',str(policy.get(key,''))):
                raise ValueError('invalid_local_silence_time')

    def state(self,key):
        row=self.hass.states.get(self.policy[key]);return str(row.state).strip() if row is not None else 'unknown'

    @staticmethod
    def within(now,start,end):
        return False if start==end else start<=now<end if start<end else now>=start or now<end

    def __call__(self,available):
        mode=self.state('mode');visit=self.state('visit');current=self.clock().strftime('%H:%M')
        reason=None
        if mode in ('unknown','unavailable','') or visit in ('unknown','unavailable',''):
            reason='Sem leitura do modo da casa ou Visita'
        elif mode.casefold()=='dormindo':reason='Casa em modo Dormindo'
        elif visit=='on':reason='Modo Visita ativo'
        elif self.within(current,self.settings.get('quiet_start','23:05'),self.settings.get('quiet_end','06:00')):
            reason='Horário silencioso'
        else:
            holiday=any(self.state(k)=='on' for k in ('holiday','holiday_manual','holiday_automatic')) or self.state('workday')!='on'
            if holiday and self.within(current,self.policy['special_start'],self.policy['holiday_end']):
                reason='Horário silencioso de feriado ou dia não útil'
        self.last_reason=reason
        alexa='notify.'+str(self.settings.get('alexa_notify_service','alexa_media')).removeprefix('notify.')
        return frozenset(available)-{alexa,'media_player.volume_set'} if reason else frozenset(available)
