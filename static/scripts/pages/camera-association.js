function displayVideoSurveillanceSettings() {
    $.ajax({
        type: "GET",
        url: $("#video-surveillance-config-url").val(),       
        success: function (data) {
            var triggerDialog = bootbox.dialog({
                message: data,
                title: "Associate Camera",
                buttons: {
                    success: {
                        label: "OK",
                        className: "btn-success",
                        callback: function () {

                            $.when(asyncPostVideoSurveillanceForm()).done(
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

function asyncPostVideoSurveillanceForm() {
        
    var result = new jQuery.Deferred();
    $.ajax({
        type: "POST",
        url: $("#video-surveillance-config-url").val(),
        dataType: "json",
        data: $("#video-surveillance-settings-form").serialize(),
        success: function (data) {
            if (data.HasErrors == true) {
                $("#settings-error-message").text(data.ErrorMessage);
                $('.alert-danger', $('#video-surveillance-settings-form')).show();
                result.resolve(false);
            } else {
                
                result.resolve(true);
            }
        },
        error: function (XMLHttpRequest, textStatus, errorThrown) {
            console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            $("#settings-error-message").text("A javascript error occured.");
            $('.alert-danger', $('#video-surveillance-settings-form')).show();
            result.resolve(false);
        }
    });

    return result.promise();
}

function asyncPostForm(dataItem) {    
    $("#DeviceId").val(dataItem.Id);
    var result = new jQuery.Deferred();
    $.ajax({
        type: "POST",
        url: $("#camera-association-config-url").val(),
        dataType: "json",
        data: $("#camera-association-form").serialize(),
        success: function (data) {
            if (data.HasErrors == true) {
                $("#association-error-message").text(data.ErrorMessage);
                $('.alert-danger', $('#camera-association-form')).show();
                result.resolve(false);
            } else {
                dataItem.set("CameraOrGroupName", data.CameraOrGroupName);
                result.resolve(true);
            }
        },
        error: function (XMLHttpRequest, textStatus, errorThrown) {
            console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            $("#association-error-message").text("A javascript error occured.");
            $('.alert-danger', $('#camera-association-form')).show();
            result.resolve(false);
        }
    });

    return result.promise();
}

function getDeviceTypeSelection() {
    var selection = $('#device-type-selection').val();
    return { deviceSelection: selection };
}


function getDevices(type) {
    $('#device-type-selection').val(type);
    var grid = $('#grid').data("kendoGrid");
    grid.dataSource.read();
}