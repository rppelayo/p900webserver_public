var CheckboxSwitch = function () {

    var handleSwitchs = function () {
        $('.chkSwitch').bootstrapSwitch();
        $('.cardAccessSwitch').bootstrapSwitch('onText', '<i class="fa fa-check"></i>');
        $('.cardAccessSwitch').bootstrapSwitch('offText', '<i class="fa fa-times"></i>');
        $('.cardAccessSwitch').bootstrapSwitch('size', 'small');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('onColor', 'default');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('offColor', 'success');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('onText', 'OFF');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('offText', 'ON');
        $('.exmSwitch').bootstrapSwitch('size', 'small');
        $('.exmSwitch').bootstrapSwitch('onColor', 'success');

        //dataimport
        $('.dataImportSwitch').bootstrapSwitch();
        $('.dataImportLocalSwitch').bootstrapSwitch('onText', ' Local ');
        $('.dataImportLocalSwitch').bootstrapSwitch('offText', ' Remote ');
        
        //dataVisulaization
        $('.stackSwitch').bootstrapSwitch();
        $('.stackSwitch').bootstrapSwitch('labelText', 'Stack');
        $('.stackSwitch').bootstrapSwitch('onText', '<i class="fa fa-check"></i>');
        $('.stackSwitch').bootstrapSwitch('offText', '<i class="fa fa-times"></i>');

        $('.chartOptSwitch').bootstrapSwitch();
        $('.chartOptSwitch').bootstrapSwitch('onText', 'Multi');
        $('.chartOptSwitch').bootstrapSwitch('offText', 'Basic');

        $('.dateAxisOptSwitch').bootstrapSwitch();
        $('.dateAxisOptSwitch').bootstrapSwitch('labelText', 'Axis');
        $('.dateAxisOptSwitch').bootstrapSwitch('offText', ' (x) ');
        $('.dateAxisOptSwitch').bootstrapSwitch('onText', ' (y) ');

        $('.reportSwitch').bootstrapSwitch();
        $('.reportSwitch').bootstrapSwitch('onText', '<i class="fa fa-check"></i>');
        $('.reportSwitch').bootstrapSwitch('offText', '<i class="fa fa-times"></i>');

        $('.nvrSwitch').bootstrapSwitch();
        $('.nvrSwitch').bootstrapSwitch('onText', '<i class="fa fa-check"></i>');
        $('.nvrSwitch').bootstrapSwitch('offText', '<i class="fa fa-times"></i>');

    }


    return {
        init: function () {
            handleSwitchs();
        }
    };

}();

