var ComponentsFormTools = function () {

    var hanldePanelBar = function () {

        $("#leftBar").kendoPanelBar({
            expandMode: "single"
        });

    }

    var handleSpinners = function () {
        $('#spnControlWidth').spinner({ value: 100, step: 1, min: 0, max: 1920 });
        $('#spnControlHeight').spinner({ value: 100, step: 1, min: 0, max: 1080 });
        $('#spnFontSz').spinner({ value: 14, step: 1, min: 5, max: 80 });
        $('#spnCardWidth').spinner({ value: 331, step: 1, min: 0, max: 1920 });
        $('#spnCardHeight').spinner({ value: 211, step: 1, min: 0, max: 1080 });
    }

    var handleSplitter = function () {
        $("#vertical").kendoSplitter({
            orientation: "vertical",
            panes: [
                { collapsible: false },
                //{ collapsible: false, size: "100px" },
                { collapsible: false, resizable: false, size: "50px" }
            ]
        });

        $("#horizontal").kendoSplitter({
            panes: [
                { collapsible: true, size: "130px" },
                { collapsible: false },
                { collapsible: true, size: "20%" }
            ]
        });
    }

    var handleBootstrapSelect = function () {
        $('.bs-select').selectpicker({
            iconBase: 'fa',
            tickIcon: 'fa-check'
        });
    }

    var handleFontSelect = function () {
        controllerUrl = $('#hidControllerUrl').val();       
        $.ajax({
            type: "POST",
            contentType: "application/json; charset=utf-8",
            url: controllerUrl + "/GetFonts",
            data: "{}",
            dataType: "json",
            success: function (Result) {
                $.each(Result, function (index,value) {
                    $("#selFontFace").append($("<option></option>").val(value).html(value));
                });
            },
            error: function (Result) {
                alert("Error");
            }
        });
    }

    
    
    

    $(".txtStyle").click(function()
    {        
        var styleVal = $(this).val() == "on"? "True":"False";
        //alert($(this).closest(".input-group").find(".form-control").val(styleVal));  //.text($(this).val());
    });

    


    return {
        //main function to initiate the module
        init: function () {
          //  handleUniform();
            handleSpinners();
            handleSplitter();
            handleBootstrapSelect();
            hanldePanelBar();
            handleFontSelect();            
        }
    };



}();