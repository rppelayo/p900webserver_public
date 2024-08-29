var CameraTrigger = function () {

    var init = function () {
        $("#camera-selection-dropdown").prepend("<option value='' selected='selected'></option>");

        $('.select2').select2({
            placeholder: "Select..."
        });

        $("#action-selection-dropdown").on("change", function (data) {
            $("#selected-action-values").val(data.val.toString());
        });


        initDeviceDropdown();
        initEventDropdown();

        $('#devicetype-selection-dropdown').on("change", function (data) {
            getDevices(data.val.toString());
            getEventTypes(data.val.toString());
        });

        $('#add-trigger-button').click(function () {

            var selectedDeviceType = $("#devicetype-selection-dropdown").val();
            var selectedDeviceId = $("#controller-selection-dropdown").val();
            var selectedEvent = $("#eventtype-selection-dropdown").val();
            var selectedCamera = $("#camera-selection-dropdown").val();
            var selectedActions = $("#selected-action-values").val();

            $.ajax({
                type: "POST",
                url: $("#add-trigger-url").val(),
                data: { deviceType: selectedDeviceType, deviceId: selectedDeviceId, eventSourceCode: selectedEvent, cameraId: selectedCamera, actions: selectedActions },
                dataType: "json",
                success: function (data) {
                    if (data.IsSuccess) {
                        $('.alert-danger', $('#triggers-form')).hide();
                        var grid = $("#grid").data("kendoGrid");
                        grid.dataSource.read();
                    } else {
                        $("#trigger-form-error-message").text(data.ErrorMessage);
                        $('.alert-danger', $('#triggers-form')).show();
                    }
                },
                error: function (XMLHttpRequest, textStatus, errorThrown) {
                    console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
                }
            });
        });
    }

    function addTrigger() {
        var listView = $("#CameraTriggerList").data("kendoListView");
        listView.add();
    }

    var initDeviceDropdown = function () {

        $("#controller-selection-dropdown").prepend("<option value='' selected='selected'></option>");

        $('#controller-selection-dropdown').select2({
            placeholder: "Select..."
        });
    }

    var initEventDropdown = function () {

        $("#eventtype-selection-dropdown").prepend("<option value='' selected='selected'></option>");
        $('#eventtype-selection-dropdown').select2({
            placeholder: "Select..."
        });

    }

    var getDevices = function (type) {

        $('#controller-selection-dropdown').html('');
        if (type == "") { type = 2; }
        $.ajax({
            type: "GET",
            url: $("#render-device-dropdown-url").val(),
            data: { deviceType: parseInt(type) },
            success: function (data) {
                $('#device-dropdown-selection-placeholder').html(data);
                initDeviceDropdown();
            }
        });
    }

    var getEventTypes = function (type) {
        $('#eventtype-selection-dropdown').html('');
        if (type == "") { type = 0; }

        $.ajax({
            type: "GET",
            url: $("#render-eventtype-dropdown-url").val(),
            data: { deviceType: parseInt(type) },
            success: function (data) {
                $('#eventtype-dropdown-selection-placeholder').html(data);
                initEventDropdown();
            }
        });
    }

    var showDevices = function (type) {
        if (type == "") { type = 0; }
        var deviceCbo = type == 0 ? "#ControllerId" : "#DeviceId" + type;
        $(".device").removeClass('show').addClass('hide');
        $(deviceCbo).toggleClass('hide show');
    }

    var showEventTypes = function (type) {
        if (type == "") { type = 0; }
        var eventTypeCbo = "#EventCode" + type;
        $(".eventType").removeClass('show').addClass('hide');
        $(eventTypeCbo).toggleClass('hide show');
    }

    function onTriggerEdit(e) {

        $('.select2').select2({
            placeholder: "Select...",
            allowClear: true
        });

        $("#DeviceType").change(function () {
            var data = $(this).val();
            showDevices(data);
            showEventTypes(data);
        }).change();

        $("#Action").change(function () {
            var data = $(this).val();
            if (data == 2) {
                $("#divVideoPopup").toggleClass('hide show');
                // videoPopup();
            }
            else {
                $("#divVideoPopup").toggleClass('show hide');
            }
        }).change();

        //$('.device').on("change", function (data) {
        //    $("#DeviceId").val(data.val.toString());
        //});

        //$('.eventType').on("change", function (data) {
        //    $("#SourceCode").val(data.val.toString());
        //});
    }

    function videoPopup(id, e) {
        $(".templateEditDiv").html('').removeClass('show').addClass('hide');

        if (e == 2) {
            var divVP = "#editTemp" + id;

            $.ajax({
                type: "GET",
                url: $('#video-popup-url').val(),
                success: function (data) {
                    $(divVP).html(data).toggleClass('hide show');
                    $("#TriggerId").val(id);
                    $("#ModuleGrid").data("kendoGrid").dataSource.read();
                }
            });
        }
    }

    return {
        init: function () {
            init();
        },
        onTriggerEdit: function (e) {
            onTriggerEdit(e);
        },
        addTrigger: function () {
            addTrigger();
        },
        onVideoPopup: function (id, e) {
            videoPopup(id, e);
        },
        onCancelView: function () {
            $(".templateEditDiv").removeClass('show').addClass('hide');
        }
    };
}();


function configCameraTrigger(source, cameraId) {

    $.ajax({
        type: "GET",
        url: $("#camera-trigger-config-url").val(),
        data: { eventSource: source, cameraId: cameraId },
        success: function (data) {
            var triggerDialog = bootbox.dialog({
                message: data,
                title: "Configure Trigger",
                buttons: {
                    success: {
                        label: "OK",
                        className: "btn-success",
                        callback: function () {

                            $.when(asyncPostForm()).done(
                                function (status) {
                                    if (status == true) {
                                        triggerDialog.modal('hide');
                                    }
                                }
                            );

                            return false;
                        }
                    },
                    main: {
                        label: "Cancel",
                        className: "btn-default"
                    }
                }
            });
        }
    });
}

function asyncPostForm() {
    var result = new jQuery.Deferred();
    $.ajax({
        type: "POST",
        url: $("#camera-trigger-config-url").val(),
        dataType: "json",
        data: $("#trigger-configuration-form").serialize(),
        success: function (data) {
            if (data.HasErrors == true) {
                $("#trigger-error-message").text(data.ErrorMessage);
                $('.alert-danger', $('#trigger-configuration-form')).show();
                result.resolve(false);
            } else {
                result.resolve(true);
            }
        },
        error: function (XMLHttpRequest, textStatus, errorThrown) {
            console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            $("#trigger-error-message").text("A javascript error occured.");
            $('.alert-danger', $('#trigger-configuration-form')).show();
            result.resolve(false);
        }
    });

    return result.promise();
}

function onChange(e) {
    var td = this.select();
    var row = td.closest("tr");
    var item = this.dataItem(row);
    //check if the selected cell is in a locked column
    if (this.lockedHeader.find(td).length) {
        return;
    } else {
        //add the number of locked columns
        var field = this.columns[td.index() + 1].field;
        //console.log(field);
        //var title = this.columns[td.index() + 1].title;
    }
    //console.log(field);
    //console.log(item);
    //item.set(field, "A");
    //dataItem.set("CameraOrGroupName", data.CameraOrGroupName);
    configCameraTrigger(field, item['Id']);
}

function onDataBound(arg) {
    filterColumn('Card');
}

function showAllColumns() {
    var grid = $("#Grid").data("kendoGrid");
    var columns = grid.columns;
    for (var i = 1; i < columns.length; ++i) {
        if (columns[i].hidden) {
            grid.showColumn(i);
        }
    }
}

function filterColumn(device) {
    showAllColumns();
    var grid = $("#Grid").data("kendoGrid");
    var columns = grid.columns;
    for (var i = 1; i < columns.length; ++i) {
        if (columns[i].field.toLowerCase().indexOf(device.toLowerCase()) == -1) {
            grid.hideColumn(columns[i].field);
        }
    }
    $("#filterOption").text(device);
}
