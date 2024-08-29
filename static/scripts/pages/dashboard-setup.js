var dashboardSetup = function () {

    var handleDashboardSetup = function () {
        $('.widget-switch').on('switchChange.bootstrapSwitch', function (event, state) {
            var id = this.value;
            $.ajax({
                type: "POST",
                url: urlShowOption,
                data: { id: id, state: state },
                success: function (data) {

                },
                error: function (data, errorThrown) {
                }
            });
        });
    };

    function saveUserActivity() {
        var dataArray = $('#frmUserActivity').serialize();
        $.ajax({
            type: "POST",
            url: urlSaveUA,
            data: dataArray,
            success: function (data) {
                bootbox.alert("Successfully save!").find("div.modal-dialog").addClass("modal-sm");
            },
            error: function (data, errorThrown) {
                alert('request failed :' + errorThrown);
            }
        });
    }

    function loadUserActivityWidget() {
        $('.userActivitySequenceSpinner').spinner({ min: 1, max: 10 });
        $('.userActivityRefreshSpinner').spinner({ min: 0, max: 1000 });
        $('.userActivityRowSpinner').spinner({ min: 1, max: 10 });
        $('.userActivityCountSpinner').spinner({ min: 1, max: 20 });
        $('.userActivityWidthSpinner').spinner({ min: 1, max: 12 });


    }

    return {
        init: function () {
            handleDashboardSetup();
        },
        saveUserActivity: function () {
            saveUserActivity();
        },
        loadUserActivityWidget: function () {
            loadUserActivityWidget();
        }
    };
}();

