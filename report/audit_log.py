from .models import AuditLog, AuditDetails, ScriptAuditLog, ApiAuditLog
from django.utils.encoding import force_text
from script.models import Script

def log_addition(request, form, new_obj):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Create",
        content_type = form.Meta.model.__name__,
        object_repr = force_text(new_obj),
    )


def log_change(request, form, old_obj, new_obj):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    try:
        model = form.Meta.model.__name__
    except:
        model = new_obj.__class__.__name__
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Update",
        content_type = model,
        object_repr = force_text(new_obj),
    )
    if form.changed_data:
        print(form.changed_data)
        try:
            for field in form.changed_data:
                old_value = getattr(old_obj, field)
                new_value = getattr(new_obj, field)
                if not old_value:
                    old_value = ''
                if not new_value:
                    new_value = ''
                AuditDetails.objects.log_details(
                    audit_id = audit_obj.id,
                    fieldname = field,
                    old_value = old_value,
                    new_value = new_value,
                )
        except:
            pass


def log_deletion(request, obj):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Delete",
        content_type = obj.__class__.__name__,
        object_repr = force_text(obj),
    )


def schedule_log(request, form, old_obj, new_obj):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Update",
        content_type = form.Meta.model.__name__,
        object_repr = force_text(new_obj),
    )
    if old_obj:
        old_value = old_obj.reader_schedule
    else:
        old_value = ""
    AuditDetails.objects.log_details(
        audit_id = audit_obj.id,
        fieldname = "reader_schedule",
        old_value = old_value,
        new_value = new_obj.reader_schedule,
    )


def controller_log(request, controller_obj):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Update",
        content_type = controller_obj.__class__.__name__,
        object_repr = force_text(controller_obj),
    )


def login_log(request, action):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = action,
        content_type = '',
        object_repr = request.user,
    )
    
    
def backup_log(request, filename, model):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Backup",
        content_type = model,
        object_repr = filename,
    )

def restore_log(request, filename, model, error):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    
    details = filename
    if error:
        details = details + ': ' + error
    
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = "Restore",
        content_type = model,
        object_repr = details,
    ) 

def script_log(request, filename, param, result, type):
    # print('**** script param', param)
    print('**** script log')
    deviceId = param['deviceId']
    deviceType = param['deviceType']
    cardid = param.get('cardId')

    print('device id', deviceId)
    print('device type', deviceType)
    print('card id', cardid)
    print('script id', param['scriptId'])
    print('evt code', param['eventCode'])
    print('status', result)

    if type == 'Floorplan':
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        user_id = request.user 
    else:
        ip = request
        user_id = 'admin'
        script_name = str(Script.objects.filter(pk=param['scriptId']).first())
        print('+++++++== SCRIPT NAME', script_name)
        result = str(result)
        ScriptAuditLog.objects.script_report_log(
            scriptid = param['scriptId'],
            status = result,
            devicetype = param['deviceType'],
            deviceid = param['deviceId'],
            card_no = cardid,
            eventcode = param['eventCode'],
            scriptname = script_name
        )

    if type == 'Floorplan':
        audit_obj = AuditLog.objects.log_action(
            ip_address = ip,
            user_id = user_id,
            action_type = "Script",
            content_type = type, # Script/Floorplan
            object_repr = filename,
        )

        AuditDetails.objects.log_details(
            audit_id = audit_obj.id,
            fieldname = "event_param",
            old_value = force_text(param),
            new_value = force_text(result),
        )
    
def api_log(request, api_function, param, action, result):
    # print('**** api param', param)
    api_name = api_function.split("/")
    print('**** api log function', api_name[1])
    cardid = param[0].get('cardId')
    card_id = param[0].get('cardid')
    print('cardid', cardid)
    print('card_id', card_id)

    deviceId = param[0].get('device_zone')
    if deviceId is None:
        deviceId = 0
        
    devicetype = param[0].get('device_type')

    deviceType = -1
    if devicetype is not None:
        if devicetype == 'controller':
            deviceType = 0
        if devicetype == 'reader':
            deviceType = 1
        elif devicetype == 'input':
            deviceType = 2
        elif devicetype == 'output':
            deviceType = 3
        elif devicetype == 'card':
            deviceType = 5

        print('device type', deviceType)

    if cardid is None:
        if card_id is None:
            cardid = '0000000000000000'
        else:
            cardid = card_id
    else:
        if devicetype is None:
            reader_Id = param[0].get('reader_id')
            if reader_Id is None:
                deviceId = 0
            else:
                deviceId = reader_Id
                deviceType = 1

    print('device id', deviceId)
    print('card id', cardid)

    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')

 #   audit_obj = AuditLog.objects.log_action(
 #       ip_address = ip,
 #       user_id = request.user,
 #       action_type = action, #POST/GET
 #       content_type = "API",
 #       object_repr = api_function,
 #   )

 #   AuditDetails.objects.log_details(
 #       audit_id = audit_obj.id,
 #       fieldname = "api_param",
 #       old_value = force_text(param),
 #       new_value = force_text(result),
 #   )

    ApiAuditLog.objects.api_report_log(
        devicetype = deviceType,
        api_deviceid = deviceId,
        api_card_no = cardid,
        api_ip_addr = ip,
        api_name = api_name[1],
        api_old_value = force_text(param),
        api_new_value = force_text(result),
    )