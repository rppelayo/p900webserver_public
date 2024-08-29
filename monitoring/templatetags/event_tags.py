from django import template
from general.models import EventType, EventCategories
from hardware.models import DeviceInputs, DeviceOutputs, DeviceReaders
from cardholder.models import Cardholder, CardholderCard
from django.http import HttpResponse

#region Event Code

# CARD_EVT_CODE_TO_HST_TABLE = [
#     
#        0x01, # IEC_CARD_ACCESS_GRANTED          1
#        0x05, # IEC_CARD_INVALID                 2
#        0x02, # IEC_CARD_ACCESS_DENIED           3
#        0x02, # IEC_CARD_WRONG_UAG               4
#        0x02, # IEC_CARD_WRONG_SC                5
#        0x02, # IEC_CARD_EXPIRED                 6
#        0x06, # IEC_CARD_PIN_INVALID             7
#        0x03, # IEC_CARD_APB                     8
#        0x04, # IEC_CARD_INVALID_ACCESS          9
#        0x02, # IEC_CARD_NOT_ACCESS              10
#        0x02, # IEC_CARD_SUSPENED                11
#        0x59, # IEC_CARD_MC_AG                   12
#        0x5B, # IEC_CARD_MC_AD_PREV              13
#        0x5C, # IEC_CARD_MC_AD_CUR               14
#        0x0B, # IEC_CARD_GT                      15
#        0x02, # IEC_CARD_BL                      16
#        0x0F, # IEC_CARD_DURESS                  17
#        0x5A, # IEC_CARD_MC_TMOUT               18
#        0x0D, # IEC_CARD_ALWAYS_CLOSED          19
#        0x0C, # IEC_CARD_ALWAYS_OPEN              20
#        0x18, # IEC_CARD_MULTIDOOR                21
#        0x60, # IEC_CARD_INSTASTART_AG            22
#        0x61, # IEC_CARD_INSTARTART_ADD_CARD        23
#        0x62 # IEC_CARD_INSTARTART_UPDATE_CARD     24
#     ];
# 
# ACU_EVT_CODE_TO_HST_TABLE = [
# 
#        '3', 'E', # IEC_ACU_AC_FAIL              1
#        '3', 'D', # IEC_ACU_AC_FAIL_RES          2
#        '4', '2', # IEC_ACU_TAMPER                 3
#        '4', '3', # IEC_ACU_TAMPER_RES             4
#        '3', 'C', # IEC_ACU_BATT_LOW             5
#        '3', 'B', # IEC_ACU_BATT_NOR             6
#        '3', 'A', # IEC_ACU_FIRE_ACTIVATED       7
#        '3', '9', # IEC_ACU_FIRE_RESTORED        8
#        '3', 'F', # IEC_ACU_INPO                 9
#        '4', '0', # IEC_ACU_INPO_RES             10
#        '9', '9', # IEC_ACU_EA_ACK               11
#        '9', 'A', # IEC_ACU_EA_RESET             12
#        '9', 'B', # IEC_ACU_EA_FA                13
#        '9', 'D', # IEC_ACU_EA_FA_RES           14
#        '9', 'C', # IEC_ACU_EA_TAMPER            15
#        '5', '1', # IEC_ACU_GA_SEND_FAIL       16
#        '5', '2', # IEC_ACU_CGIP_ON            17
#        '5', '3', # IEC_ACU_CGIP_ON            18
#        '1', '1', # IEC_ACU_NORMAL_POWER        19
#        '1', '2', # IEC_ACU_LOW_POWER            20
#        '1', '3', # IEC_ACU_POE_POWER            21
#        '1', '4', # IEC_ACU_BATT_FAIL            22
#        '1', '5', # IEC_ACU_BATT_OFF            23
# ];   
# 
# RDR_EVT_CODE_TO_HST_TABLE = [
# 
#        '1', '0', # IEC_RDR_TAMPERED             1
#        '2', '5', # IEC_RDR_TAMPER_RES           2
#        '3', '7', # IEC_RDR_ARM                  3
#        '3', '6', # IEC_RDR_DISARM               4
#        '0', 'D', # IEC_RDR_LOCK                 5
#        '0', 'C', # IEC_RDR_UNLOCK               6
#        '1', '7', # IEC_RDR_DOTL                 7
#        '2', '7', # IEC_RDR_DOTL_RES             8
#        '1', '8', # IEC_RDR_DFO                  9
#        '2', '8', # IEC_RDR_DFO_RES              10
#        '0', '6', # IEC_RDR_PIN_INVALID          11
#        '0', '1', # IEC_RDR_ACCESS_GRANTED       12
#        '0', 'F', # IEC_RDR_DURESS               13
#        '1', 'A', # IEC_RDR_DS_OC                14
#        '2', 'A', # IEC_RDR_DS_OC_RES             15
#        '1', 'B', # IEC_RDR_DS_SC                16
#        '2', 'B', # IEC_RDR_DS_SC_RES            17
#        '1', '9', # IEC_RDR_EB_ACT               18
#        '2', '9', # IEC_RDR_EB_RES              19
#        '1', 'D', # IEC_RDR_EB_OC               20
#        '2', 'D', # IEC_RDR_EB_OC_RES            21
#        '1', 'E', # IEC_RDR_EB_SC               22
#        '2', 'E', # IEC_RDR_EB_SC_RES            23
#        '8', 'A', # IEC_EA_GT                       24
#        '8', 'B', # IEC_EA_ENG                     25
#        '8', 'C', # IEC_EA_VIP                     26
#        '8', 'D', # IEC_EA_MANAGEMENT               27
#        '8', 'E', # IEC_EA_AG                    28
#        '9', '0', # IEC_EA_AD                       29
#        '9', '6', # IEC_EA_DOTL                   30
#        '9', '7', # IEC_EA_DFO                    31
#        '9', '9', # IEC_EA_DOTL_RES            32
#        '9', 'A', # IEC_EA_DFO_RES                   33
#        '9', 'B', # IEC_RDR_EA_GRANT_ACCESS      34
#        '7', '1', # IEC_RDR_OK                    35  #ck, rs
#        '7', '2', # IEC_RDR_FAIL                  36  #ck, rs
#        '7', '3',  # IEC_RDR_DEALER_CODE_PROG  37  #td
#        '7', '4', # IEC_RDR_SENSOR_LOCK        38  #ck, rs
#        '7', '5',  # IEC_RDR_SENSOR_UNLOCK      39  #ck, rs
#        '7', '6', # IEC_RDR_PREALARM_ACTIVATED        38  #ck, rs
#        '7', '7'  # IEC_RDR_PREALARM_RESTORED      39  //ck, rs
# ];
# 
# INP_EVT_CODE_TO_HST_TABLE = [
# 
#        '1', '1', # IEC_INP_ACT          1
#        '2', '1', # IEC_INP_RES        2
#        '4', '9', # IEC_INP_OC         3
#        '7', '9', # IEC_INP_OC_RES     4
#        '5', '1', # IEC_INP_SC         5
#        '8', '1', # IEC_INP_SC_RES     6
#        '9', '1', # IEC_INP_EA_FLT     7
#        '9', '2', # IEC_INP_EA_ACT     8
#        '9', '3', # IEC_INP_EA_RES     9
# ];
# 
# OUTP_EVT_CODE_TO_HST_TABLE = [
# 
#        '9', '4', # IEC_INP_ACT        1
#        '9', '5', # IEC_INP_RES        2
# ];

#endregion


register = template.Library()

@register.simple_tag
def int_to_hex(value):
    a = []
    for i in range(len(value)):
        hex = format(value[i], 'x')
        if len(hex) < 2:
            hex = '0' + hex
        else:
            hex = hex
        a.append(hex)
    b = ''.join(a).upper()
    if len(b) < 16:
        return '0'*(16-len(b)) + b
    else:
        return b


@register.filter()
def cardholder_name(value):
    try:
        ch_name = Cardholder.objects.get(card_id = CardholderCard.objects.get(csn = value).id).ch_name
        #return ' '.join([card_id] + [ch_name])
        return ch_name
    except:
        return value
    
#@register.simple_tag
#def event_message(type, event_id, cardid):
#    flag_value = 0 
#    for i in range(len(cardid)):
#        if cardid[i] != 0:
#            flag_value = 1
#    if flag_value == 0:
#        if type == 0: #Controller Tyep
#            temp_id1 = ACU_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#            temp_id2 = ACU_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#            eventsource = 'Controller'
#        elif type == 1:  #Reader   
#            temp_id1 = RDR_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#            temp_id2 = RDR_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#            eventsource = 'Reader'
#        elif type == 2:  #Input   
#            temp_id1 = INP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#            temp_id2 = INP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#            eventsource = 'Input'
#        elif type == 3:  #Output   
#            temp_id1 = OUTP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#            temp_id2 = OUTP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1]  
#            eventsource = 'Output'
#        else:   
#            return 'Not in Event List'         
#        eventcode = temp_id1 + temp_id2
#        try:
#            event = EventType.objects.get(event_code = eventcode, event_source = eventsource)
#            return event.event_message
#        except:
#            return 'Not in Event List'            
#    else:
#        event_id = CARD_EVT_CODE_TO_HST_TABLE[event_id-1]
#        #print(event_id)
#        eventcode = format(event_id, 'x')
#        if len(eventcode) < 2:
#            eventcode = '0' + eventcode
#        eventsource = 'Card'
#        event = EventType.objects.get(event_code = eventcode.upper(), event_source = eventsource)
#        return event.event_message

# @register.simple_tag
# def event_message(type, event_id):
#     if type == 5: # Card Event
#         event_id = CARD_EVT_CODE_TO_HST_TABLE[event_id-1]
#         #print(event_id)
#         eventcode = format(event_id, 'x')
#         if len(eventcode) < 2:
#             eventcode = '0' + eventcode
#         eventsource = 'Card'
#         try:
#             event = EventType.objects.get(event_code = eventcode.upper(), event_source = eventsource)
#             return event.event_message
#         except:
#             return 'Not in Event List'
#     else:
#         if type == 0: #Controller Tyep
#             temp_id1 = ACU_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#             temp_id2 = ACU_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#             eventsource = 'Controller'
#         elif type == 1:  #Reader   
#             temp_id1 = RDR_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#             temp_id2 = RDR_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#             eventsource = 'Reader'
#         elif type == 2:  #Input   
#             temp_id1 = INP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#             temp_id2 = INP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1] 
#             eventsource = 'Input'
#         elif type == 3:  #Output   
#             temp_id1 = OUTP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)]                
#             temp_id2 = OUTP_EVT_CODE_TO_HST_TABLE[((event_id-1)<<1)+1]  
#             eventsource = 'Output'
#         else:   
#             return 'Not in Event List'
#         eventcode = temp_id1 + temp_id2
#         try:
#             event = EventType.objects.get(event_code = eventcode, event_source = eventsource)
#             return event.event_message
#         except:
#             return 'Not in Event List'


@register.simple_tag
def event_type(type, event_id):
    if type == 5: # Card Event        
        eventsource = 'Card'
    elif type == 0: #Controller Tyep          
        eventsource = 'Controller'
    elif type == 1:  #Reader             
        eventsource = 'Reader' 
    elif type == 2:  #Input              
        eventsource = 'Input'  
    elif type == 3:  #Output     
        eventsource = 'Output' 
    else:   
        return 'Not in Event List'
    try:
        return EventType.objects.get(event_code = event_id, event_source = eventsource)
    
    except:
        return 'Not in Event List'


@register.simple_tag
#def event_message(type, event_id):
#    try:
#        return event_type(type, event_id).event_message
#    except:
#        return event_type(type, event_id)

def event_message(type, event_id, device_id):
    module = ' (Module-%d)' % device_id
    controller_event = ['3A', '3B', '3C', '3D', '3E', '39', '14', '15', '42', '43'] #type == 0
    #reader_event = ['16', '26'] #type == 1
    
    try:
        message = event_type(type, event_id).event_message
        if type == 0 and device_id == 0: #master
            return message
        elif type == 0 and event_id in controller_event:
            return message + '' + module 
        #elif type == 1 and event_id in reader_event:
            #return message + '' + module
        else:
            return message       
    except:
        return event_type(type, event_id)

@register.simple_tag
def event_backcolor(type, event_id):
    try:
        return EventCategories.objects.get(id = event_type(type, event_id).event_category_id_id).back_color
    except:
        return EventCategories.objects.get(id = 0).back_color
    

@register.simple_tag
def event_iconcolor(type, event_id):
    try:
        return EventCategories.objects.get(id = event_type(type, event_id).event_category_id_id).icon_color
    except:
        return EventCategories.objects.get(id = 0).icon_color


@register.simple_tag
def event_iconname(type, event_id):
    try:
        return EventCategories.objects.get(id = event_type(type, event_id).event_category_id_id).icon_name
    except:
        return EventCategories.objects.get(id = 0).icon_name


#@register.simple_tag
#def device_tag(msb, lsb, type):
#    if type == 1:
#        devicetype = DeviceReaders
#    elif type == 2:
#        devicetype = DeviceInputs
#    elif type == 3:
#        devicetype = DeviceOutputs
#    elif type == 0:
#        return 'Controller'
#    else:
#        return 'Device Type doesn\'t exist!'
#    if msb == 0:
#        deviceobject = devicetype.objects.get(device_zone = lsb)
#        return deviceobject.name
#    else:
#        devicezone = int(format(msb, 'x') + format(lsb, 'x'), 16)
#        deviceobject = devicetype.objects.get(device_zone = devicezone)
#        return deviceobject.name

@register.simple_tag
def device_tag(deviceno, type):
    if type == 1 or type == 5:
        devicetype = DeviceReaders
    elif type == 2:
        devicetype = DeviceInputs
    elif type == 3:
        devicetype = DeviceOutputs
    elif type == 0:
        return 'Controller'
    else:
        return 'Device Type doesn\'t exist!'
    try:
        deviceobject = devicetype.objects.get(device_zone = deviceno)
        return deviceobject.name
    except:
        return 'Device Type doesn\'t exist!'


@register.simple_tag
def event_dt(d, m, y, h, min, s):
    #DD/MM/YYYY HH:MM:SS
    dt = []
    for i in [d, m, h, min, s]:
        if len(str(i)) < 2:
            dt.append('0' + str(i))
        else:
            dt.append(str(i))
    if len(str(y)) < 4:
        yr = '20' + str(y)
    else:
        yr = str(y)
    dt.insert(2, yr)
    return ' '.join(['/'.join(dt[:3])] + [':'.join(dt[3:])])


@register.filter()
def ack_event(value):
    return "'Reset'" if value == True else "'Acknowledge'"
