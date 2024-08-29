var ManageController = function () {

    var init = function () {

        $(document).on("click", ".btn.red.btn-sm.pull-right.delete-controller", function () {
            var data = $(this).data("controller-id").split("//");
            var controllerId = data[0];
            var channelId = data[1];

            deleteController(controllerId,channelId);
        });
    }

    var handleControllerSeries = function () {
        $("#controller-series-dropdown").change(function () {
            var item = $(this).val();
            $("#ControlPanel_ControllerSeries").val(item);
            setExtensionModuleTab(item);
        });
    }

    var setExtensionModuleTab = function (series) {
        if (series == "ACU1000") {
            $.get('AccessControlPanel/ExtensionModuleACU1000Partial', function (data) {
                $('#extensionModuleDtls').html(data);
            });
        }
        else if (series == "ACU302") {
            $.get('AccessControlPanel/ExtensionModuleC302Partial', function (data) {
                $('#extensionModuleDtls').html(data);
            });
        } else {

            $('#extensionModuleDtls').html('');

        }
    }

    var addController = function () {
        $('#divRightDown').html('');
        $.get('AccessControlPanel/Create', function (data) {
            $('#divRightDown').html(data);
        });
        $('#divRightDown').show();
        $('#divRightUp').hide();
    }

    var editController = function (id) {
        $('#divRightDown').html('');
        $.get('AccessControlPanel/Edit/' + id, function (data) {
            $('#divRightDown').html(data);
            var controllerseries = $("#ControlPanel_ControllerSeries").val();
            $("#controller-series-dropdown").val(controllerseries);
            $("#controller-series-dropdown").select2({
                placeholder: "Select..."
            });
            $("#controller-series-dropdown").attr('disabled', 'disabled');
            //setExtensionModuleTab($("#ControlPanel_ControllerSeries").val());
        });
        $('#divRightDown').show();
        $('#divDetailDown').hide();
    }

    var deleteController = function (id, cid) {
        bootbox.dialog({
            message: "This Controller will be permanently deleted and cannot be recovered!<br/>Are you sure?",
            title: "Deleting",
            buttons: {
                danger: {
                    label: "Delete",
                    className: "btn-danger",
                    callback: function () {
                        $.ajax({
                            type: "POST",
                            url: 'AccessControlPanel/Delete',
                            data: { id: id, channelId : cid },
                            success: function (result) {
                                $('#divRightUp').html('');
                                $("#listViewCtrl").data("kendoListView").dataSource.read();
                            }
                        });
                    }
                },
                main: {
                    label: "Cancel",
                    className: "btn-default"
                }
            }
        });
    }

    var onItemSelected = function (e) {
        var tree = $('#tvController').data('kendoTreeView');
        var selectedNode = tree.dataItem(e.node);

        var node = tree.dataItem(e.node);
        var parent = $(e.node).parents('li').first().children('div').text();
        var extType = 0, parentId = 0;

        if (parent != "") {
            extType = selectedNode.extType;
            parentId = selectedNode.parentId;
        }
        else {
            parentId = selectedNode.id;
        }

        $.ajax({
            type: "GET",
            url: 'AccessControlPanel/GetControllerDetailsExt',
            data: {
                id: parentId,
                extType: extType
            },
            success: function (data) {
                $("#divRightUp").html(data);
            }
        });

        $('#divRightDown').hide();
        $('#divRightUp').show();
    }

    var selectController = function (id, extType) {
        $.ajax({
            type: "GET",
            url: $('#AccessControlPanelUrl').val() + "/GetControllerDetailsExt",
            data: {
                id: id,
                extType: extType
            },
            success: function (data) {
                $("#divRightUp").html(data);
            }
        });

        $('#divRightDown').hide();
        $('#divRightUp').show();
    }

    function searchController() {
        var grid = $("#GridSearchCtrl").data("kendoGrid");

        var stxt = $('#txtSearchCtrl').val();
        var sfilter = new Array();
        if (stxt) {
            stxt = stxt;
            sfilter.push({ field: "ControllerName", operator: "contains", value: stxt });
        }
        grid.dataSource.filter(sfilter);
    }

    var saveController = function () {
        var validator = $("#hasValidation").kendoValidator().data("kendoValidator");
        if (!validator.validate()) {
            return false;
        }
        else {
            var act = '@Model.Action';
            $.ajax({
                type: "POST",
                url: 'AccessControlPanel/' + $('#Action').val(),
                data: $('#frmController').serializeArray(),
                success: function (data) {
                    if (data != "") {
                        $("#errorMessage").addClass("alert alert-error");
                        $("#errorMessage").html(data.ErrorMessage);
                    }
                    else {
                        if (act == "EditController") {
                            selectCurrentController();
                        }
                        else {
                            selectNewController();
                        }
                    }
                },
                error: function () {
                    alert("error");
                }
            });
        }
    }

    function selectCurrentController() {
        $("#listViewCtrl").data("kendoListView").dataSource.read();

        var cid = $(".ControllerId").val();
        var ext = $("#ExtensionType").val();

        ManageController.selectController(cid, ext);
    }

    function selectNewController() {
        $("#listViewCtrl").data("kendoListView").dataSource.read();

        setTimeout(function () {
            var maxId = 0, currId = 0;

            $('div #listViewCtrl > ol > li').each(function () {
                currId = $(this).attr("data-id");
                if (currId > maxId) {
                    maxId = currId;
                }
            });
            ManageController.selectController(maxId, 0);
        }, 1000);
    }

    function selectGuidanceIds() {
        var eId = $("#ControlPanel_GuidanceId").val();
        if (eId != "") {
            $.get('AccessControlPanel/GetGuidanceMemo/' + eId, function (data) {
                $('#divMemo').html(data);
            });
        }
        else {
            $('#divMemo').html('');
        }
    }

    function ScanAllControllerVersion() {
        $('div #listViewCtrl > ol > li').each(function () {
            var ctrlId = $(this).attr("data-id");

            //$(spanId).html("<i class='fa fa-thumbs-o-up'></i>");

            $.ajax({
                type: "POST",
                url: $('#AccessControlPanelUrl').val() + "/GetFirmwareVersion",
                data: { 'ControllerId': ctrlId },
                success: function (result) {
                    console.log(JSON.stringify(result));
                    var spanId = ".spanFw" + result.ControllerId;

                    if (result.Version == "" || result.Version == "Invalid" || result.Version == null)
                        $(spanId).html("<i class='fa fa-times-circle' style='color:red'></i>");
                    else
                        $(spanId).html("<i class='fa fa-check-circle' style='color:green'></i>");

                }
            });
        });
    }

    return {
        init: function () {
            init();
        },
        selectController: function (id, extType) {
            selectController(id, extType);

        },
        addController: function () {
            addController();
        },
        editController: function (id) {
            editController(id);
        },
        handleControllerSeries: function () {
            handleControllerSeries();
        },
        saveController: function () {
            saveController();
        },
        selectGuidanceIds: function () {
            selectGuidanceIds();
        },
        scanVersion: function () {
            ScanAllControllerVersion();
        }
    };

}();

var ManageCommChannel = function () {

    var addCommChannel = function () {
        $.get('CommChannel/Create', function (data) {
            $('#commChDetails').html(data);
        });
    }

    var editCommChannel = function (id) {
        $.get('CommChannel/Edit/' + id, function (data) {
            $('#commChDetails').html(data);
        });
    }

    var changeIsolateStatus = function () {
        
        var cid = $("#ControlDisplay_CommChannelId").val();
        if ($('#ControlDisplay_CommChannelIsIsolate').attr('checked')) {
            sBool = true;
        }
        else {
            sBool = false;
        }

        $.ajax({
            type: "POST",
            url: 'CommChannel/EditCommChIsolate',
            data: { id: cid, 'isIsolate': sBool },
            success: function (result) { }
        });
    }

    function selectPortType(id) {
        var e = $("#CommChannel_PortType").val();
        if (e == "Serial") {
            $.get('CommChannel/Serial/' + id, function (data) {
                $('#moredetails').html(data);
            });
        }
        else if (e == "TCPIP") {
            $.get('CommChannel/TCPIP/' + id, function (data) {
                $('#moredetails').html(data);
            });
        }

    }

    function selectCommChannel() {
        var dropdownlist = $("#ControlPanel_CommChannelId").data("kendoComboBox");
        var dropdownlistId = dropdownlist.value();
        if (dropdownlistId == 0) {
            addCommChannel();
        }
        else {
            editCommChannel(dropdownlistId);
        }
    }

    $('.isolateSwitch').live('click', function (e) {        
        changeIsolateStatus();
    });

    return {
        init: function () { },
        changeIsolateStatus: function () {
           // alert(e.target.tagName.toUpperCase());
            changeIsolateStatus();
        },
        addCommChannel: function () { addCommChannel(); },
        editCommChannel: function (e) { editCommChannel(e); },
        selectPortType: function (e) {
            selectPortType(e);
        },
        selectCommChannel: function () {
            selectCommChannel();
        }
    };
}();

var ManageComponentButton = function () {
    var wireControllerGroupButtons = function () {
        $(document).on("click", ".btn.blue.editcontrollergroup", function () {
            var groupId = $(this).attr('id');
            var grouptype = $(this).data('group-type');
            ManageDevices.editComponent(groupId, 'ControllerGroup', grouptype);
        });

        $(document).on("click", ".btn.red.deletecontrollergroup", function () {
            var groupId = $(this).attr('id');
            ManageDevices.deleteComponent(groupId, 'ControllerGroup');
        });

        $(document).on("click", ".btn.blue.editeventaction", function () {
            var id = $(this).attr('id');
            ManageDevices.editComponent(id, 'EventAction', '');
        });

        $(document).on("click", ".btn.red.deleteeventaction", function () {
            var id = $(this).attr('id');
            ManageDevices.deleteComponent(id, 'EventAction');
        });

        $(document).on("click", ".btn.red.deleteliftoutput", function () {
            var id = $(this).attr('id');
            ManageDevices.deleteComponent(id, 'LiftControllerOutput');
        });
    }
    return {

        init: function () {
            wireControllerGroupButtons();
        },

    };

}();

var ManageDevices = function () {

    console.log('load manage devices');


    $(document).on("click", ".deviceTab", function () {
        var dtype = $(this).attr('name');
        console.log(dtype);
        loadDeviceInfo(dtype);
    });
   

    var loadDeviceInfo = function (tab) {
        switch (tab) {

            case "Reader":
                var listView = $('#listViewReader').data('kendoListView');
                listView.dataSource.read();
                DeviceOnlineControls.getDeviceStatus(tab);
                break;
            case "Input":
                var listView = $('#listViewInput').data('kendoListView');
                listView.dataSource.read();
                DeviceOnlineControls.getDeviceStatus(tab);
                break;
            case "Output":
                var listView = $('#listViewOutput').data('kendoListView');
                listView.dataSource.read();
                DeviceOnlineControls.getDeviceStatus(tab);
                break;
            case "Group":
                var listView = $('#ControllerGroupGrid').data('kendoGrid');
                listView.dataSource.read();
                break;
            case "LFT":
                var grid = $('#LiftControllerOutputGrid').data('kendoGrid');
                grid.dataSource.read();
                break;
            case "Action":
                var grid = $('#EventActionGrid').data('kendoGrid');
                grid.dataSource.read();
                break;
            case "Configuration":
                var grid = $('#inputTreeview').data('kendoTreeView');
                grid.dataSource.read();
                break;
            default:
        }

    }

    //shared--------------------------------------
    var editDevice = function (id, deviceType) {

        var furl = $('#Device' + deviceType + 'Url').val() + "/Edit";

        $('#divRightDown').html('');
        $.ajax({
            url: furl,
            data: { id: id },
            success: function (data) {
                $('#divRightDown').html(data);
            }
        });

        $('#divRightDown').show();
        $('#divDetailDown').hide();
    }

    var saveDevice = function (deviceType) {

        var furl = $('#Device' + deviceType + 'Url').val() + "/Edit";

        $.ajax({
            type: "POST",
            url: furl,
            data: $('#frmEdit' + deviceType).serializeArray(),
            dataType: 'json',
            success: function (result) { if (result.success) alert('OK'); }
        });
        $("#listView" + deviceType).data("kendoListView").dataSource.read();
        FormComponents.cancelUpdate();
        DeviceOnlineControls.getDeviceStatus(deviceType);
    }

    var addComponent = function (comp) {

        var cid = $(".ControllerId").val();
        var furl = $('#' + comp + 'Url').val() + '/Create/' + cid;

        $('#divRightDown').html('');

        $.get(furl, { groupType: 'normal' }, function (data) {
            $('#divRightDown').html(data);
            $("#group-form-error-block").hide();
        });

        $('#divRightDown').show();
        $('#divDetailDown').hide();
    }


    var editComponent = function (id, comp, param) {

        $('#divRightDown').html('');

        var furl = comp + '/Edit/' + id; //$('#' + comp + 'Url').val() + '/Edit/' + id;
        
        if (comp == "ControllerGroup") {
            $.get(furl, { groupType: param }, function (data) {
                $('#divRightDown').html(data);
                $("#group-form-error-block").hide();
            });
        }
        else {
            $.get(furl, function (data) {
                $('#divRightDown').html(data);
            });
        }


        $('#divRightDown').show();
        $('#divDetailDown').hide();
    }

    var saveControllerGroup = function (e) {
        var formdata = $("#frmControllerGroup").serializeArray();
        var entityId = $("#ControllerGroup_Id").val();
        var groupUrl;
        if (entityId == 0) {
            groupUrl = $("#add-controller-group-url").val();
        } else {
            groupUrl = $("#edit-controller-group-url").val();
        }
        
        $.post(groupUrl, formdata, function (data) {
            if (data.HasErrors) {
                $("#group-form-error-block-message").text(data.ErrorMessage);
                $("#group-form-error-block").show();
            } else {
                $("#group-form-error-block").hide();
                $("#ControllerGroupGrid").data("kendoGrid").dataSource.read();
                $("#SpecialGroupGrid").data("kendoGrid").dataSource.read();
                FormComponents.cancelUpdate();
            }
        });
    }

    var saveComponent = function (e, comp) {

        var validator = $("#hasValidation").kendoValidator().data("kendoValidator");
        console.log('saving');
        if (!validator.validate()) {
            e.preventDefault();
        }
        else {
            $.ajax({
                type: "POST",
                url: $('#' + comp + 'Url').val() + '/' + $('#' + comp + "_Action").val(),
                data: $('#frm' + comp).serializeArray(),
                success: function(result) {
                    console.log(result);                    
                }
            });


        }
    }

    var deleteComponent = function (id, comp) {

        bootbox.dialog({
            message: "Are you sure to delete this item?",
            title: "Delete",
            buttons: {
                success: {
                    label: "Delete",
                    className: "btn-success",
                    callback:
                        function () {
                            $.ajax({
                                type: "POST",
                                url: comp + '/Delete', // $('#' + comp + 'Url').val() + '/Delete',
                                data: { 'id': id },
                                success: function (result) { if (result.success) alert('OK'); }
                            });

                            $("#" + comp + "Grid").data("kendoGrid").dataSource.read();
                            FormComponents.cancelUpdate();

                        }
                },
                main: {
                    label: "Cancel",
                    className: "btn-default"
                }
            }
        });

    }

    //reader-------------------------------------


    $('#searchReader').click(function (e) {
        var id = "#listReader" + $('#txtReaderZone').val();
        $(".listview-block").removeClass("k-state-selected");
        $(id).addClass("k-state-selected");
        window.location.hash = id;
    });

    $('#txtReaderZone').bind('keypress', function (e) {
        if (e.which === 13) { // return
            $('#searchReader').trigger('click');
        }
    });
    //---------------------------------------------

    //input----------------------------------------

    $('#searchInput').click(function (e) {
        var id = "#listInput" + $('#txtInputZone').val();
        $(".listview-block").removeClass("k-state-selected");
        $(id).addClass("k-state-selected");
        window.location.hash = id;
    });

    $('#txtInputZone').bind('keypress', function (e) {
        if (e.which === 13) { // return
            $('#searchInput').trigger('click');
        }
    });
    //------------------------------------------------

    //output------------------------------------------



    var handleActivateDropdown = function () {
        
        $("#Output_TriggerMethod").change(function () {
            var item = $(this).val();            
            setOutputActivateControl(item);
        });
    }

    var setOutputActivateControl = function (method) {        
        switch (method) {
            case "Pulse":
                $.get($('#pulse-duration-partial-url').val(), function (data) {
                    $('#output-method-placeholder').html(data);
                    $('#pulse-spinner').spinner({ val: 0, step: 1, min: 0, max: 255 });
                });
                break;
            case "Cycle":
                $.get($('#cycle-duration-partial-url').val(), function (data) {
                    $('#output-method-placeholder').html(data);
                    $('#cycle-on-spinner').spinner({ val: 0, step: 1, min: 0, max: 255 });
                    $('#cycle-off-spinner').spinner({ val: 0, step: 1, min: 0, max: 255 });
                });
                break;
            case "ActBySch":
                $.get($('#schedule-partial-url').val(), function (data) {                    
                    $('#output-method-placeholder').html(data);                                      
                });
                break;
            default:
                $('#output-method-placeholder').html("");
                break;
        }
    }


    $('#searchOutput').click(function (e) {
        var id = "#listOutput" + $('#txtOutputZone').val();
        $(".listview-block").removeClass("k-state-selected");
        $(id).addClass("k-state-selected");
        window.location.hash = id;
    });

    $('#txtOutputZone').bind('keypress', function (e) {
        if (e.which === 13) { // return
            $('#searchOutput').trigger('click');
        }
    });

    //-------------------------------------------------------

    //------------ components ---------------------

    $(document).on("click", "#btnSaveLiftControllerOutput", function (e) {
        //saveComponent(e, 'LiftControllerOutput');

        //var validator = $("#hasValidation").kendoValidator().data("kendoValidator");
        //if (!validator.validate()) {
        //    e.preventDefault();
        //}
        //else {
        $.ajax({
            type: "POST",
            url: "LiftControllerOutput/Create",
            data: $('#frmLiftControllerOutput').serializeArray(),
            success: function (result) { if (result.success) alert('OK'); }
        });

        $("#LiftControllerOutputGrid").data("kendoGrid").dataSource.read();
        FormComponents.cancelUpdate();
        //}
    });

    $(document).on("click", "#btnSaveEventAction", function (e) {
        saveComponent(e, 'EventAction');

        $("#EventActionGrid").data("kendoGrid").dataSource.read();
        FormComponents.cancelUpdate();


    });

    $(document).on("click", "#btnSaveControllerGroup", function (e) {
        //saveComponent(e, 'ControllerGroup');
        saveControllerGroup(e);
        //$("#ControllerGroupGrid").data("kendoGrid").dataSource.read();
        //$("#SpecialGroupGrid").data("kendoGrid").dataSource.read();
        //FormComponents.cancelUpdate();
    });


    return {

        init: function () {
            FormComponents.handleCommChannelSwitch();
            loadDeviceInfo('Reader');
            DeviceOnlineControls.getFirmwareVersion();
        },
        initDevice: function (className) {
            $(className).slimscroll({
                height: '400px'
            });
        },
        editDevice: function (id, deviceType) {
            editDevice(id, deviceType);
        },
        saveDevice: function (deviceType) {
            saveDevice(deviceType);
        },
        addComponent: function (comp) {
            addComponent(comp);
        },
        editComponent: function (id, groupType, comp) {
            editComponent(id, groupType, comp);
        },
        deleteComponent: function (id, comp) {
            deleteComponent(id, comp);
        },
        handleOutputSelection: function () {
            handleActivateDropdown();
        }
    };


}();

var FormComponents = function () {

    var handleSwitches = function () {
        $('.chkSwitch').bootstrapSwitch();
    }

    var handleCommChannelSwitch = function () {
        $('.chkSwitch').bootstrapSwitch();
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('onColor', 'default');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('offColor', 'success');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('onText', 'OFF');
        $('#ControlDisplay_CommChannelIsIsolate').bootstrapSwitch('offText', 'ON');
    }

    var handleExtensionSwitch = function () {
        $('.chkSwitch').bootstrapSwitch();
        $('.exmSwitch').bootstrapSwitch('size', 'small');
        $('.exmSwitch').bootstrapSwitch('onColor', 'success');
    }

    var txtLostFocus = function (e) {
        var theName = $(e).attr('id');
        var theDesc = '#' + theName.replace('Name', 'Description');
        if ($(theDesc).val() == "") {
            $(theDesc).val($(e).val());
        }
    }

    var cancelUpdate = function () {
        $('#divRightDown').html('');
        $('#divRightDown').hide();
        $('#divDetailDown').show();
    }

    var initReaderForm = function () {

        $("select").on('focus', function () {
            // Store the current value on focus and on change
            previous = this.value;
        }).change(function () {
            // Do something with the previous value after the change
            alert(previous);

            // Make sure the previous value is updated
            previous = this.value;
        });

        var dropdownlist = $("#Reader_ReaderType").data("kendoDropDownList");
        dropdownlist.bind("select", function (e) {
            var dataItem = this.dataItem(e.item.index());
            if (dataItem.Value != "Card") {
                $.ajax({
                    url: 'DeviceReader/AFR8630',
                    data: { options: $('#afrOption').val() },
                    cache: false,
                    type: "POST",
                    dataType: "html",
                    success: function (data, textStatus, XMLHttpRequest) {
                        $('#readerDetails').html(data);
                    }
                });
            }
            else {
                $('#readerDetails').html('');
            }

        });

        var pinModelist = $("#Reader_PinMode").data("kendoDropDownList");
        pinModelist.bind("select", function (e) {
            var dataItem = this.dataItem(e.item.index());
            if (dataItem.Value == "Card Only") {
                $("#Reader_PinScheduleId").data("kendoDropDownList").readonly();
            }
            else {
                $("#Reader_PinScheduleId").data("kendoDropDownList").enable();
            }
        });


        FormComponents.handleSwitches();

        var pinMode = $("#Reader_PinMode").data("kendoDropDownList").value();
        if (pinMode == "Card Only") {
            $("#Reader_PinScheduleId").data("kendoDropDownList").readonly();
        }
        else {
            $("#Reader_PinScheduleId").data("kendoDropDownList").enable();
        }


    }

    var onLCOChangeReader = function (e) {
        var GroupDevices = $("#GroupDevices").data("kendoMultiSelect");
        GroupDevices.dataSource.read();
        GroupDevices.value("");
    }

    var txtCtrlLostFocus = function (e) {
        if ($('#ControlPanel_Description').val() == "") {
            $('#ControlPanel_Description').val($(e).val());
        }

        if ($('#CommChannel_Name').val() == "") {
            $('#CommChannel_Name').val($(e).val());
        }

        if ($('#CommChannel_Description').val() == "") {
            $('#CommChannel_Description').val($(e).val());
        }
    }

    function handleCombobox() {
        $(".select2").select2({
            placeholder: "Select...",
            allowClear: true
        });
    }

    function handleSpinners() {

        $('#controllerSpinner').spinner({ step: 1, min: 128, max: 191 });
    }

    function onGroupGridErrorEvent(args) {
        if (args.errors) {
            var grid = $("#ControllerGroupGrid").data("kendoGrid");
            grid.one("dataBinding", function (e) {
                e.preventDefault();   // cancel grid rebind if error occurs                             

                for (var error in args.errors) {
                    showMessage(grid.editable.element, error, args.errors[error].errors);
                }
            });
        }
    }

    return {
        init: function () {
        },
        initCommChannel: function () {
            handleSwitches();
            //bindPortType();
            //handlePortTypeSelection();
        },
        initReaderForm: function () {
            initReaderForm();
        },
        handleSwitches: function () {
            handleSwitches();
        },
        handleCommChannelSwitch: function () {
            handleCommChannelSwitch();
        },
        handleExtensionSwitch: function () {
            handleExtensionSwitch();
        },
        txtLostFocus: function () {
            txtLostFocus();
        },
        cancelUpdate: function () {
            cancelUpdate();
        },
        initControllerGroup: function () {
            handleSwitches();
            if ('#ControllerGroup_GroupId' > 50) {
                $("#ControllerGroup_GroupId").data("kendoNumericTextBox").readonly();
            }
        },
        getControllerIdReaderForm: function () {

            return { id: $("#Device_ControllerId").val() };
        },
        filterInterfaceInput: function () {
            return {
                deviceInterface: $("#Input_SecurityMode").val()
            };
        },
        filterInterfaceOutput: function () {
            return {
                deviceInterface: $("#Output_TriggerMethod").val()
            };
        },

        getUserId: function () {
            return {
                userId: $("#hUserId").val()
            };
        },
        getUserControllerExtType: function () {
            return {
                controllerId: $(".ControllerId").val(),
                userId: $("#hUserId").val(),
                extType: $("#ExtensionType").val()
            };
        },
        getControllerId: function () {
            return { id: $(".ControllerId").val() };
        },
        getControllerIdDeviceId: function () {
            return {
                id: $(".ControllerId").val(),
                readerNo: $("#ReaderNo").val()
            };
        },
        onLCOChangeReader: function (e) {
            onLCOChangeReader(e);
        },
        txtCtrlLostFocus: function (e) {
            txtCtrlLostFocus(e);
        },
        handleCombobox: function () {
            handleCombobox();
        },
        handleSpinners: function () {
            handleSpinners();
        },
        onGroupGridErrorEvent: function (args) {
            console.log("test");
            onGroupGridErrorEvent(args);
        }
    };

}();

//online control plus download
var DeviceOnlineControls = function () {

    var handleControllerVersion = function () {
        $.ajax({
            type: "GET",
            url: 'AccessControlPanel/GetFirmwareVersion',
            data: { 'ControllerId': $(".ControllerId").val() },
            dataType: "json",
            success: function (result) {
                $('#lblFirmwareVer').html("&nbsp;|&nbsp; v" + result.Version);
            },
            error: function (error) {
                alert(JSON.stringify(error));
            }
        });

    }

    //ajax calls for reader status
    var handleDeviceStatus = function (device) {

        var cid = $(".ControllerId").val();


        var prefix = "";
        var fclass = "";
        switch (device) {
            case "Reader":
                prefix = '#osr_';
                fclass = '.stat';
                break;
            case "Input":
                prefix = '#osi_';
                fclass = '.istat';
                break;
            case "Output":
                prefix = '#oso_';
                fclass = '.ostat';
            default:
        }

        $(fclass).html($('#ironman').val());

        $.ajax({
            type: "POST",
            url: $('#AccessControlPanelUrl').val() + "/ScanDeviceState",
            data: { 'ControllerId': cid, Device: device },
            success: function (result) {
                if (result == null || result == '')
                    $(fclass).html("<span><i class='fa fa-exclamation-circle'></i></span>");
                else {
                    $.each(result, function (index, r) {
                        $(prefix + r.DeviceZone).html(GetDeviceStateText(r.State, device));
                    });
                }
            },
            error: function (msg) {
                $(fclass).html("<span><i class='fa fa-minus-circle'></i></span>");
            }
        });
    }

    var OnlineControlCommand = function (id, zone, command, deviceType) {

        var prefix = "";
        var furl = "";
        switch (deviceType) {
            case "Reader":
                prefix = '#osr_';
                furl = 'DeviceReader/OnlineControl';
                break;
            case "Input":
                prefix = '#osi_';
                furl = 'DeviceInput/ArmDisarmInput';
                break;
            case "Output":
                prefix = '#oso_';
                furl = 'DeviceOutput/ActivateDisactivateOutput';
            default:

        }

        var currId = prefix + zone;
        var currStatus = $(currId).html();
        var ack = $.ajax({
            type: "POST",
            url: furl,
            data: { DeviceId: id, Command: command },
            datatype: "json",
            success: function (result) {
                if (result) {
                    $(currId).html(GetDeviceStateText(command, deviceType));

                    //only for readers
                    if (command == 'AccessGranted') {
                        $(currId + " i").pulsate({
                            color: "#bb3319",
                            repeat: 5
                        });
                        setTimeout(function () {
                            $(currId).html(currStatus);
                        }, 4500);
                    }
                }
                else {
                    $(currId).html("<span><i class='fa fa-exclamation-circle'></i></span>");
                    setTimeout(function () {
                        $(currId).html(currStatus);
                    }, 3000);
                }
            },
            error: function (msg) {
                $(currId).html("<span><i class='fa fa-minus-circle'></i></span>");
                setTimeout(function () {
                    $(currId).html(currStatus);
                }, 3000);
            }
        });
    }

    var GetDeviceStateText = function (command, devicetype) {
        var txt = "<i class='fa fa-exclamation'></i>";
        switch (devicetype) {
            case "Reader":
                {
                    console.log(command);
                    switch (command) {

                        case 'OnSecurity':
                        case '8':
                            txt = "<i class='fa fa-eye'></i><p>Arm</p>";
                            break;
                        case 'OffSecurity':
                        case '16':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm</p>";
                            break;
                        case 'AlwaysClose':
                        case '64':
                        case '40':
                            txt = "<i class='fa fa-lock'></i><p>Locked</p>";
                            break;
                        case 'AlwaysOpen':
                        case '32':
                            txt = "<i class='fa fa-unlock'></i><p>Unlocked</p>";
                            break;
                        case 'AccessGranted':
                            txt = "<i class='fa fa-key'></i><p>Access Granted</p>";
                            break;
                        default:
                            txt = txt;
                            break;
                    }
                }
                break;
            case "Input":
                {
                    switch (command) {
                        case 'Arm':
                            txt = "<i class='fa fa-eye'></i><p>Arm</p>";
                            break;
                        case '41':
                            txt = "<i class='fa fa-eye'></i><p>Arm Normal</p>";
                            break;
                        case '42':
                            txt = "<i class='fa fa-eye'></i><p>Arm Activate</p>";
                            break;
                        case '43':
                            txt = "<i class='fa fa-eye'></i><p>Arm Open Circut</p>";
                            break;
                        case '44':
                            txt = "<i class='fa fa-eye'></i><p>Arm Short Circut</p>";
                            break;
                        case 'Disarm':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm</p>";
                            break;
                        case '01':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm Normal</p>";
                            break;
                        case '02':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm Activate</p>";
                            break;
                        case '03':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm Open Circut</p>";
                            break;
                        case '04':
                            txt = "<i class='fa fa-eye-slash'></i><p>Disarm Short Circut</p>";
                            break;
                        default:
                            txt = txt;
                            break;
                    }
                }
                break;

            case "Output":
                {
                    switch (command) {
                        case 'Deactivate':
                        case '0':
                            txt = "<i class=' fa fa-star-o'></i><p>Deactivated</p>";
                            break;
                        case 'Activate':
                        case '1':
                            txt = "<i class=' fa fa-star'></i><p>Activated</p>";
                            break;
                        default:
                            txt = txt;
                            break;
                    }
                    break;
                }
        }

        return txt;
    }

    var DownloadDeviceConfiguration = function (deviceType) {

        var tasklist = [];
        tasklist[0] = DownloadModal.getDeviceDownloadType(deviceType);
        console.log(tasklist[0]);
        var sid = $("#signalRConnId").val();
        var cid = [];
        cid[0] = FormComponents.getControllerId().id;
        console.log(cid[0]);
        DownloadModal.runDownload(sid, tasklist, cid);
        console.log("downloadsent");
    }

    return {
        //main function to initiate the module
        init: function () {
        },
        getFirmwareVersion: function () {
            handleControllerVersion();
        },
        getDeviceStatus: function (deviceType) {
            handleDeviceStatus(deviceType);
        },
        downloadDeviceConfiguration: function (deviceType) {
            DownloadDeviceConfiguration(deviceType);
        },
        getDeviceStateText: function (command, devicetype) {
            GetDeviceStateText(command, devicetype);
        },
        onlineControlCommand: function (id, zone, command, deviceType) {
            OnlineControlCommand(id, zone, command, deviceType);
        }
    };
}();

var ManageConfiguration = function () {
    var handleSwitches = function () {
        $('.configSwitch').bootstrapSwitch('onText', 'Enable');
        $('.configSwitch').bootstrapSwitch('offText', 'Disable');
    }

    var handleSpinners = function () {
        $('.configurationSpinner').spinner();
    }

    var saveConfiguration = function () {
        var d = $('#frmConfiguration').serializeArray();
        console.log(d);
        $.ajax({
            type: "POST",
            url: $('#SaveConfigurationUrl').val(),
            data: $('#frmConfiguration').serializeArray(),
            success: function (data) {
            },
            error: function () {
                alert("error");
            }
        });
    }

    var checkedInput = function (e) {
        var checkedNodes = [],
                treeView = $("#inputTreeview").data("kendoTreeView"),
                message;

        var nodes = treeView.dataSource.view();
        for (var i = 0; i < nodes.length; i++) {
            if (nodes[i].checked) {
                checkedNodes.push(nodes[i].id);
            }
        }

        if (checkedNodes.length > 0) {
            message = checkedNodes.join(",");
        } else {
            message = "";
        }
        $("#Configuration_Inputs").val(message);
    }

    return {
        handleSwitches: function () {
            handleSwitches();
        },
        handleSpinners: function () {
            handleSpinners();
        },
        saveConfiguration: function () {
            saveConfiguration();
        },
        getConfigData: function () {
            return {
                id: $(".ControllerId").val(),
                config: $("#ControlDisplay_Configuration").val()
            };
        },
        onCheck: function (e) {
            checkedInput(e);
        },
        onEnableTimer: function () {
            if ($('#Configuration_EnableTimer').attr('checked')) {
                $("#divTimer").show();
            }
            else {
                $("#divTimer").hide();
            }
        }
    };
}();

