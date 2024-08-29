var LiveEvent = function () {
    //==================================================== shared =======================================================================

    function GetDeviceRow(eventSource, controllerid, controller, deviceid, device) {

        var devicedtls = "<div><a data-toggle='modal' href='javascript:;' onclick=\"LiveEvent.findDeviceHistory(" + controllerid + ",0)\"><i class='fa fa-random'></i>&nbsp;" + controller + "</a></div>";

        switch (eventSource) {
            case "Card":
            case "Reader":
            case 1:
                devicedtls += "<div><a href='javascript:;' onclick=\"LiveEvent.findDeviceHistory(0," + deviceid + ")\"><i class=' fa-hdd'></i>&nbsp;" + device + "</a></div>";
                break;
            case "Input":
            case 2:
                devicedtls += "<div><a href='javascript:;' onclick=\"LiveEvent.findDeviceHistory(0," + deviceid + ")\"><i class='fa-signin'></i>&nbsp;" + device + "</a></div>";
                break;
            case "Output":
            case 3:
                devicedtls += "<div><a href='javascript:;' onclick=\"LiveEvent.findDeviceHistory(0," + deviceid + ")\"><i class='fa-signout'></i>&nbsp;" + device + "</a></div>";
                break;
            default:
                break;
        }

        return devicedtls;
    }

    function GetCardholderRow(id, cardholderno, cardholdername, csn, photo) {
        var carddtls;
        console.log(cardholderno);
        if (cardholderno != "" && cardholderno != null) {

            carddtls = "<div class='row'>" +
                            "<div class='col-md-2'>" +
                                "<a class='fancybox-button' href='data:image/png;base64," + photo + "' title='" + cardholderno + "' data-rel='fancybox-button'>" +
                                "<span class='photo'><img src='data:image/png;base64," + photo + "' alt='' width='50' height='50'></span></a>" +
                            "</div>" +
                            "<div class='col-md-10'>" +
                                "<div><a href='javascript:;' onclick=\"LiveEvent.FindCardHistory('" + csn + "','" + cardholderno + "')\">" + cardholderno + "</a>&nbsp;" + cardholdername + "</div>" +
                                "<div><i class='icon-credit-card cardHistory'></i>&nbsp;" + csn + "</div>" +
                            "</div>" +
                        "</div>"
        }
        else {

            btn = '<div class="btn-group"><a href="#" class="btn default btn-xs blue dropdown-toggle" data-toggle="dropdown">Save Card &nbsp; <i class="fa fa-angle-down"></i></a>' +
       '<ul class="dropdown-menu">' +
       '<li><a href="javascript:;" class="btn-xs newcardholder" id=nc_' + csn + '><i class="fa fa-plus"></i>&nbsp; Create new cardholder &nbsp;&nbsp;</a></li>' +
       '<li><a href="javascript:;" class="btn-xs attachcard" id=ac_' + csn + '><i class="fa fa-tags"></i>&nbsp; Add to existing cardholder &nbsp;&nbsp;</a></li>' +
       '</ul></div>';

            carddtls = "<div><i class='icon-user'></i>&nbsp;" + btn + "</div>" +
                "<div><a href='javascript:;' onclick=\"LiveEvent.FindCardHistory('" + csn + "','0')\"><i class='icon-credit-card cardHistory'></i>&nbsp;&nbsp;" + csn + "</div>";
        }

        //if (id != 0) {
        //    $("#photo-thumbs").append("<a class='thumbClass' href='javascript:;' id='photo_" + id + "' onclick=\"LiveEvent.findCardHistory('" + csn + "','" + cardholderno + "')\">" +
        //       "<img data-bind='attr: { src: image_url }' src='data:image/png;base64," + photo + "'></a>");

        //    $("#profilePic").html("<div><h2>" + cardholdername + "</h2></div><div><h2>" + cardholderno + "</h2></div>" +
        //   "<div><img data-bind='attr: { src: image_url }' src='data:image/png;base64," + photo + "'></div>");
        //}

        return carddtls;
    }

    $(".newcardholder").live('click', function () {

        var ids = $(this).attr('id').toString().replace('nc_', '');

        $.ajax({
            url: $('#add-cardholder-url').val(),
            dataType: 'html',
            data: {
                csn: ids
            },
            success: function (data) {

                $('#cardholderModal .modal-content').html(data);
                $('#cardholderModal').modal('show');
            },
            error: function (msg) { alert(msg.error); }
        });

        // PreloadEventGrid();

    });

    $(".attachcard").live('click', function () {

        var ids = $(this).attr('id').toString().replace('ac_', '');

        $.ajax({
            url: $('#cardholder-search-url').val(),
            dataType: 'html',
            data: {
                csn: ids
            },
            success: function (data) {
                $('#cardholderModal .modal-content').html(data);
                $('#cardholderModal').modal('show');
                cardholderSearchModal.init();
            },
            error: function (msg) { alert(msg.error); }
        });



        // PreloadEventGrid();

    });

    function FindDeviceHistory(controllerid, deviceid) {

        $.ajax({
            url: $('#device-history-url').val(),
            dataType: 'html',
            data: {
                ControllerId: controllerid,
                DeviceId: deviceid,
                View: ""
            },
            success: function (data) {
                $('#extraModal').html(data);
                $('#extraModal').modal('show');
            },
            error: function (msg) { alert(msg.error); }
        });
    }

    function FindCardHistory(cardid, cardholderno) {
        alert(cardid);
        $.ajax({
            url: $('#cardholder-history-url').val(),
            dataType: 'html',
            data: {
                CardId: cardid,
                CardholderNo: cardholderno,
                View: ""
            },
            success: function (data) {
                $('#extraModal').html(data);
                $('#extraModal').modal('show');
            },
            error: function (msg) { alert(msg.error); }
        });
    }

    function GetIcon(color, bcolor, icon) {
        return "<div class='catIcon' style='color:" + color + "; background-color:" + bcolor + "' ><i class=\'fa " + icon + " \'></i></div>";
    }

    //==================================================== shared end =======================================================================

    //==================================================== camera =======================================================================
    $(document).on("click", ".cameraButton", function () {

        var type = $(this).data('type');

        if (type === GlobalUtility.videoSurveillanceType().Milestone) {
            var cameraFQID = $(this).data('cameraFqid');
            GlobalEvents.popupSingleVideo(cameraFQID, type, 'Popup', GlobalUtility.windowSize().PopupWidth1, GlobalUtility.windowSize().PopupHeight1);
        } else if (type === GlobalUtility.videoSurveillanceType().Microdigital) {
            var nvr = $(this).data('nvr');
            GlobalEvents.popupSingleVideo(GlobalUtility.microdigitalDvrParmsLite(nvr.IP, nvr.Port, nvr.Channel, nvr.SeekDate, nvr.SeekTime), type, 'Popup', GlobalUtility.windowSize().PopupWidth1, GlobalUtility.windowSize().PopupHeight1);
        }

    });

    function GetCameraIcon() {
        return "<a href='javascript:;' class='cameraButton' id='$eventId'><div class='catIcon' style='color:black; background-color:#FFFFFF'><i class=\'fa fa-camera\'></i></div></a>";
    }
    //==================================================== camera end =======================================================================

    //==================================================== event =======================================================================
    function PreloadEventGrid() {
        hideDivRight();

        $.ajax({
            url: $('#get-event-url').val(),
            type: 'POST',
            dataType: 'json',
            success: function (result) {
                $.each(result, function (index) {
                    var data = result[index];
                    var eventId = data.EventId;
                    var timestamp = moment(data.EventDatetime.toString());
                    var icon = GetIcon(data.IconColor, data.IconBackColor, data.EventIcon);
                    var cameraIcon = '';

                    if (data.IsCameraEvent) {
                        cameraIcon = GetCameraIcon();
                        cameraIcon = cameraIcon.replace("$eventId", eventId);
                    }

                    var deviceLink = GetDeviceRow(data.EventSource, data.ControllerId, data.Controller, data.DeviceId, data.Device);
                    var cardholderLink = "";
                    if (data.EventSource == "Card")
                        cardholderLink = GetCardholderRow(data.EventId, data.CardholderNo, data.CardholderName, data.CardId, data.Photo);
                    var tr = "<tr><td>" + cameraIcon + "</td><td>" + icon + '</td><td>' + timestamp.format('DD/MM/YYYY HH:mm:ss') + '</td><td>' + deviceLink + '</td><td>' + data.EventMessage + '</td><td>' + cardholderLink + '</td></tr>';
                    $("#eventTable tr:first").after(tr);

                    if (data.IsCameraEvent) {
                        if (!data.Nvr) {
                            $("#" + eventId).data("type", GlobalUtility.videoSurveillanceType().Milestone);
                            $("#" + eventId).data("cameraFqid", data.CameraFQID);
                        } else {
                            var seekdatetime = moment(data.EventDatetime);
                            var seekdate = seekdatetime.format("YYYY-MM-DD");
                            var seektime = seekdatetime.format("HH:mm:ss");
                            $("#" + eventId).data("type", GlobalUtility.videoSurveillanceType().Microdigital);
                            $("#" + eventId).data("nvr", GlobalUtility.microdigitalDvrParmsLite(data.Nvr.IP, data.Nvr.Port, data.Nvr.CameraChannel, seekdate, seektime));
                        }
                    }
                });
            }
        });
    }

    function ReceiveCardEventSignalR(eventData) {
        var icon = GetIcon(eventData.EventInfo.IconColor, eventData.EventInfo.BackColor, eventData.EventInfo.IconName);
        var devicedtls;
        var timestamp = moment(eventData.DateTime);

        var tr;

        if (eventData.EventInfo.RaiseAlert)
            eventData.EventInfo.EventMessage = eventData.EventInfo.EventMessage + "  <span class='label label-info' alt='Alarm raised'><i class='fa fa-bell'></i></span>";

        var cameraIcon = '';
        if (eventData.Camera.IsCameraTriggerEvent) {
            cameraIcon = GetCameraIcon();
            cameraIcon = cameraIcon.replace("$eventId", eventData.Id);
            //cameraIcon = cameraIcon.replace("$cameraId", eventData.Camera.CameraFQID);
        }

        if (eventData.Cardholder != null) {
            if (eventData.Cardholder.CardholderId == "") {
                eventData.Cardholder.PhotoBase64 = '@Url.Content("~/Images/Unknown-person.gif")';
            } else {
                eventData.Cardholder.PhotoBase64 = "data:image/png;base64," + eventData.Cardholder.PhotoBase64;
            }

            var carddtls = GetCardholderRow(eventData.Id, eventData.Cardholder.CardholderId, eventData.Cardholder.Name, eventData.Cardholder.CardId, eventData.Cardholder.PhotoBase64);

            devicedtls = GetDeviceRow("Card", eventData.Device.ControllerId, eventData.Device.ControllerDescription, eventData.Device.DeviceId, eventData.Device.DeviceDescription);


            tr = '<tr><td>' + cameraIcon + '</td><td>' + icon + '</td><td>' + timestamp.format('DD/MM/YYYY HH:mm:ss') + '</td><td>' + devicedtls + '</td><td>' + eventData.EventInfo.EventMessage + '</td><td>' + carddtls + '</td></tr>';

        } else {

            devicedtls = GetDeviceRow(eventData.EventInfo.EventSource, eventData.Device.ControllerId, eventData.Device.ControllerDescription, eventData.Device.DeviceId, eventData.Device.DeviceDescription);
            tr = '<tr><td>' + cameraIcon + '</td><td>' + icon + '</td><td>' + timestamp.format('DD/MM/YYYY HH:mm:ss') + '</td><td>' + devicedtls + '</td><td>' + eventData.EventInfo.EventMessage + '</td><td></td></tr>';
        }

        $('#eventTable tr:first').after(tr);
        if (eventData.Camera.IsCameraTriggerEvent) {

            if (eventData.Camera.NvrId == 0) {
                $("#" + eventData.Id).data("type", GlobalUtility.videoSurveillanceType().Milestone);
                $("#" + eventData.Id).data("cameraFqid", eventData.Camera.CameraFQID);
            } else {
                $("#" + eventData.Id).data("type", GlobalUtility.videoSurveillanceType().Microdigital);
                $("#" + eventData.Id).data("nvr", GlobalUtility.microdigitalDvrParmsLite(eventData.Camera.NvrIP, eventData.Camera.Port, eventData.Camera.CameraChannel));

            }
        }
    }

    function DeleteEventGridLastRow(counter) {
        if (counter > 100) {
            $('#eventTable tr:last').remove();
        }
        else
            counter = counter + 1;

        return counter;

    }

    $("#scroll-left").click(function () {
        var width = $("#photo-thumbs").width();
        $("#photo-thumbs").animate({ scrollLeft: "+=" + 300 }, 500);
    });

    $("#scroll-right").click(function () {
        var width = $("#photo-thumbs").width();
        $("#photo-thumbs").animate({ scrollLeft: "-=" + 300 }, 500);
    });

    $('#btnEventLeft').on('click', function () {
        $("#divLeft").removeClass("col-md-12").addClass("col-md-8");
        $("#divRight").show();
        $('#btnLeft').hide();
        $('#btnRight').show();
    });

    $('#btnEventRight').on('click', function () {
        hideDivRight();
    });

    function hideDivRight() {
        $("#divLeft").removeClass("col-md-8", 500).addClass("col-md-12", 500);
        $('#btnLeft').show();
        $('#btnRight').hide();
    }

    //==================================================== event end =======================================================================


    return {

        eventInit: function () {
            PreloadEventGrid();
        },

        eventReceived: function (eventData) {
            ReceiveCardEventSignalR(eventData);
        },

        deleteEventGridLastRow: function () {
            return DeleteEventGridLastRow();
        },

        FindCardHistory: function (cardid, cardholderno) {
            FindCardHistory(cardid, cardholderno);
        },

        findDeviceHistory: function (controllerid, deviceid) {
            FindDeviceHistory(controllerid, deviceid);
        }

    };
}();