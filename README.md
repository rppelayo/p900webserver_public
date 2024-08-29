## Version v3.0.23test20240828

1. V5 board support, 15 slave modules, 448 inputs, 352 outputs, 128 readers
2. Modified the webserver communication protocol to expand the number of slave modules, readers, inputs, and outputs

## Version v1.0.23

1. Fixed "reboot" button 

## Version v1.0.22

1. Added setting_system_page
2. Added hardware_communication_page
3. Added python_scripting
4. Added photo_event_settings
5. Added lift_integration
6. Changed to use uwsgi for web server

## v1.0.0016.20
================ Fixed issues/ improvement:

Added global counter to support access grant limit
Added script editor
added script/api report
fixed bug in add_event api
p.s. Please add the following into systemConfig.ini file:

[SCRIPT] pythonscript = ENABLE
