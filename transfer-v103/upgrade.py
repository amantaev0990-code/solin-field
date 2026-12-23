"""Exercise the installed updater target, without any real user records."""
import re, struct, subprocess as sp, time
from xml.etree import ElementTree as ET
APP='kz.solin.field.v23build'
def adb(*cmd):
    return sp.check_output(['adb',*cmd],timeout=90)
def launch():
    result=adb('shell','am','start','-W','-n',APP+'/kz.solin.field.MainActivity')
    assert b'Status: ok' in result
    time.sleep(6)
def element(pattern,tap=False):
    for _ in range(6):
        try:
            adb('shell','rm','-f','/sdcard/solin-ui.xml')
            adb('shell','uiautomator','dump','/sdcard/solin-ui.xml')
            root=ET.fromstring(adb('exec-out','cat','/sdcard/solin-ui.xml'))
            for node in root.iter('node'):
                value=(node.get('text','')+' '+node.get('content-desc','')).strip()
                if not re.search(pattern,value,re.I):continue
                a,b,c,d=map(int,re.findall(r'\d+',node.get('bounds','')))
                if c-a<3 or d-b<3:continue
                print('Located',pattern,flush=True)
                if tap:
                    adb('shell','input','tap',str((a+c)//2),str((b+d)//2))
                    time.sleep(1.3)
                return
        except (ET.ParseError,sp.SubprocessError,ValueError):pass
        time.sleep(1)
    raise AssertionError('Missing '+pattern)
adb('shell','wm','size','1920x1200')
adb('shell','wm','density','240')
adb('shell','settings','put','system','accelerometer_rotation','0')
adb('shell','wm','user-rotation','lock','0')
adb('shell','input','keyevent','KEYCODE_HOME')
adb('install','base.apk')
launch()
element('Карточки таксации')
old=adb('shell','dumpsys','package',APP)
assert b'versionCode=230092 ' in old
adb('shell','am','force-stop',APP)
adb('install','-r','release/SOLIN-Field-update.apk')
new=adb('shell','dumpsys','package',APP)
assert b'versionCode=230093 ' in new
print('Installed V103 over V102 using Android package manager')
adb('logcat','-c')
launch()
if struct.unpack('>II',adb('exec-out','screencap','-p')[16:24])!=(1920,1200):
    adb('shell','wm','user-rotation','lock','1')
    time.sleep(3)
for label in ['Карточки таксации',r'Квартал 1(?!\d)','КГЛФ 24',r'Выдел 1(?!\d)']:
    element(label,True)
element('Голосовой ввод')
element('Обязательные.*17.*23')
element('Enter',True)
element('^КТ$',True)
element('Закрыть',True)
element('Голосовой ввод',True)
time.sleep(1)
logs=adb('logcat','-d','AndroidRuntime:E','*:S')
assert b'FATAL EXCEPTION' not in logs
print('Card, mandatory rows, Enter, KT and dictation button passed')
