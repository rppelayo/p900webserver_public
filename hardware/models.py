from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import MinValueValidator, MaxValueValidator
from script.models import Script
from django.conf import settings
from django.core.files.storage import FileSystemStorage

# from django.apps import apps
# Create your models here.

# Guidance = apps.get_model('setting', 'Guidance')
# AccessSchedules = apps.get_model('setting', 'AccessSchedules')

firmware_storage = FileSystemStorage(location=settings.FIRMWARE_UPGRADE_STORAGE_ROOT)


class DeviceInputs(models.Model):

    # region Input Choices

    # inputstatus_choices = (
    #    (0, 'None'),
    #    (5, 'Deactivated'),
    #    (6, 'Activated'),
    #    (7, 'Fault OC'),
    #    (8, 'Fault SC'),
    # )
    # inputmode_choices = (
    #    (0, 'None'),
    #    (1, 'Arm'),
    #    (2, 'Disarm'),
    #    (3, 'Disarm By Schedule'),
    # )
    # switch_choices = (
    #    (0, 'Normal Close'),
    #    (1, 'Normal Open'),
    # )
    # isolate_choice = (
    #                  (0, 'Normal'),
    #                  (1, 'Normal'),
    #                  (2, 'Isolate'),
    # )
    # supervision_choice = (
    #                  (0, 'No'),
    #                  (1, 'Yes'),
    # )
    # schedule_choice = [(i,i) for i in range(129)]
    # delay_choice = [(i,i) for i in range(256)]

    # online_choices = (
    #    (1, 'Arm'),
    #    (2, 'Disarm'),
    # )
    # endregion

    id = models.AutoField(primary_key=True)
    name = models.CharField("Name", max_length=50)
    device_zone = models.SmallIntegerField(null=True, blank=True)
    # input_update = models.SmallIntegerField(null = True, blank = True)
    # input_status = models.SmallIntegerField(choices = inputstatus_choices, null = True, blank = True)
    # is_isolate = models.SmallIntegerField('Isolate', choices = isolate_choice, null = True, blank = True)
    # security_mode = models.SmallIntegerField('Arm Mode', choices = inputmode_choices, null = True, blank = True)
    # off_sec_schedule = models.SmallIntegerField('Disarm Schedule', choices = schedule_choice, null = True, blank = True)
    # input_trigger_delay = models.SmallIntegerField('Arm/Disarm Delay (Sec)', choices = delay_choice, null = True, blank = True)
    # switch_selection = models.SmallIntegerField('Switch Selection', choices = switch_choices, null = True, blank = True)
    # line_supervision = models.SmallIntegerField(choices = supervision_choice, null = True, blank = True)
    # input_online_control = models.SmallIntegerField(choices = online_choices, null = True, blank = True)
    alarm_eventact = models.IntegerField("Alarm Activated", null=True, blank=True)
    restore_eventact = models.IntegerField("Restore", null=True, blank=True)
    fault_eventact = models.IntegerField("Fault", null=True, blank=True)
    global_alarm_eventact = models.IntegerField("Global Alarm", null=True, blank=True)
    global_restore_eventact = models.IntegerField(
        "Global Restore", null=True, blank=True
    )
    global_fault_eventact = models.IntegerField("Global Fault", null=True, blank=True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class DeviceOutputs(models.Model):

    # region Output Choices

    # trigger_choices = (
    #    (0, 'Disable'),
    #    (1, 'Latched'),
    #    (2, 'Toggle'),
    #    (3, 'Pulse'),
    #    (4, 'Cycle'),
    #    (5, 'Activate By Schedule'),
    #    (6, 'Door Lock'),
    # )
    # outputstatus_choices = (
    #    (0, 'Deactivated'),
    #    (1, 'Activated'),
    # )
    # isolate_choice = (
    #                  (0, 'Normal'),
    #                  (1, 'Normal'),
    #                  (2, 'Isolate'),
    # )
    # time_choice = [(i,i) for i in range(256)]
    # endregion

    id = models.AutoField(primary_key=True)
    name = models.CharField("Name", max_length=50)
    device_zone = models.SmallIntegerField(null=True, blank=True)
    # output_update = models.SmallIntegerField(null = True, blank = True)
    # output_status = models.SmallIntegerField(choices = outputstatus_choices, null = True, blank = True)
    # is_isolate = models.SmallIntegerField('Isolate', choices = isolate_choice, null = True, blank = True)
    # trigger_method = models.SmallIntegerField('Activate Method', choices = trigger_choices, null = True, blank = True)
    # output_pulse_duration = models.SmallIntegerField('Pulse Duration', choices = time_choice, null = True, blank = True)
    # cycle_on_time = models.SmallIntegerField('Cycle On', choices = time_choice, null = True, blank = True)
    # cycle_off_time = models.SmallIntegerField('Cycle Off', choices = time_choice, null = True, blank = True)
    # activate_schedule = models.SmallIntegerField('Activate Schedule', choices = time_choice, null = True, blank = True)
    # output_online_control = models.SmallIntegerField(choices = outputstatus_choices, null = True, blank = True)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class DeviceReaders(models.Model):

    # region Reader Choices

    # rdfunc_choices = (
    #    (0, 'Access'),
    #    (1, 'Access'),
    #    (2, 'Carpark'),
    #    (3, 'Multidoor'),
    # )
    # rdtype_choices = (
    #    (0, 'Card'),
    #    (1, 'Card'),
    #    (2, 'AFR877'),
    #    (3, 'AFR8620'),
    #    (4, 'AFR8630'),
    # )
    # rdmode_choices = (
    #    (1, 'Arm'),
    #    (2, 'Unlock'),
    #    (3, 'Lock'),
    #    (4, 'Disarm By Schedule'),
    #    (5, 'Disarm'),
    # )
    # pinmode_choices = (
    #    (1, 'Card Only'),
    #    (2, 'Pin Only'),
    #    (3, 'Card & PIN'),
    # )
    # ap_choices = (
    #    (0, 'Entry'),
    #    (1, 'Entry'),
    #    (2, 'Exit'),
    # )
    # apmode_choices = (
    #    (0, 'Disable'),
    #    (1, 'Soft'),
    #    (2, 'Hard'),
    # )
    # isolate_choice = (
    #                  (0, 'Normal'),
    #                  (1, 'Normal'),
    #                  (2, 'Isolate'),
    # )
    # toggle_choice = (
    #                  (0, 'OFF'),
    #                  (1, 'ON'),
    # )
    # input_choice = [(i,i) for i in range(25)]
    # output_choice = [(i,i) for i in range(13)]
    # cardno_choice = (
    #                  (1, 1),
    #                  (2, 2),
    #                  (3, 3),
    #                  (4, 4),
    # )
    # time_choice = [(i,i) for i in range(256)]

    # online_choices = (
    #    (0x31, 'UNLOCK'),
    #    (0x32, 'LOCK'),
    #    (0x33, 'ARM'),
    #    (0x34, 'Access Granted'),
    #    (0x35, 'DISARM'),
    # )

    # schedule_choice = [(i,i) for i in range(129)]
    # endregion

    id = models.AutoField(primary_key=True)
    name = models.CharField("Reader Name", max_length=50)
    device_zone = models.SmallIntegerField("Zone", null=True, blank=True)
    # reader_update = models.SmallIntegerField(null = True, blank = True)
    # reader_status = models.SmallIntegerField(choices = rdmode_choices, null = True, blank = True)
    # is_isolate = models.SmallIntegerField('Isolate', choices = isolate_choice, null = True, blank = True)
    # reader_function = models.SmallIntegerField('Reader Function', choices = rdfunc_choices, null = True, blank = True)
    # reader_type = models.SmallIntegerField('Reader Type', choices = rdtype_choices, null = True, blank = True)
    # security_mode = models.SmallIntegerField('Arm Mode', choices = rdmode_choices, null = True, blank = True)
    # off_sec_schedule = models.SmallIntegerField("Disarm Schedule", choices = schedule_choice, null = True, blank = True)
    # door_unlock_timer = models.SmallIntegerField('Door Unlock Timer(Sec)', choices = time_choice, null = True, blank = True)
    # pre_alarm_timer = models.SmallIntegerField('Pre Alarm Timer(Sec)', choices = time_choice, null = True, blank = True)
    # dotl = models.SmallIntegerField('DOLT Timer(Sec)', choices = time_choice, null = True, blank = True)
    # exit_button_input = models.SmallIntegerField('Exit Button Input', choices = input_choice, null = True, blank = True)
    # door_contact_input = models.SmallIntegerField('Door Contact Input', choices = input_choice, null = True, blank = True)
    # door_lock_output = models.SmallIntegerField('Door Lock Output', choices = output_choice, null = True, blank = True)
    # pin_mode = models.SmallIntegerField('AccessMode', choices = pinmode_choices, null = True, blank = True)
    # pin_schedule_id = models.SmallIntegerField('PIN Schedule ID', choices = schedule_choice, null = True, blank = True)
    # ap_entry_exit = models.SmallIntegerField('Entry/Exit Reader', choices = ap_choices, null = True, blank = True)
    # ap_mode = models.SmallIntegerField('Antipassback Mode', choices = apmode_choices, null = True, blank = True)
    # number_of_card = models.SmallIntegerField('Number of Card(s)', choices = cardno_choice, null = True, blank = True)
    # toggle_mode = models.SmallIntegerField(choices = toggle_choice, null = True, blank = True)
    # interlock_output = models.SmallIntegerField(choices = output_choice, null = True, blank = True)
    # reader_online_control = models.SmallIntegerField(choices = online_choices, null = True, blank = True)
    grant_eventact = models.IntegerField("Access Grant", null=True, blank=True)
    deny_eventact = models.IntegerField("Access Denied", null=True, blank=True)
    guard_tour_eventact = models.IntegerField("Guard Tour", null=True, blank=True)
    engineer_eventact = models.IntegerField("Engineer", null=True, blank=True)
    vip_eventact = models.IntegerField("VIP", null=True, blank=True)
    management_eventact = models.IntegerField("Management", null=True, blank=True)
    dotl_eventact = models.IntegerField("DOTL", null=True, blank=True)
    door_force_eventact = models.IntegerField("Door Force Open", null=True, blank=True)
    dotl_restore_eventact = models.IntegerField(
        "DOTL Restore Action", null=True, blank=True
    )
    force_open_restore_eventact = models.IntegerField(
        "Forced Open Restore Action", null=True, blank=True
    )
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class ControllerGroups(models.Model):
    group_id = models.SmallIntegerField("Group ID", validators=[MinValueValidator(1)])
    name = models.CharField("Description", max_length=30)
    description = models.CharField(blank=True, max_length=100)
    reader_id = models.ManyToManyField(
        DeviceReaders, verbose_name="All Reader Member", blank=True
    )
    input_id = models.ManyToManyField(
        DeviceInputs, verbose_name="All Input Member", blank=True
    )
    output_id = models.ManyToManyField(
        DeviceOutputs, verbose_name="All Output Member", blank=True
    )

    def __str__(self):
        return self.name


class LiftControllerOutputs(models.Model):
    reader_id = models.ForeignKey(DeviceReaders, verbose_name="Reader No", default=0)
    output_id = models.ForeignKey(DeviceOutputs, verbose_name="Devices", default=0)
    reader_no = models.SmallIntegerField(default=0)

    def __str__(self):
        return str(self.reader_id)


class EventAction(models.Model):
    rd_command_choices = (
        (1, "Arm"),
        (2, "Unlock"),
        (3, "Lock"),
        (4, "Grant Access"),
        (5, "Isolate"),
        (6, "Normal"),
        (7, "Disarm"),
    )
    in_command_choices = (
        (1, "Arm"),
        (2, "Disarm"),
        (3, "Isolate"),
        (4, "Normal"),
    )
    out_command_choices = (
        (1, "Activate"),
        (2, "Deactivate"),
        (3, "Isolate"),
        (4, "Normal"),
    )

    name = models.CharField("Name", max_length=50, blank=True)
    event_action_id = models.SmallIntegerField(
        "Event Action ID",
        unique=True,
        validators=[MaxValueValidator(54), MinValueValidator(1)],
    )
    group_id = models.ForeignKey(ControllerGroups, verbose_name="Group ID")
    reader_command = models.IntegerField(
        "Reader Command", choices=rd_command_choices, null=True, blank=True
    )
    input_command = models.IntegerField(
        "Input Command", choices=in_command_choices, null=True, blank=True
    )
    output_command = models.IntegerField(
        "Output Command", choices=out_command_choices, null=True, blank=True
    )
    send_host_event = models.BooleanField("Send Host Event")
    send_terminal_event = models.BooleanField("Send Terminal Event")
    script_id = models.ForeignKey(
        Script, verbose_name="Script ID", null=True, blank=True
    )

    def __str__(self):
        return self.name


class SystemMode(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, blank=True)
    information = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.mode


# class SystemAddr(models.Model):
#    id = models.AutoField(primary_key = True)
#    hostname = models.CharField(max_length = 20, null=True, blank=True)
#    ip_addr = models.CharField(max_length = 20, null=True, blank=True, unique=True)
#    gw_addr = models.CharField(max_length = 20, null=True, blank=True, unique=True)
#    net_mask = models.CharField(max_length = 20, null=True, blank=True)
#    mac_addr = models.CharField(max_length = 20, null=True, blank=True)

#    def __str__(self):
#        return self.ip_addr


class CardFormat(models.Model):
    card_format_id = models.IntegerField(primary_key=True)
    description = models.CharField(max_length=40)
    card_format_type = models.IntegerField("Card Format Type", null=True, blank=True)
    id_data_length = models.SmallIntegerField("Id Data Length", null=True, blank=True)
    start_parity = models.SmallIntegerField("Start Parity", null=True, blank=True)
    end_parity = models.SmallIntegerField("End Parity", null=True, blank=True)
    site_code_start = models.SmallIntegerField("Site Code Start", null=True, blank=True)
    site_code_length = models.SmallIntegerField(
        "Site Code Length", null=True, blank=True
    )
    card_id_start = models.SmallIntegerField("Card Id Start", null=True, blank=True)
    card_id_length = models.SmallIntegerField("Card Id Length", null=True, blank=True)
    is_selected = models.NullBooleanField()

    def __str__(self):
        return self.description


class ModuleConfig(models.Model):
    address = models.IntegerField("Address", null=True, blank=True)  # 1 Byte
    status = models.IntegerField(
        "Online", null=True, blank=True
    )  # 1 Byte, 0 = disconnected, 1= connected
    module_id = models.CharField("Module ID", max_length=50, null=True, blank=True)  # 16 Bytes
    group_no = models.IntegerField(
        "Group No.", null=True, blank=True
    )  # 1 Byte,  1 = P918, 2 = P920, 3 = P930, 4 = P940, 0 = Master
    is_isolate = models.IntegerField(
        "Isolate", null=True, blank=True
    )  # 1 Byte, 0 = Not isolate, 1 = isolated
    description = models.CharField("Description", max_length=40, null=True, blank=True)
    bom_rev = models.CharField("BOM Revision", max_length=15, null=True, blank=True)  # [Vx.xx]
    test_date = models.CharField(
        "Board Testing Date", max_length=15, null=True, blank=True
    )  # [DDMMYYYY]
    serial_no = models.CharField(
        "Serial Number", max_length=15, null=True, blank=True
    )  # [P9xx00000]
    model_no = models.CharField("Model Number", max_length=15, null=True, blank=True)  # [P9xx]

    def __str__(self):
        return self.module_id


# class ModuleConfig(models.Model):
#    address = models.IntegerField('Address', null = True, blank = True)    # 1 Byte
#    is_isolate = models.IntegerField('Isolate', null = True, blank = True)    # 1 Byte, 0 = Not isolate, 1 = isolated
#    description = models.CharField('Description', max_length = 40, blank = True, unique = True)
#    register_module = models.OneToOneField(Unregister_Module, verbose_name = 'Register Module', null = True, blank = True)

#    def __str__(self):
#        return '{0}: {1}'.format(self.address, self.description)


class R385config(models.Model):
    id = models.AutoField(primary_key=True)
    device_zone = models.SmallIntegerField("Zone", null=True, blank=True)
    device_mode = models.SmallIntegerField("Mode", null=True, blank=True)
    device_keypad = models.SmallIntegerField("Keypad", null=True, blank=True)
    device_message = models.CharField("Message", max_length=256, blank=True)

    def __str__(self):
        return self.description


class R385Function(models.Model):
    id = models.AutoField(primary_key=True)
    device_zone = models.SmallIntegerField("Zone", null=True, blank=True)
    fn_number = models.SmallIntegerField("Number", null=True, blank=True)
    fn_data = models.CharField(
        "Data",
        max_length=20,
        blank=True,
        null=True,
    )
    fn_color = models.CharField(
        "Color",
        max_length=10,
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.description


class R385Default(models.Model):
    id = models.AutoField(primary_key=True)
    number = models.SmallIntegerField("Number", null=True, blank=True)
    message = models.CharField("Message", max_length=256, blank=True)
    data = models.CharField(
        "Data",
        max_length=20,
        blank=True,
        null=True,
    )
    color = models.CharField(
        "Color",
        max_length=10,
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.description


class IconDefinition(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, blank=True)
    description = models.CharField(max_length=100, blank=True)
    type = models.SmallIntegerField()

    def __str__(self):
        return self.mode


class Communication(models.Model):
    id = models.AutoField(primary_key=True)
    host_name = models.CharField(max_length=50, blank=True)
    ip_address = models.CharField(max_length=20, blank=True)
    gateway = models.CharField(max_length=20, blank=True)
    netmask = models.CharField(max_length=20, blank=True)
    mac_address = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.mode


class Firmware(models.Model):
    name = models.CharField(max_length=255, blank=True)
    # path = models.FileField(upload_to = 'firmware')
    path = models.FileField(storage=firmware_storage)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.mode


class DeviceReadersAction(models.Model):
    action_choices = ((0, "Event Action"), (1, "Script"))
    reader_id = models.ForeignKey(DeviceReaders, verbose_name="Reader No", default=0)
    grant_action = models.SmallIntegerField(
        "Access Grant Action", choices=action_choices, null=True, blank=True, default=0
    )
    deny_action = models.SmallIntegerField(
        "Access Denied Action", choices=action_choices, null=True, blank=True, default=0
    )
    guard_tour_action = models.SmallIntegerField(
        "Guard Tour Action", choices=action_choices, null=True, blank=True, default=0
    )
    engineer_action = models.SmallIntegerField(
        "Engineer Action", choices=action_choices, null=True, blank=True, default=0
    )
    vip_action = models.SmallIntegerField(
        "VIP Action", choices=action_choices, null=True, blank=True, default=0
    )
    management_action = models.SmallIntegerField(
        "Management Action", choices=action_choices, null=True, blank=True, default=0
    )
    dotl_action = models.SmallIntegerField(
        "DOTL Action", choices=action_choices, null=True, blank=True, default=0
    )
    door_force_action = models.SmallIntegerField(
        "Door Force Open Action",
        choices=action_choices,
        null=True,
        blank=True,
        default=0,
    )
    dotl_restore_action = models.SmallIntegerField(
        "DOTL Restore Action", choices=action_choices, null=True, blank=True, default=0
    )
    force_open_restore_action = models.SmallIntegerField(
        "Forced Open Restore Action",
        choices=action_choices,
        null=True,
        blank=True,
        default=0,
    )

    grant_script = models.IntegerField(
        "Access Grant Script", null=True, blank=True, default=0
    )
    deny_script = models.IntegerField(
        "Access Denied Script", null=True, blank=True, default=0
    )
    guard_tour_script = models.IntegerField(
        "Guard Tour Script", null=True, blank=True, default=0
    )
    engineer_script = models.IntegerField(
        "Engineer Script", null=True, blank=True, default=0
    )
    vip_script = models.IntegerField("VIP Script", null=True, blank=True, default=0)
    management_script = models.IntegerField(
        "Management Script", null=True, blank=True, default=0
    )
    dotl_script = models.IntegerField("DOTL Script", null=True, blank=True, default=0)
    door_force_script = models.IntegerField(
        "Door Force Open  Script", null=True, blank=True, default=0
    )
    dotl_restore_script = models.IntegerField(
        "DOTL Restore Script", null=True, blank=True, default=0
    )
    force_open_restore_script = models.IntegerField(
        "Forced Open Restore Script", null=True, blank=True, default=0
    )

    grant_prescript = models.IntegerField(
        "Access Grant Pre Script", null=True, blank=True, default=0
    )
    deny_prescript = models.IntegerField(
        "Access Denied Pre Script", null=True, blank=True, default=0
    )
    guard_tour_prescript = models.IntegerField(
        "Guard Tour Pre Script", null=True, blank=True, default=0
    )
    engineer_prescript = models.IntegerField(
        "Engineer Pre Script", null=True, blank=True, default=0
    )
    vip_prescript = models.IntegerField(
        "VIP Pre Script", null=True, blank=True, default=0
    )
    management_prescript = models.IntegerField(
        "Management Pre Script", null=True, blank=True, default=0
    )
    dotl_prescript = models.IntegerField(
        "DOTL Pre Script", null=True, blank=True, default=0
    )
    door_force_prescript = models.IntegerField(
        "Door Force Open Pre Script", null=True, blank=True, default=0
    )
    dotl_restore_prescript = models.IntegerField(
        "DOTL Restore Pre Script", null=True, blank=True, default=0
    )
    force_open_restore_prescript = models.IntegerField(
        "Forced Open Restore Pre Script", null=True, blank=True, default=0
    )


class DeviceInputsAction(models.Model):
    action_choices = ((0, "Event Action"), (1, "Script"))
    input_id = models.ForeignKey(DeviceInputs, verbose_name="Input No", default=0)

    alarm_action = models.SmallIntegerField(
        "Alarm Activated Action",
        choices=action_choices,
        null=True,
        blank=True,
        default=0,
    )
    restore_action = models.SmallIntegerField(
        "Restore Action", choices=action_choices, null=True, blank=True, default=0
    )
    fault_action = models.SmallIntegerField(
        "Fault ACtion", choices=action_choices, null=True, blank=True, default=0
    )

    alarm_script = models.IntegerField(
        "Alarm Activated Script", null=True, blank=True, default=0
    )
    restore_script = models.IntegerField(
        "Restore Script", null=True, blank=True, default=0
    )
    fault_script = models.IntegerField("Fault Script", null=True, blank=True, default=0)

    alarm_prescript = models.IntegerField(
        "Alarm Activated Pre Script", null=True, blank=True, default=0
    )
    restore_prescript = models.IntegerField(
        "Restore Pre Script", null=True, blank=True, default=0
    )
    fault_prescript = models.IntegerField(
        "Fault Pre Script", null=True, blank=True, default=0
    )
