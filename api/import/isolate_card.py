#from api.views import device_online_control, isolate_card
from api.views import test_script 

def exec_script(event):
    print('ISOLATE CARDDDDD HERE:::::::::::::::::::')
    print(event)
    #if event.cardId == '0080528832164D04':
    #    card_dict = ['0080528832164D04', '000000008478F879']
    #    isolate_card(card_dict)
    #if event.cardId == '0000000000000000':
    #    dict = [{"device_type": "reader", "device_zone": 1, "online_control": "LOCK"}]
    #    device_online_control(dict)
        