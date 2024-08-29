import os, sys
from datetime import datetime

sys.path.insert(0, '/root/P900Webserver')
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "P900Webserver.settings")
sys.path.append("/root/P900Webserver/script/tmp/")
#print(sys.path)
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

print("date and time =", dt_string)

new_module = __import__('code')
script_status = new_module.exec_script(context)
print('COMPLETE EXECUTE SCRIPT', script_status)

#from code import execute_script

#execute_script(context)