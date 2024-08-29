//var btnActions = function () {

$(document).on("click", ".dltbtn", function (e) {
//$('.dltbtn').on('click', function (e) {
    e.preventDefault();
    //var csrf_token = $('#csrf_token').val();
    //var csrf_token = $('input[name="csrfmiddlewaretoken"]').val();
    var id = this.id;
    var url = $(this).data("url");
    //var table = $('#user_table').dataTable( { bRetrieve : true } );
    bootbox.dialog({
        title: "Delete",
        message: "Are you sure you want to delete this?",
        onEscape: true,
        buttons: {
            danger: {
                label: "Remove",
                className: "red",
                callback: function () {
                    $.ajax({
                        data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), id: id },
                        //data: { csrfmiddlewaretoken: csrf_token, id: id, },
                        type: 'POST',
                        url: url,
                        success: function (response) {
                            //window.location.reload(true)
                            $('.table').load(window.location + ' .table');
                            //$('.table').fnDraw();
                            table.fnDraw();
                        },
                        // TO-DO: Internal server error when project run in P900
                        error: function (response) {
                            $('.table').load(window.location + ' .table');
                            console.log("Server error!");
                        }
                    });
                }
            },
            main: {
                label: "Cancel",
                className: "btn-default",
            }
        }
    });
});

//$('.pwbtn').on('click', function (e) {
$('.modalbtn').on('click', function (e) {
    e.preventDefault();
    var url = $(this).data("url");
    //console.log(url);
    //$("#pwmodal").load(url, function () {
    $("#modal-form").load(url, function () {
        $(this).modal('show');
    });
    return false;
});

//$('.pw-form').live('submit', function () {
$('.form-content').live('submit', function () {
    $.ajax({
        type: $(this).attr('method'),
        url: this.action,
        data: $(this).serialize(),
        context: this,
        success: function (data, status, xhr) {
            //alert(this.url);
            //alert("password changed");
            //$('#modal-form').html(data);
            if (xhr.status == 204) {
                Metronic.alert({
                    container: "#error_msg", // alerts parent container(by default placed after the page breadcrumbs)
                    type: "danger",  // alert's type
                    message: " Password is incorrect!",  // alert's message
                    reset: ":checked", // close all previouse alerts first
                    closeInSeconds: 10, // auto close after defined seconds
                    icon: "warning" // put icon before the message
                });
            } else {
                $('#modal-form').modal('hide');
                console.log("Password is edited");
            }
        },
        // TO-DO: Internal server error when project run in P900
        error: function (xhr, ajaxOptions, thrownError) {
            $('#modal-form').modal('hide');
            console.log("Server error!");
            console.log(xhr.status);
            console.log(xhr.responseText);
            console.log(thrownError);
        }
    });
    return false;
});

$(document).on("click", ".del_modal", function (e) {
    e.preventDefault();
    url = $(this).data("url");
    //alert(url);
    $("#delete-form").load(url, function () {
        $(this).modal('show');

    });
    $('.del-content').live('submit', function () {
        //$('.del-content').attr('action', url)
        //alert(url);
        $.ajax({
            type: $(this).attr('method'),
            url: url,
            data: $(this).serialize(),
            context: this,
            success: function (response) {
                $('#delete-form').modal('hide');
                $('.table').load(window.location + ' .table');
            },
            // TO-DO: Internal server error when project run in P900
            error: function (data) {
                $('#delete-form').modal('hide');
                $('.table').load(window.location + ' .table');
                console.log("Server error!");
            }
        });
    });
});

$(document).on("click", ".del_uag", function (e) {
    e.preventDefault();
    url = $(this).data("url");
    index_url = '/cardholder/uag/'
    //alert(url);
    $("#delete-form").load(url, function () {
        $(this).modal('show');

    });
    $('.del-content').live('submit', function () {
        //$('.del-content').attr('action', url)
        //alert(url);
        $.ajax({
            type: $(this).attr('method'),
            url: url,
            data: $(this).serialize(),
            context: this,
            success: function (response) {
                $('#delete-form').modal('hide');
                //$('.table').load(window.location + ' .table');
                window.location.href = index_url;
            },
            // TO-DO: Internal server error when project run in P900
            error: function (data) {
                $('#delete-form').modal('hide');
                $('.table').load(window.location + ' .table');
                console.log("Server error!");
            }
        });
    });
});

function saveEventAction(devicetype, deviceno) {
    //alert($('.eventact-form').serialize() + "&devicetype=" + devicetype + "&deviceno=" + deviceno + $('form[name=formSetup]').serialize())
    $.ajax({
        type: $('.eventact-form').attr('method'),
        url: $('#eventact_url').val(),
        data: $('.eventact-form').serialize() + "&devicetype=" + devicetype + "&deviceno=" + deviceno + '&' + $('form[name=formSetup]').serialize(),
        success: function (data, status, xhr) {
            if (xhr.status == 204) {
                Metronic.alert({
                    type: "success",  // alert's type
                    message: " Event action is saved successfully!",  // alert's message
                    reset: ":checked", // close all previouse alerts first
                    closeInSeconds: 5, // auto close after defined seconds
                    icon: "check" // put icon before the message
                });
            } else {
                Metronic.alert({
                    type: "danger",  // alert's type
                    message: " Failed to save!",  // alert's message
                    reset: ":checked", // close all previouse alerts first
                    closeInSeconds: 5, // auto close after defined seconds
                    icon: "warning" // put icon before the message
                });
            }
        },
        // TO-DO: Internal server error when project run in P900
        error: function (xhr, ajaxOptions, thrownError) {
        }
    });
}