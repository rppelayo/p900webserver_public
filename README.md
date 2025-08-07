# P900 V5 Webserver Change Log

## Version v3.0.23t66

- Fixed event page live update

## Version v3.0.23t65

- Allow user to upload own certificate; fix for reboot/restart network loading times; "suspicious operation" errorr 

## Version v3.0.23t64

- Fix issues with changing IP address, rebooting, restarting network and factory reset

## Version v3.0.23t63

- Added splash screen while firmware upgrade process is on going

## Version v3.0.23t62

- Change countdown to loading screen for reboot, factory reset and initialize db

## Version v3.0.23t61

- Updated firmware upgrade storage path in settings.py

## Version v3.0.23t60

- Changed firmware upload folder to /tmp/upload

## Version v3.0.23t59

- removed message as it is no longer relevant
- fixed incorrect cert name on nginx config

## Version v3.0.23t58

- Prevent adding user with blank login ID.
- Fixed the issue where the locked icon is not updating.

## Version v3.0.23t57

- Fixed the issue of the mac address not being extracted correctly.

## Version v3.0.23t56

- Improved the module update.

## Version v3.0.23t55

- Improved the events auto-refresh/update.

## Version v3.0.23t54

- Enhanced the events update for the event monitoring page.

## Version v3.0.23t53

- Enhanced the can slave module relocations.

## Version v3.0.23t52

- Refactored the reader, input, and output index view.

## Version v3.0.23t51

- Added system reboot.

## Version v3.0.23t50

- Improved reader, input, and output index view.

## Version v3.0.23t49

- Added password policy on Nextion display.
- Added /root/p900backups/ and /root/p900scripts/ directories to separate backups and scripts.

## Version v3.0.23t48

- Population of readers, inputs, and outputs for Reader slave modules.

## Version v3.0.23t47

- Enhanced first-time login password change flow.

## Version v3.0.23t46

- Added resetting login_retry to 0 when successful login.

## Version v3.0.23t45

- Reset all user security settings when toggling password policy to ENABLE.
- Fixed a user last_login display issue.

## Version v3.0.23t44

- Reset last_login to None for all users when toggling password policy to ENABLE.

## Version v3.0.23t43

- Updated default password to accommodate disabled password policy.

## Version v3.0.23t42

- Unified the password change flow for login redirection and webpage links.

## Version v3.0.23t41

- Fixed error when setting datatime.

## Version v3.0.23t40

- Added password expiry access control.

## Version v3.0.23t39

- Added toggle for enabling/disabling the password policy.

## Version v3.0.23t38

- Fixed the issue of pw_changedon updating when the user is updated even if the password is not changed.

- /root/p900backups/db.dump

## Version v3.0.23t37

- Added password_expiry_days and password_warning_days for password policy.
- Added setting for password_expiry_days and password_warning_days only if the current use is manager.

- /root/p900backups/db.dump

## Version v3.0.23t36

- Revoke user identifications after a pre-defined number of failed logon attempts.
- Added setting for login_retry_limit only if the current use is manager.

## Version v3.0.23t35

- Prevent password reuse of at least three (3) previous passwords.

## Version v3.0.23t34

- Added enforce 12-character password policy.

## Version v3.0.23t33

- Added first login check.

## Version v3.0.23t32

- Upgraded factory reset and db init.

- /root/p900scripts/database_initialization.sh
- /root/p900scripts/factory_reset.sh
- /root/p900backups/ipconfig.bin.bak
- /root/p900backups/systemConfig.ini.bak
- /etc/init.d/S87instalpsql
- /etc/init.d/\_S86applnProgram

## Version v3.0.23t31

- Added enforce HTTPS for all pages.

## Version v3.0.23t30

- Fixed diagnostic logs error message display.

## Version v3.0.23t29

- Added diagnostic logs.

## Version v3.0.23t28

- Avoid early redirect during reboot.

## Version v3.0.23t27

- Fixed user can not edit password.

## Version v3.0.23t26

- Add API for factory reset and db init for bug No. 2.
- port "Reverse 7 Bytes on 58-bit Wiegand" settings from V4 for bug No. 4.
- Download card from ibss issue for bug No. 6.

## Version v3.0.23t25

- Added output events.

## Version v3.0.23t24

- Fixed circular imports in hardware/views and useracc/views.

## Version v3.0.23t23

- Added events related to reboot, db init and factory reset.

## Version v3.0.23t22

- Added validating if the direct-to-cloud received data is the acknowledgement response.

## Version v3.0.23t21

- Added preventing multiple AJAX requests.

## Version v3.0.23t20

- Added factory reset and database initialization button.

## Version v3.0.23t19

- Added reboot button.

## Version v3.0.23t18

- Added dynamic update of the ip address, gateway, and subnet mask in the hardware communication page.

## Version v3.0.23t17

- Fixed internal server error when enable/disable user.

## Version v3.0.23t16

- Added Direct-to-Cloud diagnostics.

## Version v3.0.23t15

- Added user management.

## Version v3.0.23t14

- Implement login/logout APIs for navikey.

## Version v3.0.23t13

- Improved network restart flow with immediate redirection upon availability.

## Version v3.0.23t12

- Added network restart and redirection to the new IP address after IP change.

## Version v3.0.23t11

- Added uploading of platform files.

## Version v3.0.23t10

- Added replace slave module feature.

## Version v3.0.23t9

- Added configuration for rollershuttle detection.

## Version v3.0.23test8

- Added script_id field to the Script model.
- Added execution_time field to the Script model.
- Added separate migrations.

## Version v3.0.23test7

- Fixed output deactivate icon to black color.

## Version v3.0.23test6

- Added preventing duplicate input/output entries.
- Added auto refresh for the input/output page.

## Version v3.0.23test5

- Added handling missing p900 upgrade files.
- Added import_script.

## Version v3.0.23test4

- Added auto refresh for the module page.

## Version v3.0.23test3

- Added input mode for "Open" and "Short" input status on input index page.
- Changed the controller event for the Ethernet event codes from 22, 23, 24, 25 to 2B, 2C, 2D, 2E.
- Added three new input event types: 91, 92, and 93.
- Added support for including version or other information in the upgrade file name for p900master and p900webserver.

## Version v3.0.23test2

- The module, reader, input, output zones are now populated correctly upon user login.
- Added logic to expire the earliest session when a valid user attempts to log in after reaching the maximum user limit.

## Version v3.0.23test1

- V5 board support, 15 slave modules, 448 inputs, 352 outputs, 128 readers.
- Modified the webserver communication protocol to expand the number of slave modules, readers, inputs, and outputs.

## Version v1.0.23

- Fixed "reboot" button.

## Version v1.0.22

- Added setting_system_page.
- Added hardware_communication_page.
- Added python_scripting.
- Added photo_event_settings.
- Added lift_integration.
- Changed to use uwsgi for web server.

## v1.0.0016.20

Fixed issues/ improvement:

- Added global counter to support access grant limit.
- Added script editor.
- added script/api report.
- fixed bug in add_event api.
