
var DownloadModal = function () {

    function getCount(task, controller, cardId, objectId) {      
        return $.get($('#downloadURL').val() + "/CountDownloadItem", { Task: task, controllersStr: controller, cardholderCardId: cardId, objectId: objectId })
            .done(function (total) {
                //$("#downloadtask_" + task).find("#totalcount").html(total);
                //console.log('counted!');
            });
    }

    function displayTasks(tasklist, param, objectId) {
        return $.ajax({
            url: $('#downloadURL').val() + "/DownloadModal",
            dataType: 'html',
            success: function (data) {

                $('div #downloadpopup').html(data);
                $('#cardDownload').modal('show');

                $('.bar').css('width', '0%');
                $("span #totalTask").html('0');
                $("span #totalSuccess").html('0');
                $("span #totalFail").html('0');

                for (var i = 0; i < tasklist.length; i++) {
                    var task = tasklist[i];
                    var tr = "<tr id=\"downloadtask_" + tasklist[i] + "\" data-taskname=\"" + tasklist[i] + "\">" +
                        "<td>" + tasklist[0].replace(new RegExp("_", "g"), ' ') + "</td>" +
                        "<td><span id='totalcount' class='badge badge-info'>0</span></td>" +
                        "<td><span id='successcount' class='badge badge-success'>0</span></td>" +
                        "<td><span id='failcount' class='badge badge-danger'>0</span></td>" +
                        "</tr>";
                    $('#downloadTaskTable tbody').append(tr);
                    var cardId = 0;
                    if (tasklist[0] == "SGL_Card") {
                        cardId = param[1];
                    }
                    getCount(tasklist[i], param[0], cardId, objectId);
                    
                }
            }
        });
    }

    var RunDownload = function (sid, tasklist, param, objectId) {

        $('#downloadpopup').html("");

        //$.when(displayTasks(tasklist, param, objectId)).done(function (e) {
        //    console.log('done');
        //    $("#divDownload").show();
        //    switch (tasklist[0]) {
        //        case "SGL_Card":
        //            $.ajax({
        //                type: "POST",
        //                url: $('#downloadURL').val() + "/DownloadSingleCard",
        //                data: { srConnectionId: sid, cardholderCardId: param[1] },
        //                success: function (result) {
        //                }
        //            });
        //            break;
        //        case "ACU_Reader_Configuration":
        //        case "ACU_Input_Configuration":
        //        case "ACU_Output_Configuration":
        //        case "ACU_Device_Group_In_Controller":
        //            $.ajax({
        //                type: "POST",
        //                url: $('#downloadURL').val() + "/DownloadSingleDeviceConfiguration",
        //                data: { controllerId: param[0], signalRConnId: sid, task: tasklist[0] },
        //                success: function (result) {
        //                }
        //            });
        //            break;
        //        case "ACU_Holiday":
        //        case "ACU_User_Access_Group":
        //        case "ACU_Access_Schedule":
        //            $.ajax({
        //                type: "POST",
        //                dataType: "json",
        //                url: $('#downloadURL').val() + "/DownloadAll",
        //                data: { task: tasklist[0], srConnectionId: sid, controllersStr: param[0], controllerSeries: "ACU", objectId: objectId },
        //                success: function (result) {
        //                }
        //            });
        //            break;
        //    }
        //});

        //console.log('done2');


        $.ajax({
            url: $('#downloadURL').val() + "/DownloadModal",
            dataType: 'html',
            success: function (data) {

                $('div #downloadpopup').html(data);
                $('#cardDownload').modal('show');

                $('.bar').css('width', '0%');
                $("span #totalTask").html('0');
                $("span #totalSuccess").html('0');
                $("span #totalFail").html('0');

                //for (var i = 0; i < tasklist.length; i++) {
                    
                //    var tr = "<tr id=\"downloadtask_" + tasklist[i] + "\" data-taskname=\"" + tasklist[i] + "\">" +
                //        "<td>" + tasklist[i].replace(new RegExp("_", "g"), ' ') + "</td>" +
                //        "<td><span id='totalcount' class='badge badge-info'>0</span></td>" +
                //        "<td><span id='successcount' class='badge badge-success'>0</span></td>" +
                //        "<td><span id='failcount' class='badge badge-danger'>0</span></td>" +
                //        "</tr>";
                //    $('#downloadTaskTable tbody').append(tr);
                //    var cardId = 0;
                //    if (tasklist[i] == "SGL_Card") {
                //        cardId = param[1];
                //    }
                //    getCount(tasklist[i], param[0], cardId, objectId);
                //}

        var cid = 0;
        if (tasklist[0] == "SGL_Card")
            cid = param[1];


        $.ajax({
            type: "POST",
            url: $('#downloadURL').val() + "/CountDownloadItem",
            dataType: "json",
            data: { Task: JSON.stringify(tasklist), controllersStr: param[0], cardholderCardId: cid, objectId: objectId },
            success: function (total) {
                $("div #totalTask").html(total);
                $("#divDownload").show();

                switch (tasklist[0]) {
                    case "SGL_Card":
                        $.ajax({
                            type: "POST",
                            url: $('#downloadURL').val() + "/DownloadSingleCard",
                            data: { srConnectionId: sid, cardholderCardId: param[1] },
                            success: function (result) {
                            }
                        });
                        break;
                    case "ACU_Reader_Configuration":
                    case "ACU_Input_Configuration":
                    case "ACU_Output_Configuration":
                    case "ACU_Device_Group_In_Controller":
                        $.ajax({
                            type: "POST",
                            url: $('#downloadURL').val() + "/DownloadSingleDeviceConfiguration",
                            data: { controllerId: param[0], signalRConnId: sid, task: tasklist[0] },
                            success: function (result) {
                            }
                        });
                        break;
                    case "ACU_Holiday":
                    case "ACU_User_Access_Group":
                    case "ACU_Access_Schedule":
                        $.ajax({
                            type: "POST",
                            dataType: "json",
                            url: $('#downloadURL').val() + "/DownloadAll",
                            data: { task: tasklist[0], srConnectionId: sid, controllersStr: param[0], controllerSeries: "ACU", objectId: objectId },
                            success: function (result) {
                            }
                        });
                        break;
                }

            },
            error: function (msg) { alert(msg.error); },
        });
            },
            error: function (msg) { alert(msg.error); },
        });
    }

    var GetDeviceDownloadType = function (deviceType) {

        switch (deviceType) {
            case "Reader":
                return "ACU_Reader_Configuration";
            case "Input":
                return "ACU_Input_Configuration";
            case "Output":
                return "ACU_Output_Configuration";
            case "Group":
                return "ACU_Device_Group_In_Controller";
            default:
                break;
        }

        return DownloadTypes.ACU_Clear_Reader_Configuration;
    }

    var downloadProgress = function (counter, resultStatus) {
        console.log(resultStatus.Result + " __ " + resultStatus.Task + " __ " + resultStatus.Description + " __ " + resultStatus.Controller.Description);

        var task = resultStatus.Task;
        var result = resultStatus.Result;
        var description = resultStatus.Description;
        var device = resultStatus.Controller.Description;

        var totalItem = parseInt($('#totalTask').text());
        //var totalItem = parseInt($("#downloadtask_" + task).find("#totalcount").text());
        var itemNo = parseInt($('#totalSuccess').text()) + parseInt($('#totalFail').text()) + 1;
        //var itemNo = parseInt($("#downloadtask_" + task).find("#successcount").text()) + parseInt($("#downloadtask_" + task).find("#failcount").text()) + 1;
        

        ///set progress bar
        var progress = parseFloat(itemNo / totalItem * 100);
        //console.log(progress);
        $('#progressBar').css('width', progress + '%');
        var resStr = result ? "<h6><p class='text-success'>" + device + ' | ' + description + "</p><h6>" : "<h6><p class='text-error'>" + device + ' | ' + description + "</p><h6>";
        $('#divStatus').html(resStr);

        ///set success or fail
        if (itemNo == 1) {
            counter.sCtr = 0;
            counter.fCtr = 0;

            $('#progressBar').removeClass("progress-bar-danger");
            $('#progressBar').addClass("progress-bar-info");
        }

        //console.log(counter.sCtr + ":" + counter.fCtr);
        if (result) {
            counter.sCtr = counter.sCtr + 1;
            //$("#downloadtask_" + task).find("#successcount").html(counter.sCtr.toString());
            $('#totalSuccess').html(counter.sCtr.toString());
        } else {
            counter.fCtr = counter.fCtr + 1;
            //$("#downloadtask_" + task).find("#failcount").html(counter.fCtr.toString());
            $('#totalFail').html(counter.fCtr.toString());
        }

        if ((parseInt($('#totalSuccess').text()) + parseInt($('#totalFail').text())) == parseInt($('#totalTask').text())) {
        //if ((parseInt($("#downloadtask_" + task).find("#successcount").text()) + parseInt($("#downloadtask_" + task).find("#failcount").text())) == parseInt($("#downloadtask_" + task).find("#totalcount").text())) {
            $('#divStatus').html("Download completed.");
        }

        return counter;
    }

    var cancelDownload = function () {

        $('#progressBar').removeClass("progress-bar-info");
        $('#progressBar').addClass("progress-bar-danger");
        $('.bar').css('width', '100%');
        $('#divStatus').html('Error occured. Download not complete');

    }


    return {

        init: function () {
        },
        runDownload: function (sid, tasklist, param, objectId) { RunDownload(sid, tasklist, param, objectId); },
        getDeviceDownloadType: function (deviceType) { return GetDeviceDownloadType(deviceType); },
        downloadProgress: function (counter, result) { return downloadProgress(counter, result); },
        cancelDownload: function () { cancelDownload(); }
    };

}();

