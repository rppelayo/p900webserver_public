import os, sys
from datetime import datetime

sys.path.insert(0, "/root/p900webserver")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "p900webserver.settings")
sys.path.append("/root/p900webserver/script/tmp/")

import django

django.setup()

now = datetime.now()
dt_string = now.strftime("%d-%m-%Y %H:%M:%S")
context = {
    "eventCode": 0,
    "cardId": 0,
    "deviceId": 0,
    "deviceType": 0,
    "dateTime": dt_string,
    "scriptId": 0,
}


new_module = __import__("code")
script_status = new_module.exec_script(context)
