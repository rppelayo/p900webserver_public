var LiveAttendanceUI = function () {

    var indexId = 0;
    //var indexCard = 1;
    //var indexDept = 2;
    //var indexType = 3;
    var indexTime = 4;
    var indexRemark = 5;
    var indexCheck = 6;

    var badgeLate = "<span class=\"badge badge-warning badge-roundless\">Late</span>";
    var badgeAbsent = "<span class=\"badge badge-danger badge-roundless\">Absent</span>";

    var initialSearch = [{ "Field": "Cardholder Type", "Keywords": [$("#DefaultTypeId").val()] }, { "Field": "Date", "Keywords": [$("#LateCutOffArriveTime").val()] }];

    var remarkList;
    var departmentList;
    var cardholderTypeList;

    var jsonFilterObj = [];

    var block = function () {
        Metronic.blockUI({
            target: "#portlet-attendance-list",            
            textOnly: true
        });

    }

    var unblock = function () {
        Metronic.unblockUI('#portlet-attendance-list');
    }

    var getRemarks = function () {
        $.ajax({
            url: $("#remarks-url").val(),
            type: "GET",
            async: false,
            dataType: "json",
            success: function (result) {
                remarkList = result;
            }
        });
    }


    var updateRow = function (cardholderId, eventId, date) {
        console.info(cardholderId + ' ' + eventId + " " + date);
        var nRow = $("#ch_" + cardholderId);
        console.info(nRow);
        if (nRow != null) {
            var jqTds = $(">td", nRow);
            
            var stat = ($(">input[type=hidden]", jqTds[indexCheck]).val());
            console.info(stat);
            if (stat == 0) {

                jqTds[indexId].innerHTML = "<input type='hidden' value=' |" + eventId + "'>";
                var dt = moment(date.toString());                
                var cutOffTime = new Date($("#LateCutOffArriveTime").val());
                if ($.now() > cutOffTime)
                    jqTds[indexTime].innerHTML = dt.format("DD/MM/YYYY HH:mm") + "&nbsp;&nbsp;" + badgeLate;
                else
                    jqTds[indexTime].innerHTML = dt.format("DD/MM/YYYY HH:mm");

                $(">input[type=hidden]", jqTds[indexCheck]).val("1");
            }
        }
    }

    var setRemarkSelection = function (remarkId) {
        $("#" + remarkId).append($("<option></option>").val("0").html("Select a remark ..."));
        $("#" + remarkId).append($("<option></option>").val("Add").html("New ..."));

        if (typeof remarkList !== "undefined") {
            $.each(remarkList, function (index, value) {
                $("#" + remarkId).append($("<option></option>").val(value.Remark).html(value.Remark));
            });
        }

        $("#" + remarkId).select2({
            placeholder: "Select a remark",
            allowClear: true
        });
    }

    var renderRowRecord = function (id, cardholderId, cardholderNo, cardholderName, dept, type, arriveTime, leaveTime, remark, eventId, status) {

        if (remark == null)
            remark = "";

        var remarkDiv = "<span class='remarkTxt'>" + remark + "</span>";
        var addRemarkBtn = "<a id='btn_" + cardholderId + "' class='btn btn-sm grey-cascade addRemark'><i class='fa fa-pencil'></i></a>";
        var selrmkid = "sel_" + id;
        var remarkSelectDiv = "<select id='" + selrmkid + "' class='selRemark' ></select>";
        var checkSpan = "<input type='hidden' class='arrivedCheck' value='0'></span>";
        setRemarkSelection(selrmkid);
        var aTime = "";
        if (arriveTime != null) {
            aTime = (moment(arriveTime.toString())).format("DD/MM/YYYY HH:mm");
            checkSpan = "<input type='hidden' class='arrivedCheck' value='1'></span>";
        }

        if (status === "Late")
            aTime += "&nbsp;&nbsp;" + badgeLate;
        else if (status === "Absent")
            aTime = badgeAbsent;

        var tr = "<tr id='ch_" + cardholderId + "' class='rec" + cardholderId + "'><td><input type='hidden' value='" + id + "|" + eventId + "'></td>" +
        "<td>" + cardholderNo + "<br>" + cardholderName + "</td><td>" + dept + "</td><td>" + type + "</td><td>" + aTime + "</td>" +
        "<td>" + remarkDiv + "&nbsp;&nbsp" + addRemarkBtn + "</td><td>" + checkSpan + "</td></tr>";

        return tr;
    }


    var getRecords = function (searchParams) {        
        block();
        
        console.log($("#LateCutOffArriveTime").val());        
        $.ajax({
            url: $("#attendance-records-url").val(),
            type: "GET",
            data: { searchKeys: JSON.stringify(searchParams), defaultTime: $("#LateCutOffArriveTime").val() },
            dataType: "json",
            success: function (result) {
                $("#attendanceTable tbody").html("");

                $.each(result, function (index, value) {
                    var tr = renderRowRecord(value.Id, value.CardholderId, value.CardholderNo, value.CardholderName, value.Department, value.Type, value.ArriveTime, value.LeaveTime, value.Remark, value.EventId, value.Status);
                    $("#attendanceTable tbody").append(tr);
                });
                unblock();
            },
            error: function (xhr, textStatus, error) {
                console.log(xhr.statusText);
                console.log(textStatus);
                console.log(error);
            }
        });
    }

    var saveRecord = function (recordId, cardholderId, eventId, remark) {
        var cids = cardholderId.split("_", 2);
        $.ajax(
         {
             url: $("#add-absent-record-url").val(),
             type: "POST",
             data: { Id: recordId, CardholderId: cids[1], EventId: eventId, Remark: remark },
             dataType: "json",
             success: function (result) {

             }
         });
    }

    var getDepartments = function () {
        $.ajax({
            url: $("#get-departments-url").val(),
            type: "GET",
            dataType: "json",
            success: function (result) {
                departmentList = result;
            }
        });
    }

    var getCardholderTypes = function () {
        $.ajax({
            url: $("#get-cardholdertypes-url").val(),
            type: "GET",
            dataType: "json",
            success: function (result) {
                cardholderTypeList = result;
            }
        });
    }



    $("#btnSetting").click(function () {

        $.ajax(
        {
            url: $("#display-attendance-settings-url").val(),
            type: "POST",
            dataType: "html",
            success: function (result) {
                bootbox.dialog({
                    message: result,
                    title: "Attendance Setting",
                    buttons: {
                        main: {
                            label: "Save Setting",
                            className: "btn-success",
                            callback: function () {

                                jQuery.ajaxSettings.traditional = true;
                                $.ajax(
                                  {
                                      url: $("#set-attendance-settings-url").val(),
                                      type: "POST",
                                      data: { dt: $("#LateCutOffTime").val(), typeid: $("#DefaultType").val(), entryReader: $("#selEntryReader").val(), exitReader: $("#selExitReader").val() },
                                      dataType: "json",
                                      success: function () {
                                          $("#DefaultTypeId").val($("#DefaultType").val());
                                          $("#LateCutOffArriveTime").val($("#LateCutOffTime").val());
                                          getRecords(initialSearch);
                                      }
                                  });
                            }
                        },
                        danger: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            }
        });

    });

    $("#btnLiveView").live("click", function () {
        getRecords(initialSearch);
    });


    $("#btnSMS").live("click", function () {
        $.ajax({
            url: $("#send-sms-url").val(),
            type: "POST",
            data: initialSearch,
            dataType: "html",
            success: function (result) {
            }
        });
    });

    $("#attendanceTable a.addRemark").live("click", function (e) {
        e.preventDefault();

        /* Get the row as a parent of the link that was clicked on */
        var nRow = $(this).parents("tr")[0];
        var id = nRow.id;
        var jqTds = $(">td", nRow);
        var selrmkid = "sel_" + id;
        var oriRemark = jqTds[indexRemark].innerHTML;

        jqTds[indexRemark].innerHTML = "<div class='col-md-11'><select id='" + selrmkid + "' class='form-control selRemark' ></select></div> <div class='col-md-1'><a class='btn btn-sm grey-cascade undoRemark'><i class='fa fa-undo'></i></a></div>" +
            "<input type='hidden' class='hidRemark' value='" + oriRemark + "'>";
        setRemarkSelection(selrmkid);

    });

    $("#attendanceTable a.undoRemark").live("click", function (e) {
        e.preventDefault();
        var nRow = $(this).parents("tr")[0];
        var jqTds = $(">td", nRow);

        jqTds[indexRemark].innerHTML = $(">input[type=hidden]", jqTds[indexRemark]).val();
    });



    $("#attendanceTable select.selRemark").live("change", function (e) {
        e.preventDefault();
        var nRow = $(this).parents("tr")[0];
        var jqTds = $(">td", nRow);

        if ($(this).val() === "Add") {
            jqTds[indexRemark].innerHTML = "<div class='col-md-10'><input type='text' class='form-control newRemark'></div><div class='col-md-1'><a  class='btn btn-sm grey-cascade saveNewRemark'><i class='fa fa-save'></i></a></div>" +
                "<div class='col-md-1'><a class='btn btn-sm grey-cascade undoRemark'><i class='fa fa-undo'></i></a></div><input type='hidden' class='hidRemark'  value='" + $('>input[type=hidden]', jqTds[indexRemark]).val() + "'>";
            $(">div >input[type=text]", jqTds[indexRemark]).focus();
        }
        else {

            var ids = ($(">input[type=hidden]", jqTds[indexId]).val()).split("|", 2);
            saveRecord(ids[0], nRow.id, ids[1], $(this).val());
            jqTds[indexRemark].innerHTML = $(this).val() + "&nbsp;&nbsp;<a  class='btn btn-sm grey-cascade addRemark'><i class='fa fa-pencil'></i></a>";
        }

    });


    $("#attendanceTable a.saveNewRemark").live("click", function (e) {
        e.preventDefault();
        var nRow = $(this).parents("tr")[0];
        var jqTds = $(">td", nRow);

        var ids = ($(">input[type=hidden]", jqTds[indexId]).val()).split("|", 2);
        var remarkStr = $(">div >input[type=text]", jqTds[indexRemark]).val();

        $.ajax(
        {
            url: $("#set-remarks-url").val(),
            type: "POST",
            data: { newRemark: remarkStr },
            dataType: "json",
            success: function (result) {
                var rmk = { "Id": result, "Remark": remarkStr };
                remarkList.push(rmk);
            }
        });

        saveRecord(ids[0], nRow.id, ids[1], remarkStr);
        jqTds[indexRemark].innerHTML = remarkStr + "&nbsp;&nbsp;<a  class='btn btn-sm grey-cascade addRemark'><i class='fa fa-pencil'></i></a>";

    });

    $("#filterTable a.search").live("click", function (e) {
        e.preventDefault();        
        getRecords(jsonFilterObj);
    });

    $("#filterTable a.addFilter").live("click", function (e) {
        e.preventDefault();


        var item = {};

        var field = $(".select-filter").val();
        item["field"] = field;

        if (field == null)
            return;

        var keyword = "";
        var keyvalue = "";


        switch (field) {
            case "Cardholder Name":
            case "NRIC":
            case "Cardholder Id":
                keyword = $(".strKey").val();
                keyvalue = keyword.split(";").map(function (keyword) { return String(keyword); });
                break;
            case "Cardholder Type":
                keyword = $("#selType option:selected").text();
                keyvalue = $("#selType").val();
                break;
            case "Department":
                keyword = $("#selDept option:selected").text();
                keyvalue = $("#selDept").val();
                break;
            case "Date":
                keyword = $("#pckDate").val();
                keyvalue = keyword.split(";").map(function (keyword) { return String(keyword); });
                break;
        }

        item["keywords"] = keyvalue;
        jsonFilterObj.push(item);

        var tr = "<tr><td>" + field + "</td><td>" + keyword + "</td><td><a class='btn btn-sm grey-cascade removeFilter'><i class='fa fa-search-minus'></i></a></td></tr>";
        $("#filterTable tr:first").after(tr);

        $("#filterTable select.select-filter option:selected").addClass("dis" + field.replace(" ", "-"));
        $("#filterTable select.select-filter option:selected").attr("disabled", "disabled");
        $("#filterTable select.select-filter").selectpicker("refresh");

    });

    $("#filterTable a.removeFilter").live("click", function (e) {
        e.preventDefault();

        var nRow = $(this).parents("tr")[0];
        var txt = $(">td", nRow)[0].innerHTML;
        jsonFilterObj = $.grep(jsonFilterObj, function (e) { return e.field !== txt });
        $("#filterTable select.select-filter option.dis" + txt.replace(" ", "-")).removeAttr("disabled");
        $("#filterTable select.select-filter").selectpicker("refresh");

        nRow.remove();

    });

    $("#filterTable a.resetFilter").live("click", function (e) {
        e.preventDefault();

        jsonFilterObj.length = 0;

        var rows = $('#filterTable').find('tr');

        $.each(rows, function (index, row) {
            if (index > 0 && index < rows.length - 1) {
                row.remove();
            }
            if (index === row.length - 1) {
                $('>input[type=text]', $('>td', row)[1]).val("");
                $('>input[type=select]', $('>td', row)[1]).val("");
            }
        });

        $('#filterTable select.select-filter option').removeAttr('disabled');
        $('#filterTable select.select-filter').selectpicker('refresh');

    });


    $('#filterTable select.select-filter').live('change', function (e) {
        e.preventDefault();

        var filter = $(this).val();
        var nRow = $(this).parents('tr')[0];
        var jqTds = $('>td', nRow);

        switch (filter) {
            case "Cardholder Name":
                jqTds[1].innerHTML = '<input type="text" class="form-control strKey" placeholder="Enter keywords">' +
                        '<span class="help-block">Enter part of a name. Single keyword only </span>';
                $('>input.strKey', jqTds[1]).focus();
                break;
            case "NRIC":
            case "Cardholder Id":
                jqTds[1].innerHTML = '<input type="text" class="form-control strKey" placeholder="Enter keywords">' +
                        '<span class="help-block">Separates with ";" for more than one keywords</span>';
                $('>input.strKey', jqTds[1]).focus();
                break;
            case "Cardholder Type":

                jqTds[1].innerHTML = "<select id='selType' class='form-control input-medium selType' multiple ></select>";

                $.each(cardholderTypeList, function (index, value) {
                    $(".selType").append($("<option></option>").val(value.Id).html(value.Name));
                });

                $(".selType").select2({
                    placeholder: "Select cardholder type",
                    allowClear: true
                });

                break;
            case "Department":

                jqTds[1].innerHTML = "<select id='selDept' class='form-control input-medium selDept' multiple ></select>";                
                $.each(departmentList, function (index, value) {
                    $(".selDept").append($("<option></option>").val(value.Id).html(value.Name));
                });

                $(".selDept").select2({
                    placeholder: "Select department",
                    allowClear: true
                });

                break;
            case "Date":
                jqTds[1].innerHTML = '<input id="pckDate" class="form-control form-control-inline input-medium date-picker" size="16" type="text" value=""/>' +
                                    '<span class="help-block">Select date </span>';



                $('#pckDate').datepicker({
                    rtl: Metronic.isRTL(),
                    orientation: "left",
                    format: 'dd M yyyy',
                    autoclose: true
                });

                break;
            default:
        }

    });

    $(document).ready(function () {        
        
        $(".bs-select").selectpicker({
            iconBase: "fa",
            tickIcon: "fa-check"
        });

        getRemarks();
        getDepartments();        
        getCardholderTypes();

        getRecords(initialSearch);

        $.connection.hub.url = $("#global-signalR-url").val();
        var serverHub = $.connection.broadcaster;

        serverHub.client.sendAttendanceSignal = function (cid, eid, date) {            
            var today = $.datepicker.formatDate("dd M yy", new Date());
            var eventDate = $.datepicker.formatDate("dd M yy", new Date(moment(date.toString())));            

            if (eventDate === today) {                
                updateRow(cid, eid, date);
            }

        };


    });


}();