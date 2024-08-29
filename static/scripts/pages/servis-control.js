var ServiceControl = function () {

    var getStatus = function () {

        $.ajax({
            type: "POST",
            url: 'ServiceControl/GetServiceStatus',            
            success: function (result) {
                $('#serviceStatus').html(result);
                showButton(result);
            },
            error: function () {
                alert("error");
            }
        });
    }

    var executeService = function (cmd) {

        $.ajax({
            type: "POST",
            url: 'ServiceControl/ExecuteService',
            data: {command: cmd},
            success: function (result) {
                $('#serviceStatus').html(result);
                showButton(result);
            },
            error: function () {
                alert("error");
            }
        });

    }

    $('#btnStartService').click(function () {
        
      //  $("#serviceStatus").html('<img src=' + $("#barLoaderGif").val() + ') />');
        executeService('RestartWorker');
    });

    $('#btnStopService').click(function () {
      //  $("#serviceStatus").html('<img src=' + $("#barLoaderGif").val() + ') />');
        executeService('StopWorker');

    });

    var showButton = function (status) {

        switch (status) {
            case "Running":
                $('#btnStopService').show(); 
                $("#btnStartService").hide();
                break;
            case "Stopped":
                $('#btnStopService').hide();
                $("#btnStartService").show();
                break;
            //case "pre":
            //    $('#btnStopService').hide(); 
            //    $("#btnStartService").hide();
            default:

        }

    }
    



    return {
        getStatus: function () {
            //showButton("pre");
            getStatus();
        },

        executeService: function (c) {
            executeService(c);
        },

    };
}();