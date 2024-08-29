

var handleUserAccounts = function () {

    function changePassword(id) {
        $.ajax({
            type: "GET",
            url: $("#change-password-url").val(),
            data: { userId: id },
            success: function (data) {
                var changePasswordDialog = bootbox.dialog({
                    message: data,
                    title: "Change password",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () {
                                $.when(asyncPostForm()).done(
                                    function (status) {
                                        if (status == true) {
                                            changePasswordDialog.modal('hide');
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
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            }
        });
    }

    function asyncPostForm() {
        var result = new jQuery.Deferred();
        $.ajax({
            type: "POST",
            url: $("#change-password-url").val(),
            dataType: "json",
            data: $("#change_password_form").serialize(),
            success: function (data) {
                if (data.HasErrors == true) {
                    $("#change_password_error_message").text(data.ErrorMessage);
                    $('.alert-danger', $('#change_password_form')).show();
                    result.resolve(false);
                } else {
                    result.resolve(true);
                }
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
                $("#change_password_error_message").text("A javascript error occured.");
                $('.alert-danger', $('#change_password_form')).show();
                result.resolve(false);
            }
        });
        return result.promise();
    }


    function deleteUser(id) {
        bootbox.dialog({
            message: "This User will be permanently deleted and cannot be recovered!<br/>Are you sure?",
            title: "Deleting",
            buttons: {
                danger: {
                    label: "Delete",
                    className: "btn-danger",
                    callback: function () {
                        $.ajax({
                            type: "POST",
                            url: $("#delete-user-url").val() + '/' + id,
                            success: function () {
                                $("#listViewUser").data("kendoListView").dataSource.read();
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
    function addUser() {
        var listView = $("#listViewUser").data("kendoListView");
        listView.add();
    }


    function onEdit(e) {

        $('#role_selection_list').select2({
            placeholder: "Select a role..."
        });

        $('#securitylevel_selection_list').select2({
            placeholder: "Select...",
            allowClear: true
        })
            .on("change", function (data) {
                e.model.SecurityLevelIds = data.val.toString();
                e.model.SecurityLevelIdsArray = data.val;
                e.model.dirty = true;
            });
        
        var idleTimeSpinner = $('#spinner1').spinner({ value: 0, step: 5, min: 0, max: 9999 })
            .on("change", function () {
                var idleTime = $('#spinner1').spinner("value");                                
                e.model.IdleTimeLogout = idleTime;                
                e.model.dirty = true;
            });


        if (e.model.isNew()) {
            $('#divADUser').show();
        } else {
            $('#LoginId').attr('readonly', 'readonly');
            $("#password_group").hide();
            $("#confirm_password_group").hide();
            $('#divADUser').hide();
            idleTimeSpinner.spinner("value", $("#IdleTimeLogout").val());
            $("#securitylevel_selection_list").val(e.model.SecurityLevelIdsArray);
            $("#securitylevel_selection_list").select2({
                placeholder: "Select...",
                allowClear: true
            });
            e.model.dirty = true;
        }
    }

    return {
        init: function () {
            handleUserAccounts();
        },
        changePassword: function (id) {
            changePassword(id);
        },
        onListViewItemEdit: function (e) {
            onEdit(e);
        },
        deleteUser: function (id) {
            deleteUser(id);
        },
        addUser: function () {
            addUser();
        }

    };
}();

