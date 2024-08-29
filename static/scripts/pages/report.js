var handleReports = function () {

    function ViewReport(rpt) {
        var btn = $('.demo-loading-btn');
        btn.button('loading');
       
        var rptName = rpt + Math.floor((Math.random() * 100) + 1);
        var formName = "#frm" + rpt;
        var data = $(formName).serializeArray();
        var urlName = urlViewReport;
        urlName = urlName.replace("TheReportName", rpt);

        //
        if (rpt == "AttendanceRangeReport") {
            data.push({
                name: "StartDate",
                value: $("#StartDate").val()
            });
            data.push({
                name: "EndDate",
                value: $("#EndDate").val()
            });
        }
        //

        $.ajax({
            type: "POST",
            url: urlName,
            data: data,
            success: function (data) {                
                var win = window.open('', rptName, '_blank');
                win.document.write(data);
                btn.button('reset');
            }
        });
    }

    function onLoadFacilityBooking() {
        $("#ReportOption").val("1");

        handleSelect();

        $('.reportDate').datepicker({
            format: 'dd M yyyy',
            autoclose: true
        });
    }

    $('input[name="rptOpt"]').change(function () {
        $("#ReportOption").val($('input[name="rptOpt"]:checked').val());
    });

    function onLoadAccessGroup() {
       
        $(".select2").select2({
            placeholder: "Select..",
            allowClear: true
        });
    }

    function onLoadAudit() {
        $(".reportDatetime").datetimepicker({
            isRTL: Metronic.isRTL(),
            format: "dd M yyyy hh:ii",
            autoclose: true,
            todayBtn: true,
            pickerPosition: (Metronic.isRTL() ? "bottom-right" : "bottom-left"),
            minuteStep: 15
        });

        $('#StartDate').val(moment().format('D MMM YYYY 00:00'));
        $('#EndDate').val(moment().format('D MMM YYYY  23:59'));
        $('#ReportType').select2({
            placeholder: "Select...",
            allowClear: true
        });
    }

    function onLoadCardholder() {
        $('.reportDate').datepicker({
            format: 'dd M yyyy',
            autoclose: true
        });

        CheckboxSwitch.init();
        handleSelect();
    }

    function onLoadMatrix() {
        $('.selectDevice').select2({
            placeholder: "Select...",
            allowClear: true
        });

        $("#SelectAll").click(function () {
            if ($("#SelectAll").is(':checked')) {
                $("#DeviceIds > option").prop("selected", "selected");
                $("#DeviceIds").trigger("change");
            } else {
                $("#DeviceIds > option").removeAttr("selected");
                $("#DeviceIds").trigger("change");
            }
        });
    }

    function onLoadEvent() {

        $(".reportDatetime").datetimepicker({
            isRTL: Metronic.isRTL(),
            format: "dd M yyyy hh:ii",
            autoclose: true,
            todayBtn: true,
            pickerPosition: (Metronic.isRTL() ? "bottom-right" : "bottom-left"),
            minuteStep: 15
        });

        $('#StartDate').val(moment().format('D MMM YYYY 00:00'));
        $('#EndDate').val(moment().format('D MMM YYYY  23:59'));
        //$('#EndDate').val(moment().add(1, 'days').format('D MMM YYYY  - 23:59'));

        $(".selectEvent").prepend("<option value='' selected='selected'></option>");

        $(".selectEvent").select2({
            placeholder: "Select..",
            allowClear: true
        });

        $(".selectMultiEvent").select2({
            placeholder: "Select.."
        });

        $('#EventCategory').on("change", function (e) {
            $('#EventMsg').empty();
            $("#EventMsg").prepend("<option value='' selected='selected'></option>");

            if (e.val != "") {
                $.ajax({
                    type: "POST",
                    contentType: "application/json; charset=utf-8",
                    url: $("#get-event-message-url").val() + "/" + e.val,
                    dataType: "json",
                    success: function (result) {
                        for (var i in result) {
                            $("#EventMsg").append($("<option></option>").val(result[i].EventMsg).text(result[i].EventMsg));
                        }
                    },
                    error: function (result) {
                    }
                });
            }
        });
    }

    function onLoadCanteenManagement() {        
        $(".reportDatetime").datetimepicker({
            isRTL: Metronic.isRTL(),
            format: "dd MM yyyy - HH:ii P",
            showMeridian: true,
            autoclose: true,
            pickerPosition: (Metronic.isRTL() ? "bottom-right" : "bottom-left"),
            todayBtn: true
        });
    }

    function onLoadAttendance() {
        $('.reportDate').datepicker({
            format: 'dd M yyyy',
            autoclose: true
        });

        $('.select2').select2({
            placeholder: "Select...",
            allowClear: true
        });

        $('.reportTime').timepicker({
            autoclose: true,
            minuteStep: 5,
            defaultTime: '09:00 AM'
        });

        $("#EntryDevice").click(function (e) {
            var theIds = [];
            if ($(this).is(":checked")) {
                $.ajax({
                    type: "POST",
                    contentType: "application/json; charset=utf-8",
                    url: "/Report/Reports/GetEntryDevice",
                    dataType: "json",
                    success: function (Result) {
                        for (var i in Result) {
                            $("#DeviceIds option[value*=" + Result[i].Id + "]").prop("selected", "selected");
                        }
                        $("#DeviceIds").trigger("change");
                    },
                    error: function (Result) {
                        alert("Error");
                    }
                });
            } else {
                $("#DeviceIds > option").removeAttr("selected");
                $("#DeviceIds").trigger("change");
            }
            $("#DeviceIds").trigger("change");
        });

        loadDateRange();
    }

    function loadDateRange() {
        $('.reportDateRange').daterangepicker({
            startDate: moment().subtract('days', 6),
            endDate: moment(),
            minDate: '01/01/2012',
            dateLimit: {
                days: 30
            },
            showDropdowns: true,
            showWeekNumbers: true,
            timePicker: false,
            ranges: {
                'Today': [moment(), moment()],
                'Yesterday': [moment().subtract('days', 1), moment().subtract('days', 1)],
                'Last 7 Days': [moment().subtract('days', 6), moment()],
                'Last 30 Days': [moment().subtract('days', 29), moment()],
                'This Month': [moment().startOf('month'), moment().endOf('month')],
                'Last Month': [moment().subtract('month', 1).startOf('month'), moment().subtract('month', 1).endOf('month')]
            },
            buttonClasses: ['btn'],
            applyClass: 'green',
            cancelClass: 'default',
            format: 'MM/DD/YYYY',
            separator: ' to ',
            locale: {
                fromLabel: 'From',
                toLabel: 'To',
                customRangeLabel: 'Custom Range',
                daysOfWeek: ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'],
                monthNames: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                firstDay: 1
            }
        },
            function (start, end) {
                $('#StartDate').val(start.format('D MMM YYYY'));
                $('#EndDate').val(end.format('D MMM YYYY'));
                $('.reportDateRange span').html(start.format('D MMM YYYY') + ' - ' + end.format('D MMM YYYY'));
            }
        );
        //Set the initial state of the picker label
        $('.reportDateRange span').html(moment().subtract('days', 6).format('D MMM YYYY') + ' - ' + moment().format('D MMM YYYY'));
        $('#StartDate').val(moment().subtract('days', 6).format('D MMM YYYY'));
        $('#EndDate').val(moment().format('D MMM YYYY'));
    }

    function handleSelect() {
        $(".select2").prepend("<option value='' selected='selected'></option>");

        $(".select2").select2({
            placeholder: "Select..",
            allowClear: true
        });
    }

    function handleButtonLoading() {
        $('.demo-loading-btn')
           .click(function () {
               var btn = $(this)
               btn.button('loading')
               setTimeout(function () {
                   btn.button('reset')
               }, 3000)
           });
    }

    return {
        init: function () {
            //handleReports();
        },
        onLoadFacilityBooking: function () {
            onLoadFacilityBooking();
        },
        onViewReport: function (e) {
           ViewReport(e);
        },
        onLoadAudit: function () {
            onLoadAudit();
        },
        onLoadCardholder: function () {
            onLoadCardholder();
        },
        onLoadMatrix: function () {
            onLoadMatrix();
        },
        onLoadEvent: function () {
            onLoadEvent();
        },
        onLoadCanteenManagement: function () {
            onLoadCanteenManagement();
        },
        onLoadAttendance: function () {
            onLoadAttendance();
        },
        onLoadAccessGroup: function () {
            onLoadAccessGroup();
        }

    };
}();

