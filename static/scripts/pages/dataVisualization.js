var handleVisualization = function () {

    function loadStaffArrival() {
        $(".rowSecondaryAxis").hide();

        $('.chartTime').timepicker({
            autoclose: true,
            minuteStep: 5,
            defaultTime: '09:00 AM'
        });

        $('.chartTime').parent('.input-group').on('click', '.input-group-btn', function (e) {
            e.preventDefault();
            $(this).parent('.input-group').find('.chartTime').timepicker('showWidget');
        });

        $('.date-picker').datepicker({
            rtl: Metronic.isRTL(),
            orientation: "left",
            format: 'dd M yyyy',
            autoclose: true
        });

        $('.chartStackOpt').change(function () {
            allArrivalChart();
        });

        $('.select2').select2({
            placeholder: "Select...",
            allowClear: true
        })

        $('.selectCategory').select2({
            placeholder: "Select...",
            allowClear: true
        }).on("change", function (e) {
            var cat = $(this).val();
            cat = cat.replace("Category", "Series");
            $(".chartSeries").find("option").prop("disabled", false);
            $(".chartSeries option[value*='" + cat + "']").prop('disabled', true);
        });

        $('.selectCategory').change();

        CheckboxSwitch.init();

        $('.chartSpinner').spinner({ value: 0, min: 0, max: 60, step: 5 });


    }

    function loadDeviceUsage() {
        $('.date-picker').datepicker({
            rtl: Metronic.isRTL(),
            orientation: "left",
            format: 'dd M yyyy',
            autoclose: true
        });

    }

    function loadDateRange() {
        $('.reportDateRange').daterangepicker({
            //opens: (Metronic.isRTL() ? 'left' : 'right'),
            startDate: moment().subtract('days', 6),
            endDate: moment(),
            minDate: '01/01/2012',
            //maxDate: '12/31/2014',
            dateLimit: {
                days: 60
            },
            showDropdowns: true,
            showWeekNumbers: true,
            timePicker: false,
            //timePickerIncrement: 1,
            //timePicker12Hour: true,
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
                //applyLabel: 'Metronicly',
                fromLabel: 'From',
                toLabel: 'To',
                customRangeLabel: 'Custom Range',
                daysOfWeek: ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'],
                monthNames: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                firstDay: 1
            }
        },
            function (start, end) {
                $('#RangeStartDate').val(start.format('D MMM YYYY'));
                $('#RangeEndDate').val(end.format('D MMM YYYY'));
                $('.reportDateRange span').html(start.format('D MMM YYYY') + ' - ' + end.format('D MMM YYYY'));
            }
        );
        //Set the initial state of the picker label
        $('.reportDateRange span').html(moment().subtract('days', 6).format('D MMM YYYY') + ' - ' + moment().format('D MMM YYYY'));
        // $('#RangeStartDate').val(moment().subtract('days', 6).format('D MMM YYYY'));
        //$('#RangeEndDate').val(moment().format('D MMM YYYY'));
        $('#RangeStartDate').val('18 Jul 2014');   //for testing
        $('#RangeEndDate').val('21 Jul 2014');    //for testing
    }

    function deviceUsageChart() {
        //$("#deviceUsageChart").kendoStockChart({
        $("#deviceUsageChart").kendoChart({
            dataSource: {
                transport: {
                    read: {
                        url: $("#DeviceUsageUrl").val(),
                        data: {
                            StartDate: $("#RangeStartDate").val(),
                            EndDate: $("#RangeEndDate").val(),
                        }
                    }
                }
            },
            theme: "Flat", //Default,Black,BlueOpal,Metro,Silver
            legend: {
                position: "bottom",
                visible: false
            },
            title: {
                text: "Access Grant Data Visualization"
            },
            //dateField: "Date",
            series: [{
                //baseUnit: "fit",
                type: "column",
                name: "Total Events",
                field: "Volume"
            }],
            //navigator: {
            //    categoryAxis: {
            //        baseUnit: "months",
            //    },
            //    series: [{
            //        baseUnit: "fit",
            //        categoryField: "Date",
            //        type: "area",
            //        field: "Volume"
            //    }]
            //},
            valueAxis: {
                title: {
                    text: "Total Event"
                },
                labels: {
                    format: "{0}"
                }
            },
            categoryAxis: {
                field: "Date",
                type: "Date",
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0,
                    format: "{0:dd MMM}"
                }
            },
            tooltip: {
                visible: true
            }

        });
    }

    function individualArrivalChart() {

        var dataArray = $("#frmIndArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var dataSource = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#IndArrivalActivityUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });


        $("#indArrivalChart").kendoStockChart({
            dataSource: dataSource,
            theme: "Flat",
            dateField: "Date",
            seriesDefaults: {
                type: "rangeColumn"
            },
            valueAxis: {
                max: 2100,
                min: 600,
                title: {
                    text: "Time Arrival (24H)"
                },
                labels: {
                    template: "#=kendo.toString(value, '0000')# "//"#= kendo.format('{0:N0}', value) # "
                },
                //labels: {
                //    format: "{0}"
                //}
            }, series: [{
                fromField: "TimeIn",
                toField: "TimeOut"
            }],
            categoryAxis: {
                field: "Date",
                type: "Date",
                baseUnit: "days",
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0,
                    format: "{0:dd MMM}"
                },
                majorGridLines: {
                    visible: false
                }
            },
            tooltip: {
                visible: true,
                template: "#=dataItem.Tooltips#"

            },
            navigator: {
                categoryAxis: {
                    baseUnit: "days",
                    labels: {
                        format: "{0:dd MMM}"
                    }
                },
                series: {
                    type: "line",
                    field: "WorkingHour",
                    labels: {
                        visible: false
                    }
                }
            },
        });
    }

    function allArrivalChart() {
        var isMulti = $('#IsMultiChart').is(":checked");

        if (isMulti) {
            arrivalMultiChart();
        }
        else {
            var cType = $("#SeriesType1").val();
            if (cType == "pie") {
                arrivalPieChart();
            }
            else {
                if ($("#TimeInterval").val() == 0) {
                    arrivalDynamicChart(cType);
                    //arrivalBasicChart(cType);
                }
                else {
                    staffArrivalWithTimeInterval(cType);
                }
            }
        }
    }

    function arrivalPieChart() {
        var dataArray = $("#frmArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var data = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#ArrivalPieChartUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });

        $("#arrivalActivityChart").kendoChart({
            title: {
                text: "Staff Arrival"
            },
            dataSource: data,
            theme: "Flat",
            legend: {
                position: "top",
                visible: true
            },
            chartArea: {
                background: ""
            },
            seriesDefaults: {
                labels: {
                    visible: true,
                    //background: "transparent",
                    template: "#= category #: #= value#%"
                }
            },
            series: [{
                type: "pie",
                field: "ArrSeriesValue",
                categoryField: "ArrSeriesName"
            }],
            tooltip: {
                visible: true,
                template: "${ value }%"
            }
        });


    }

    function arrivalBasicChart(chartType) {
        var dataArray = $("#frmArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var ds = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#ArrivalActivityUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });

        var chartSeries = [];
        chartSeries = getChartSeries(chartSeries, $("#SeriesName1").val(), chartType, $('#IsStack1').is(":checked"));

        $("#arrivalActivityChart").kendoChart({
            title: {
                text: "Staff Arrival"
            },
            chartArea: {
                //width: 200,
                height: 500
            },
            dataSource: ds,
            theme: "Metro",
            legend: {
                position: "top",
                visible: true
            },
            series: chartSeries,
            valueAxis: {
                line: {
                    visible: false
                }
            },
            categoryAxis: {
                field: $("#ChartCategory").val(),
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0
                }
            },
            tooltip: {
                visible: true,
                template: "#= kendo.format('{0:dd MMM yyyy}', category) # <br/>" + "#= series.name #: " + "#= value #"
            }
        });

        $(".k-chart")
        .data("kendoChart")
        .bind("seriesClick", function (e) {
            staffArrivalChartReport(e);
        });
    }

    function arrivalMultiChart() {
        var dataArray = $("#frmArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var ds = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#ArrivalActivityUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });
        var chartSeries = [], chartCategory = "", chartType1 = $("#SeriesType1").val(), chartType2 = $("#SeriesType2").val();

        chartSeries = getChartSeries(chartSeries, $("#SeriesName1").val(), chartType1, $('#IsStack1').is(":checked"));
        chartSeries = getChartSeries(chartSeries, $("#SeriesName2").val(), chartType2, $('#IsStack2').is(":checked"));

        $("#arrivalActivityChart").kendoChart({
            title: {
                text: $("#SeriesName1").find(":selected").text() + " vs " + $("#SeriesName2").find(":selected").text()
            },
            chartArea: {
                //width: 200,
                height: 500
            },
            dataSource: ds,
            theme: "Metro",
            legend: {
                position: "left"
            },
            //seriesDefaults: {
            //    stack: true
            //},
            series: chartSeries,
            valueAxes: [
            {
                title: { text: "No. Staff" }
            }],
            categoryAxis: {
                field: "Date",
                type: "Date",
                baseUnit: "days",
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0,
                    format: "{0:dd MMM}"
                },
                //axisCrossingValues: [0, 100]
            },
            tooltip: {
                visible: true,
                format: "{0}",
                template: "#= kendo.format('{0:dd MMM yyyy}', category) # <br/>" + "#= series.name #: #= value # "
            }
        });

        $(".k-chart")
        .data("kendoChart")
        .bind("seriesClick", function (e) {
            staffArrivalChartReport(e);
        });
    }

    function arrivalDynamicChart(chartType) {
        var dataArray = $("#frmArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var chartCategory = $("#ChartCategory").val();
        var seriesName1 = $("#SeriesName1").val();
        var chartGroup = chartCategory != "CategoryDate" ? "CategoryDate" : "CategoryChart";
        chartCategory = chartCategory == "CategoryDate" ? "CategoryDate" : "CategoryChart";

        var chartDataSource = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#DynamicArrivalActivityUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            },
            sort: {
                field: "Date",
                dir: "asc"
            },
            group: {
                field: chartGroup //"CategoryDate" - if arrival & hour is category
            }
        });

        $("#arrivalActivityChart").kendoChart({
            title: {
                text: "Staff Arrival"
            },
            chartArea: {
                height: 500
            },
            dataSource: chartDataSource,
            theme: "Metro",
            legend: {
                position: "left",
                visible: true
            },
            series: [{
                field: "ChartValue",
                type: $("#SeriesType1").val(),
                stack: $('#IsStack1').is(":checked")
            }],
            categoryAxis: {
                field: chartCategory,//$("#ChartCategory").val() -if arrival & hour is category
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0
                }
            },
            tooltip: {
                visible: true,
                template: " #= series.name # : #= value #"
            }
        });

        $(".k-chart")
        .data("kendoChart")
        .bind("seriesClick", function (e) {
            staffArrivalChartReport(e);
        });
    }

    function getChartSeries(theChartSeries, seriesName, seriesType, isStack) {
        switch (seriesName) {
            case "SeriesArrival":
                theChartSeries.push({ field: "TotalEarly", name: "Early", type: seriesType, stack: isStack });
                theChartSeries.push({ field: "TotalLate", name: "Late", type: seriesType, stack: isStack });
                theChartSeries.push({ field: "TotalAbsence", name: "Absence", type: seriesType, stack: isStack });
                break;
            case "SeriesHour":
                theChartSeries.push({ field: "TotalMore8Hour", name: "> 8 Hour", type: seriesType, stack: isStack });
                theChartSeries.push({ field: "TotalLess8Hour", name: "< 8 Hour", type: seriesType, stack: isStack });
                break;
        }
        return theChartSeries;
    }

    function staffArrivalChartReport(e) {

        var rptType = kendo.format("{0}", e.series.name);
        var rptDate = kendo.format("{0:dd MMM yyyy}", e.category);
        var rptName = 'StaffArrivalReport' + Math.floor((Math.random() * 100) + 1);
        $.ajax({
            url: $("#ArrivalReportUrl").val(),
            data: {
                "reportType": rptType,
                "reportDate": rptDate,
                "reportTime": $("#ArrivalTime").val(),
                "deviceIds": JSON.stringify($("#Devices").val()),
                "deptIds": JSON.stringify($("#Departments").val())
            },
            success: function (data) {
                var win = window.open('', rptName, '_blank');
                win.document.write(data);
            },
            error: function (x, y, z) {
                console.info(x + ' ' + y + ' ' + z);
            }
        });

    }

    function SelectChartOption() {
        var isMulti = $('#IsMultiChart').is(":checked")

        if (isMulti) {
            if ($("#SeriesType1").val() == "pie") {
                $('#SeriesType1').select2('data', { id: "area", text: "Area" });
            }
            $('#SeriesType1').find('[value=pie]').remove();
            $(".rowSecondaryAxis").show();
        }
        else {
            $('#SeriesType1').append('<option value="pie">Pie</option>');
            $(".rowSecondaryAxis").hide();
        }
    }

    function SelectChartStack(e) {
        var isStack = $(e).is(":checked");
        var chart = $("#arrivalActivityChart").data("kendoChart");
        chart.options.series[0].stack = isStack;
        chart.refresh();
    }

    function SelectChartType(e) {
        var chart = $("#arrivalActivityChart").data("kendoChart");
        chart.options.series[0].type = $(e).val();
        chart.refresh();
    }

    function SelectCategory(e) {
        var cat = $(e).val();

        $("#value1").find("option").prop("disabled", false);
        $("#value1 option[value*='" + cat + "']").prop('disabled', true);
    }

    function staffArrivalWithTimeInterval(chartType) {

        var dataArray = $("#frmArrivalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var ds = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#DynamicArrivalActivityUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });
        $("#arrivalActivityChart").kendoChart({
            title: {
                text: "Staff Arrival By Time Interval"
            },
            chartArea: {
                height: 500
            },
            dataSource: ds,
            theme: "Flat",
            legend: {
                position: "left"
            },
            series: [{
                field: "ChartValue",
                type: $("#SeriesType1").val(),
                stack: $('#IsStack1').is(":checked")
            }],
            categoryAxis: {
                field: "CategoryChart",
                labels: {
                    rotation: -45,
                    step: 1,
                    skip: 0
                }
            },
            tooltip: {
                visible: true,
                template: " #= category # : #= value #"
            }
        });
    }

    function intervalChart() {
        var dataArray = $("#frmIntervalChart").serializeArray();
        dataArray.push({ name: 'RangeStartDate', value: $("#RangeStartDate").val() });
        dataArray.push({ name: 'RangeEndDate', value: $("#RangeEndDate").val() });

        var ds = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: $("#IntervalArrivalUrl").val(),
                        data: dataArray,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            },group: {
                field: "CategorySize"
        }
        });

        $("#intervalChart").kendoChart({
            dataSource: ds,
            title: {
                text: "Staff Arrival By Time Interval"
            },
            theme:"flat",
            legend: {
                visible: true
            },
            chartArea: {
                background: ""
            },
            series: [{
                type: "bubble",
                xField: "CategoryDate",
                yField: "CategoryTime",
                sizeField: "CategorySize",
                //categoryField: "CategoryDate"
            }],
            xAxis: {
                line: {
                    visible: false
                }
            },
            yAxis: {
                majorGridLines: {
                    visible: false
                },
                line: {
                    visible: false
                }
            },
            tooltip: {
                visible: true,
                template: "#= value.x #: #= value.size #"
            }
        });
    }

    return {
        init: function () {
            handleVisualization();
        },
        loadStaffArrival: function () {
            loadStaffArrival();
        },
        loadDeviceUsage: function () {
            loadDeviceUsage();
        },
        onViewChart: function (e) {
            switch (e) {
                case 1:
                    deviceUsageChart();
                    break;
                case 2:
                    allArrivalChart();
                    break;
                case 3:
                    individualArrivalChart();
                    break;
                case 4:
                    intervalChart();
                    break;
            }
        },
        loadDateRange: function () {
            loadDateRange();
        },
        onSelectChartOption: function () {
            SelectChartOption();
        },
        onStackable: function (e) {
            SelectChartStack(e);
        },
        onChartType: function (e) {
            SelectChartType(e);
        },
        onSelectCategory: function (e) {
            SelectCategory(e);
        }
    };
}();

