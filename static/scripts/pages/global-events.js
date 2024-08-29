var GlobalEvents = function () {
    var isCameraPopupOpen = false;
    var triggers;
    var cameraBaseUrl = "http://localhost:8081/cameras/index.html?cameraId=";

    var currentCamerasInQueue = 0;

    var getVideoSurveillanceTriggers = function () {
        $.ajax({
            type: "GET",
            url: $("#video-surveillance-triggers-url").val(),
            dataType: "json",
            success: function (data) {
                triggers = data;
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + " " + textStatus + " " + errorThrown);
            }
        });
    }

    var getTriggers = function () {
        return triggers;
    }

    function closeBootbox() {
        isCameraPopupOpen = false;
        CameraTriggerEvents.resetCameraCount();
        CameraTriggerEvents.clearToCameraList();
    }

    var popupBootbox = function (systemtype, camera, title, eventData) {

        if (!isCameraPopupOpen) {
            isCameraPopupOpen = true;
            $.ajax(
            {
                url: $("#global-camera-trigger-url").val(),
                data: { ip: camera.IP, channelId: camera.Channel },
                type: "POST",
                dataType: "html",
                success: function (result) {
                    var camerabox = bootbox.dialog({
                        message: result,
                        title: title,
                        buttons: {
                            main: {
                                label: "Close",
                                className: "btn-default",
                                callback: function () {
                                    console.log("close gracefully");
                                    closeBootbox();
                                }
                            }
                        }
                    });

                    camerabox.find("div.modal-dialog").addClass("customBootboxWidth");
                    camerabox.find("div.modal-body").addClass("restrictBodyHeight");

                    CameraTriggerEvents.appendIncomingEvent(eventData);
                    CameraTriggerEvents.setPortletHeader("#camera_location_1", camera.CameraName);
                    CameraTriggerEvents.tagEventId("actions_1", eventData);
                    CameraTriggerEvents.setWindow(1, eventData.Id);
                    CameraTriggerEvents.addToCameraList(camera);
                }
            });
        } else {
            CameraTriggerEvents.appendIncomingEvent(eventData);
            CameraTriggerEvents.addToCameraList(camera);
            if (CameraTriggerEvents.getCameraCount() === 2) {
                CameraTriggerEvents2.initFrame(camera);
                CameraTriggerEvents.setPortletHeader("#camera_location_2", camera.CameraName);
                CameraTriggerEvents.tagEventId("actions_2", eventData);
                CameraTriggerEvents.setWindow(2, eventData.Id);
            } else if (CameraTriggerEvents.getCameraCount() === 3) {
                CameraTriggerEvents3.initFrame(camera);
                CameraTriggerEvents.setPortletHeader("#camera_location_3", camera.CameraName);
                CameraTriggerEvents.tagEventId("actions_3", eventData);
                CameraTriggerEvents.setWindow(3, eventData.Id);
            } else if (CameraTriggerEvents.getCameraCount() === 4) {
                CameraTriggerEvents4.initFrame(camera);
                CameraTriggerEvents.setPortletHeader("#camera_location_4", camera.CameraName);
                CameraTriggerEvents.tagEventId("actions_4", eventData);
                CameraTriggerEvents.setWindow(4, eventData.Id);
            }
        }
    }

    var popupVideo = function (eventData, systemtype, camera, title, w, h) {
        // Fixes dual-screen position                         Most browsers      Firefox
        var dualScreenLeft = window.screenLeft != undefined ? window.screenLeft : screen.left;
        var dualScreenTop = window.screenTop != undefined ? window.screenTop : screen.top;

        var width = window.innerWidth ? window.innerWidth : document.documentElement.clientWidth ? document.documentElement.clientWidth : screen.width;
        var height = window.innerHeight ? window.innerHeight : document.documentElement.clientHeight ? document.documentElement.clientHeight : screen.height;

        var left = ((width / 2) - (w / 2)) + dualScreenLeft;
        var top = ((height / 2) - (h / 2)) + dualScreenTop;

        if (systemtype === GlobalUtility.videoSurveillanceType().Milestone) {

            var url = cameraBaseUrl.concat(camera);
            var newWindow = window.open(url, title, 'scrollbars=yes, width=' + w + ', height=' + h + ', top=' + top + ', left=' + left);

            //Puts focus on the newWindow
            if (window.focus) {
                newWindow.focus();
            }
        } else if (systemtype === GlobalUtility.videoSurveillanceType().Microdigital) {
            popupBootbox("", camera, "Cameras", eventData);
        } else {

        }
    }

    var popupSingleVideo = function (camera, systemtype, title, w, h) {        
        // Fixes dual-screen position                         Most browsers      Firefox
        var dualScreenLeft = window.screenLeft != undefined ? window.screenLeft : screen.left;
        var dualScreenTop = window.screenTop != undefined ? window.screenTop : screen.top;

        var width = window.innerWidth ? window.innerWidth : document.documentElement.clientWidth ? document.documentElement.clientWidth : screen.width;
        var height = window.innerHeight ? window.innerHeight : document.documentElement.clientHeight ? document.documentElement.clientHeight : screen.height;

        var left = ((width / 2) - (w / 2)) + dualScreenLeft;
        var top = ((height / 2) - (h / 2)) + dualScreenTop;

        var url = "";
        switch (systemtype) {
            case GlobalUtility.videoSurveillanceType().Milestone:
                url = cameraBaseUrl.concat(camera);
                break;
            case GlobalUtility.videoSurveillanceType().Microdigital:
                //url = $("#global-microdigital-viewer-playback-url").val() + "?ip=" + camera.IP + "&channel=" + camera.Channel + "&seekdate=" + camera.SeekDate + "&seektime=" + camera.SeekTime;
                url = $("#global-microdigital-viewer-url").val() + "?ip=" + camera.IP + "&channel=" + camera.Channel + "&seekdate=" + camera.SeekDate + "&seektime=" + camera.SeekTime;
                console.log(url);
                break;

        }
        var newWindow = window.open(url, title, 'scrollbars=yes, width=' + w + ', height=' + h + ', top=' + top + ', left=' + left);
        // Puts focus on the newWindow
        if (window.focus) {
            newWindow.focus();
        }
    }

    var popupWindow = function (url, title, w, h) {

        var dualScreenLeft = window.screenLeft != undefined ? window.screenLeft : screen.left;
        var dualScreenTop = window.screenTop != undefined ? window.screenTop : screen.top;

        var width = window.innerWidth ? window.innerWidth : document.documentElement.clientWidth ? document.documentElement.clientWidth : screen.width;
        var height = window.innerHeight ? window.innerHeight : document.documentElement.clientHeight ? document.documentElement.clientHeight : screen.height;

        var left = ((width / 2) - (w / 2)) + dualScreenLeft;
        var top = ((height / 2) - (h / 2)) + dualScreenTop;


        var newWindow = window.open(url, title, 'scrollbars=yes, width=' + w + ', height=' + h + ', top=' + top + ', left=' + left);

        if (window.focus) {
            newWindow.focus();
        }
    }

    var jumptofloorplan = function (controllerId, deviceId, parms) {
        console.log(controllerId, deviceId);
        $.get($("#global-get-floorplanid-url").val(), { controllerId: controllerId, deviceId: deviceId }, function (data) {
            var floorplanId = data.FloorplanId;

            if (floorplanId !== 0) {
                if (document.URL.indexOf(floorplanId) != -1) {
                    return;
                }

                var floorplanUrl = $("#global-floorplan-monitor-url").val().replace(/[0-9]/g, '');
                if (parms == 'popup') {
                    popupWindow(floorplanUrl + "/" + floorplanId, "", 1000, 1000);
                } else {
                    window.location.href = floorplanUrl + "/" + floorplanId;
                }
            } else {
                bootbox.alert("This device is not added to any floorplans");
            }
        })
        .fail(function () {
            console.error("an error occured while getting the floorplan Id");
        });


    }

    return {

        init: function () {
            getVideoSurveillanceTriggers();
        },
        jumptofloorplan: function (controllerId, deviceId, parms) {
            jumptofloorplan(controllerId, deviceId, parms);
        },
        triggers: function () {
            return getTriggers();
        },
        popupVideo: function (eventData, systemtype, camera, title, w, h) {
            popupVideo(eventData, systemtype, camera, title, w, h);
        },
        popupBootbox: function (systemtype, camera, title) {
            popupBootbox(systemtype, camera, title);
        },
        popupSingleVideo: function (camera, systemtype, title, w, h) {
            popupSingleVideo(camera, systemtype, title, w, h);
        }
    };
}();


var GlobalUtility = function () {
    var microdigitalDvrParms = function (ip, port, format, username, password, channel, cameraName, eventId) {
        return {
            IP: ip,
            Port: port,
            Format: format,
            Username: username,
            Password: password,
            Channel: channel,
            CameraName: cameraName,
            EventId: eventId
        };
    }

    var microdigitalDvrParmsLite = function (ip, port, channel, seekdate, seektime) {
        return {
            IP: ip,
            Port: port,
            Channel: channel,
            SeekDate: seekdate,
            SeekTime: seektime
        };
    }

    var windowSize = function () {
        return {
            PopupWidth1: 850,
            PopupHeight1: 768
        }
    }

    var videoSurveillanceType = function () {
        return {
            Milestone: 1,
            Microdigital: 2
        }
    }

    return {
        microdigitalDvrParms: function (ip, port, format, username, password, channel, cameraName, eventId) {
            return microdigitalDvrParms(ip, port, format, username, password, channel, cameraName, eventId);
        },
        microdigitalDvrParmsLite: function (ip, port, channel, seekdate, seektime) {
            return microdigitalDvrParmsLite(ip, port, channel, seekdate, seektime);
        },
        videoSurveillanceType: function () {
            return videoSurveillanceType();
        },
        windowSize: function () {
            return windowSize();
        }
    };
}();