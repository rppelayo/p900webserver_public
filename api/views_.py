import os
import sys
import django


sys.path.insert(0, "/root/p900webserver")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "p900webserver.settings")
django.setup()


from script.models import Script
from report.audit_log import script_log


def import_script(eaEvtCode, cardId, deviceId, deviceType, datetime, scriptId):
    try:
        context = {
            "eventCode": eaEvtCode,
            "cardId": cardId,
            "deviceId": deviceId,
            "deviceType": deviceType,
            "dateTime": datetime,
            "scriptId": scriptId,
        }

        script = Script.objects.get(pk=scriptId)
        script_path = script.script_path.rstrip(".py")
        sys.path.append("/root/p900webserver/script/import/")
        new_module = __import__(script_path)

        script_status = new_module.exec_script(context)
        script_log(get_host(), script_path, context, script_status, "Script")

        return script_status
    except Exception as e:
        script_log(get_host(), script_path, context, f"Error: {str(e)}", "Script")
        return 0


def get_host():
    try:
        with open("/etc/network/interfaces") as infile:
            for line in infile:
                if line.strip().startswith("address"):
                    return line.split()[1]
    except Exception as e:
        print(f"Unable to get host info: {str(e)}")
    return "127.0.0.1"
