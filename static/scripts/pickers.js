var ComponentsPickers = function () {

    var handleDatetimePicker = function () {

        var dateNow = new Date();
        //alert(dateNow)
        var start_date = new Date(new Date().setHours(0, 0, 0));
        //alert(start_date)

        var dt_digit = function (x) {
            return ("0" + x).slice(-2);
        }

        $(".start_datetime").find('input').val(start_date.getFullYear() + "-" + dt_digit(start_date.getMonth()+1) + "-" + dt_digit(start_date.getDate()) + " " + dt_digit(start_date.getHours()) + ":" + dt_digit(start_date.getMinutes()));
        $(".end_datetime").find('input').val(dateNow.getFullYear() + "-" + (dt_digit(dateNow.getMonth()+1)) + "-" + dt_digit(dateNow.getDate()) + " " + dt_digit(dateNow.getHours()) + ":" + dt_digit(dateNow.getMinutes()));

        $(".start_datetime").datetimepicker({
            autoclose: true,
            isRTL: Metronic.isRTL(),
            pickerPosition: (Metronic.isRTL() ? "bottom-right" : "bottom-left"),
            todayBtn: true,
            initialDate: start_date
        });

        $(".end_datetime").datetimepicker({
            autoclose: true,
            isRTL: Metronic.isRTL(),
            pickerPosition: (Metronic.isRTL() ? "bottom-right" : "bottom-left"),
            todayBtn: true,
            initialDate: dateNow
        });
    }

    return {
        init: function () {
            handleDatetimePicker();
        }
    };

}();