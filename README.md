## Version v3.0.23test2

1. Changed the controller event for the Ethernet event codes from 22, 23, 24, 25 to 2B, 2C, 2D, 2E.
2. Added three new input event types: 91, 92, and 93.

## Version v3.0.23test1

1. Added support for including version or other information in the upgrade file name for p900master and p900webserver.

## Version v3.0.23test20240830

1. The module, reader, input, output zones are now populated correctly upon user login.
2. Added logic to expire the earliest session when a valid user attempts to log in after reaching the maximum user limit.

## Version v3.0.23test20240828

1. V5 board support, 15 slave modules, 448 inputs, 352 outputs, 128 readers.
2. Modified the webserver communication protocol to expand the number of slave modules, readers, inputs, and outputs.

## Version v1.0.23

1. Fixed "reboot" button.

## Version v1.0.22

1. Added setting_system_page.
2. Added hardware_communication_page.
3. Added python_scripting.
4. Added photo_event_settings.
5. Added lift_integration.
6. Changed to use uwsgi for web server.

## v1.0.0016.20

Fixed issues/ improvement:

1. Added global counter to support access grant limit.
2. Added script editor.
3. added script/api report.
4. fixed bug in add_event api.
