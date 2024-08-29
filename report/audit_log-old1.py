from .models import AuditLog, AuditDetails
from django.utils.encoding import force_text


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
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = user_id,
        action_type = "Script",
        content_type = type, #Pre/Post/Floorplan
        object_repr = filename,
    )
    
    AuditDetails.objects.log_details(
        audit_id = audit_obj.id,
        fieldname = "event_param",
        old_value = force_text(param),
        new_value = force_text(result),
    )
    
def api_log(request, api_function, param, action, result):
   #  print('**** api param', param)

    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    audit_obj = AuditLog.objects.log_action(
        ip_address = ip,
        user_id = request.user,
        action_type = action, #POST/GET
        content_type = "API",
        object_repr = api_function,
    )

    AuditDetails.objects.log_details(
        audit_id = audit_obj.id,
        fieldname = "api_param",
        old_value = force_text(param),
        new_value = force_text(result),
    )
