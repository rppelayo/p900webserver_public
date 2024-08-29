

function Level10Pulsate(id) {
    $('#ranklink_' + id).pulsate({
        color: "#ff0000"
    });
}

function GetIcon(color, bcolor, icon) {
    return "<div class='catIcon' style='color:" + color + "; background-color:" + bcolor + "' ><i class=\'fa " + icon + " \'></i></div>";
}

function GetAlertRow(impLevel, icon, eventDate, deviceLink, controllerId, deviceId, eventId, eventMessage, action, systemAlarm, status) {

    var graLevel = "gra" + impLevel;

    var tr = '<tr data-eventid=event_\"' + eventId + '\"><td><span class="level">' + impLevel + '</span><span class="dtls">' + controllerId + '|' + deviceId + '|' + eventMessage + '|' + eventId + '</span>' +
        '<a href="#" title=\"' + impLevel + '\"><div id=\"ranklink_' + eventId + '\" class="rankbox">' + eventId + '</div></a></div></td>' +
        '<td>' + icon + '</td><td>' + eventDate.format('DD/MM/YYYY HH:mm:ss') + '</td><td>' + deviceLink + '</td>' +
        '<td>' + eventMessage +
        '<div id=\"status_' + eventId + '\">' + status + '</div></td><td onmouseover=\"ShowButton(' + controllerId + ',' + deviceId + ',' + eventId + ',\'' + action + '\',' + systemAlarm + ')" onmouseout="HideButton(' + eventId + ')"><div class="btn-group pull-right" id=\"moreBtn_' + eventId + '\"></div></td></tr>';    
    return tr;
}

function showBar(lvl, eid) {


    var bars = "<div class='rankbar' value='5'></div>" +
    "<div class='rankbar' value='4'></div>" +
    "<div class='rankbar' value='3'></div>" +
    "<div class='rankbar' value='2'></div>" +
    "<div class='rankbar' value='1'></div>";

    $('#ranklink_' + eid).html(bars);
    $('#ranklink_' + eid + ' .rankbar').addClass('r' + eid);
    showLevel(lvl, eid);
}


function showLevel(lvl, eid) {

    $('.r' + eid).each(function (index) {
        var id = parseInt($(this).attr('value'));
        var lvl2 = lvl / 2;

        if (lvl2 >= id)
            $(this).css('opacity', 1);

        if (lvl2 == id - 0.5)
            $(this).css('opacity', 0.4);
    });

}

function GetRowIndex(level) {

    var index = 0;

    var tblid = $(this).closest('table').attr('id'); // table row ID 

    $('#' + tblid + ' tr .level').each(function () {
        var lvl = $(this).html();

        if (lvl > level) {
            index = $(this).closest('tr').index();
        }

        if (lvl == level) {
            index = $(this).closest('tr').index() - 1;
            return false;
        }

        if (lvl < level)
            return;

    });

    return index;
}



function DeleteAlertRow(controllerId, deviceId, eventMessage) {    
    $('#alertTable tbody tr .dtls').each(function () {
        
        var dtls = $(this).html().split("|");        
        if (dtls[0] == controllerId && dtls[1] == deviceId && dtls[2] == eventMessage)
            $(this).closest('tr').remove();
    });
}

function ShowButton(cid, did, eid, action, systemalarm) {

    var alarm = '';
    var btn = '';
    var actionBtn = "<a href='javascript:;' onclick='AcknowledgeUserAlert(" + eid + ")' class='btn default btn-xs green'><i class='fa fa-check'></i>  Acknowledge</a>";

    if ($('#moreBtn_' + eid).html() == "") {

        if (systemalarm) {
            alarm = "<li><a href='#' class='btn default btn-xs grey'><i class='fa fa-lemon-o'></i>&nbsp;System Alarm</a></li>";

            switch (action) {
                case "Reset":
                    actionBtn = "<a href='javascript:;' onclick='Resetalert(" + cid + "," + did + "," + eid + ")' class='btn default btn-xs blue'><i class='fa fa-power-off'></i>  Reset</a>";
                    break;

                case "WaitingforRestoration":
                    actionBtn = "<a href='#' class='btn default btn-xs yellow' > Waiting for restoration </a>";
                    break;

                case "Acknowledge":
                    actionBtn = "<a href='javascript:;' onclick='Acknowledgealert(" + cid + "," + did + "," + eid + ")' class='btn default btn-xs green'><i class='fa fa-check'></i>  Acknowledge</a>";
                    break;
            }
        }


        btn = '<a href="\#" class="btn default btn-xs blue dropdown-toggle" data-toggle="dropdown">More &nbsp; <i class="fa fa-angle-down"></i></a>' +
        '<ul class="dropdown-menu">' +
            '<li id=\"action_' + eid + '\">' + actionBtn + '</li>' +
            '<li><a href="javascript:;" class="btn-xs" onclick="" id="\guidance_' + eid + '\" ><i class="fa fa-info"></i>Guidance</a></li>' +
            '<li><a href="javascript:;" class="btn-xs" onclick="" id="\fp_' + eid + '\" ><i class="fa fa-map-marker"></i>Floor Plan</a></li>' +
            '</ul>';


        $('#moreBtn_' + eid).html(btn);
    }


    $('#moreBtn_' + eid).show();

}



function HideButton(id) {

    $('#moreBtn_' + id).hide();
}



function PostUserAcknowledgement(eventid) {

    $('#status_' + eventid).closest("tr").remove();
}


function PostAcknowledgement(controllerid, deviceid, eventid) {

    var currStatus = $('#status_' + eventid).html();

    if (currStatus.indexOf("Restored") >= 0) {
        $('#status_' + eventid).html("<div class='label label-info'>Restored</div><div class='label label-success'>Ack</div>");
        $('#action_' + eventid).html("<a href='javascript:;' onclick='Resetalert(" + controllerid + "," + deviceid + "," + eventid + ")' class='btn default btn-xs blue'><i class='icon-off'></i>  Reset</a>");
    }
    else {
        $('#status_' + eventid).html("<div class='cont-col1'><div class='label label-success'>Ack</div></div>");
        $('#action_' + eventid).html("<div class='label label-warning' >Waiting for restoration</div>");
    }

}

function OnlineControl(command, url, type) {


    var device = $("#DeviceId").val();
    var currStatus = $("#deviceStatus").html();
    var ack = $.ajax({
        type: "POST",
        url: url,
        data: { DeviceId: device, Command: command },
        datatype: "json",
        success: function (result) {
            switch (type) {
                case "Reader":
                    if (result == null || result == '') {
                        $('#deviceStatus').html("<span><i style='font-size:16pt' class='fa fa-exclamation-circle'></i>&nbsp;&nbsp;&nbsp;</span>");
                        setTimeout(function () {
                            $('#deviceStatus').html(currStatus);
                        }, 3000);
                    }
                    else {
                        $("#deviceStatus").html(GetDeviceStateText(command, 'Reader'));
                        if (command == 'AccessGranted') {
                            $("#deviceStatus").pulsate({
                                color: "#bb3319",
                                repeat: 5
                            });
                            setTimeout(function () {
                                $("#deviceStatus").html(currStatus);
                            }, 4500);
                        }
                    }
                    break;
                case "Input":
                    if (result == null || result == '') {
                        $('#deviceStatus').html("<span><i style='font-size:16pt' class='fa fa-exclamation-circle'></i>&nbsp;&nbsp;&nbsp;</span>");
                        setTimeout(function () {
                            $('#deviceStatus').html(currStatus);
                        }, 3000);
                    }
                    else {
                        $("#deviceStatus").html(GetDeviceStateText(command, 'Input'));
                    }
                    break;
                case "Output":
                    if (result == null || result == '') {
                        $('#deviceStatus').html("<span><i style='font-size:16pt' class='fa fa-exclamation-circle'></i>&nbsp;&nbsp;&nbsp;</span>");
                        setTimeout(function () {
                            $('#deviceStatus').html(currStatus);
                        }, 3000);
                    }
                    else {
                        $("#deviceStatus").html(GetDeviceStateText(command, 'Output'));
                    }
                    break;
            }


        },
        error: function (xhr, status, errorThrown) {
            $("#deviceStatus").html("<span><i style='font-size:16pt' class='fa fa-minus-circle'></i>&nbsp;&nbsp;&nbsp;</span>");
            setTimeout(function () {
                $('#deviceStatus').html(currStatus);
            }, 3000);
            console.error(xhr.status + " " + xhr.responseText);
        }
    });
}


function PostReset(controllerid, deviceid, eventid) {

    $('#status_' + eventid).closest("tr").remove();

    if (document.URL.indexOf("Monitoring/FloorPlans/Monitor") != -1) {
        FloorplanMonitoring.resetNode(controllerid, deviceid);
    }

}



function GetDeviceStateText(command, devicetype) {


    var txt = "<i class='fa fa-exclamation-circle'></i>&nbsp;&nbsp;&nbsp;";
    switch (devicetype) {
        case "Reader":
            switch (command) {

                case 'OnSecurity':
                case '8':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;Arm";
                    //txt = "Arm";
                    break;
                case 'OffSecurity':
                case '16':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm";
                    //txt = "Disarm";
                    break;
                case 'AlwaysClose':
                case '64':
                    txt = "<i style='font-size:16pt' class='fa fa-lock'></i>&nbsp;&nbsp;&nbsp;Locked";
                    //txt = "Locked";
                    break;
                case 'AlwaysOpen':
                case '32':
                    txt = "<i style='font-size:16pt' class='fa fa-unlock'></i>&nbsp;&nbsp;&nbsp;Unlocked";
                    //txt = "Unlocked";
                    break;
                case 'AccessGranted':
                    txt = "<i style='font-size:16pt' class='fa fa-key'></i>&nbsp;&nbsp;&nbsp;Access Granted";
                    break;

            }

            break;
        case "Input":

            switch (command) {
                case 'Arm':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;Arm";
                    break;
                case '41':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;Arm Normal";
                    break;
                case '42':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;</i>Arm Activate";
                    break;
                case '43':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;Arm Open Circut";
                    break;
                case '44':
                    txt = "<i style='font-size:16pt' class='fa fa-eye'></i>&nbsp;&nbsp;&nbsp;Arm Short Circut";
                    break;
                case 'Disarm':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm";
                    break;
                case '01':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm Normal";
                    break;
                case '02':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm Activate";
                    break;
                case '03':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm Open Circut";
                    break;
                case '04':
                    txt = "<i style='font-size:16pt' class='fa fa-eye-slash'></i>&nbsp;&nbsp;&nbsp;Disarm Short Circut";
                    break;

            }

            break;

        case "Output":

            switch (command) {
                case 'Deactivate':
                case '0':
                    txt = "<i font-size:16pt' class=' fa fa-star-o'></i>&nbsp;&nbsp;&nbsp;Deactivated";
                    break;
                case 'Activate':
                case '1':
                    txt = "<i font-size:16pt' class=' fa fa-star'></i>&nbsp;&nbsp;&nbsp;Activated";
                    break;

            }
            break;
    }

    return txt;
}

function DeleteLastRow(counter) {
    if (counter > 100) {
        $('#eventTable tr:last').remove();
    }
    else
        counter = counter + 1;

    return counter;

}

function GetDeviceDetails(eventSource, controllerid, controller, deviceid, device) {

    var devicedtls = "<div><a data-toggle='modal' href='javascript:;' onclick=\"FindDeviceHistory(" + controllerid + ",0)\"><i class='icon-random'></i>" + controller + "</a></div>";

    switch (eventSource) {
        case "Card":
        case "Reader":
        case 1:
            devicedtls += "<div><a href='javascript:;' onclick=\"FindDeviceHistory(0," + deviceid + ")\"><i class=' icon-hdd'></i>" + device + "</a></div>";
            break;
        case "Input":
        case 2:
            devicedtls += "<div><a href='javascript:;' onclick=\"FindDeviceHistory(0," + deviceid + ")\"><i class='icon-signin'></i>" + device + "</a></div>";
            break;
        case "Output":
        case 3:
            devicedtls += "<div><a href='javascript:;' onclick=\"FindDeviceHistory(0," + deviceid + ")\"><i class='icon-signout'></i>" + device + "</a></div>";
            break;
        default:
            break;
    }

    return devicedtls;
}


function GetCardholderDetails(id, cardholderno, cardholdername, csn, photo) {
    var carddtls;
    if (cardholderno != "") {

        carddtls = "<div><i class='icon-user'></i>&nbsp;<a href='javascript:;' onclick=\"FindCardHistory('" + csn + "','" + cardholderno + "')\">" + cardholderno + "</a>&nbsp;" + cardholdername + "</div>" +
                    "<div><i class='icon-credit-card cardHistory'></i>&nbsp;" + csn + "</div>";
    }
    else {
        carddtls = "<div><a href='javascript:;' onclick=\"FindCardHistory('" + csn + "','0')\"><i class='icon-credit-card cardHistory'></i>&nbsp;&nbsp;" + csn + "</div>";
    }

    $("#photo-thumbs").append("<a class='thumbClass' href='javascript:;' id='photo_" + id + "' onclick=\"FindCardHistory('" + csn + "','" + cardholderno + "')\">" +
       "<img data-bind='attr: { src: image_url }' src='" + photo + "'></a>");

    $("#profilePic").html("<div><h2>" + cardholdername + "</h2></div><div><h2>" + cardholderno + "</h2></div>" +
   "<div><img data-bind='attr: { src: image_url }' src='" + photo + "'></div>");


    return carddtls;
}

function AcknowledgeUserAlert(eventid) {

    var ack = $.ajax({
        type: "POST",
        url: $("#acknowledge_user_alert_url").val(),
        data: { EventId: eventid },
        datatype: "json",
        success: function (result) {
            if (result) {
                PostUserAcknowledgement(eventid);
            }
        }
    });
}

function Acknowledgealert(controllerid, deviceid, eventid) {

    var sR = $("#signalRConnId").val();
    console.info("sr:" + sR + " |controller:" + controllerid + " |device:" + deviceid + " |eventid:" + eventid);
    var rslt = false;
    var ack = $.ajax({
        type: "POST",
        url: $("#acknowledge_alert_url").val(),
        data: { ControllerId: controllerid, DeviceId: deviceid, EventId: eventid, signalRConnId: sR },
        datatype: "json",
        success: function (result) {
            if (result) {
                PostAcknowledgement(controllerid, deviceid, eventid);
            }
        }
    });
}

function Resetalert(controllerid, deviceid, eventid) {

    var sR = $("#signalRConnId").val();
    var rslt = false;
    var ack = $.ajax({
        type: "POST",
        url: $("#reset_alert_url").val(),
        data: { ControllerId: controllerid, DeviceId: deviceid, EventId: eventid, signalRConnId: sR },
        datatype: "json",
        success: function (result) {
            if (result) {
                PostReset(controllerid, deviceid, eventid);
            }
        }
    });
}

$(document).on('mouseenter', '[data-toggle="tooltip"]', function () {
    $(this).tooltip('show');
});

$(document).on('mouseleave', '[data-toggle="tooltip"]', function () {
    $(this).tooltip('hide');
});



var handleAlert = function () {
    $(document).ready(function () {
        $(document).on('click', '#deviceAssociations button', function () {
            var tr = $(this).parent();
            var currentStatus = $(this).parent().data("status");
            var type = $(this).parent().data("devicetype");
            var deviceId = $(this).parent().data("deviceid");
            var url = handleDeviceCommand.getActivateDisactivateOutputUrl();
            console.log("current status: " + currentStatus);
            var command = "";
            if (currentStatus == "0") {
                command = "Activate";
            } else {
                command = "Deactivate";
            }

            $.ajax({
                type: "POST",
                url: url,
                data: { DeviceId: deviceId, Command: command },
                datatype: "json",
                success: function (result) {
                    console.log("result " + result);
                    if (result == null || result == '') {
                        tr.html(handleDeviceCommand.getFailedOutputIcon());
                        if (currentStatus == "0") {
                            setTimeout(function () {
                                tr.html(handleDeviceCommand.getDeactivatedOutputIcon());
                            }, 2000);
                        } else {
                            setTimeout(function () {
                                tr.html(handleDeviceCommand.getActivatedOutputIcon());
                            }, 2000);
                        }
                    } else {
                        if (currentStatus == "0") {
                            tr.html(handleDeviceCommand.getActivatedOutputIcon());
                            tr.data("status", "1");
                        } else {
                            tr.html(handleDeviceCommand.getDeactivatedOutputIcon());
                            tr.data("status", "0");
                        }
                    }

                },
                error: function (xhr, status, errorThrown) {
                    console.error(xhr.status + " " + xhr.responseText);
                }
            });


        });
    });
    return {

        init: function () {
            
        }
   
    };
}();

var handleDeviceCommand = function () {

    return {

        getActivateDisactivateOutputUrl: function () {
            return $("#ActivateDisactivateOutputUrl").val();
        },
        getActivatedOutputIcon: function () {
            return "<button class='btn btn-xs blue'><i class='fa fa-bell'></i> Activated</button>";
        },
        getDeactivatedOutputIcon: function () {
            return "<button class='btn btn-xs default'><i class='fa fa-bell-o'></i> Deactivated</button>";
        },
        getFailedOutputIcon: function () {
            return "<button class='btn btn-xs red'><i class='fa fa-exclamation-circle'></i> Failed</button>";
        },
        getLoadingOutputIcon: function () {
            return "<button class='btn btn-xs default'><i class='fa fa-barcode'></i> Loading</button>";
        }
    };
}();