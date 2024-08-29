import os, sys

sys.path.insert(0, '/root/p900webserver')
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "p900webserver.settings")
import django

django.setup()
print('django setup called')

from script.models import Script
from report.audit_log import script_log


def import_script(eaEvtCode, cardId, deviceId, deviceType, datetime, scriptId):
    try:
        print("Parameters are:")
        print(eaEvtCode)
        print(cardId)
        print(deviceId)
        print(deviceType)
        print(datetime)
        print(scriptId)

        context = {
            "eventCode": eaEvtCode,
            "cardId": cardId,
            "deviceId": deviceId,
            "deviceType": deviceType,
            "dateTime": datetime,
            "scriptId": scriptId,
        }

        print('START EXEC SCRIPT::')

        script = Script.objects.get(pk=scriptId)
        script_path = str(script.script_path)
        sys.path.append("/root/p900webserver/script/import/")
        new_module = __import__(script_path[:-3])
        # print('script path', script_path)
        # print('new module', new_module)
        script_status = new_module.exec_script(context)
        script_log(get_host(), script_path, context, script_status, 'Script')
        print('COMPLETE EXECUTE SCRIPT')
        print('script_status', script_status)
        return script_status
    except Exception as e:
        print('ERROR EXEC SCRIPT::')
        print(e)
        script_log(get_host(), script_path, context, 'void' + e, 'Script')
        return 0


def get_host():
    eth0addr = ''
    try:
        with open('/etc/network/interfaces') as infile:
            for line in infile:
                if line.strip():
                    words = line.split()
                    if words[0] == 'address':
                        eth0addr = words[1]
        return (eth0addr)
    except:
        print("Unable to get host info")
        return ('127.0.0.1')
