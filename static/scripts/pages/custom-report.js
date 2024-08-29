var FormWizard = function () {

    function onWizardLoad2() {
        //    if (!jQuery().bootstrapWizard) {
        //        return;
        //    }

        //    var form = $('#submit_form');
        //    var error = $('.alert-error', form);
        //    var success = $('.alert-success', form);
        //    form.validate({
        //        doNotHideMessage: true, //this option enables to show the error/success messages on tab switch.
        //        errorElement: 'span', //default input error message container
        //        errorClass: 'validate-inline', // default input error message class
        //        focusInvalid: false,
        //        rules: {
        //            'CustomReport.Name': {
        //                minlength: 3,
        //                required: true
        //            },
        //            'CustomReport.Description': {
        //                minlength: 3,
        //                required: true
        //            },
        //            'GroupFields': {
        //                required: true,
        //                minlength: 1
        //            }
        //        },

        //        errorPlacement: function (error, element) { // render error placement for each input type
        //            if (element.attr("name") == "GroupFields") { // for uniform radio buttons, insert the after the given container
        //                error.addClass("no-left-padding").insertAfter("#form_field_error");
        //            } else {
        //                error.insertAfter(element); // for other inputs, just perform default behavior
        //            }
        //        },

        //        //invalidHandler: function (event, validator) { //display error alert on form submit   
        //        //    success.hide();
        //        //    error.show();
        //        //    App.scrollTo(error, -200);
        //        //},

        //        highlight: function (element) { // hightlight error inputs
        //            $(element)
        //                .closest('.help-inline').removeClass('ok'); // display OK icon
        //            $(element)
        //                .closest('.control-group').removeClass('success').addClass('error'); // set error class to the control group
        //        },

        //        unhighlight: function (element) { // revert the change done by hightlight
        //            $(element)
        //                .closest('.control-group').removeClass('error'); // set error class to the control group
        //        },

        //        success: function (label) {
        //            label.closest('.control-group').removeClass('error').addClass('success');
        //            label.remove(); // remove error label here
        //        },

        //        submitHandler: function (form) {
        //            success.show();
        //            error.hide();
        //            //add here some ajax code to submit your form or just call form.submit() if you want to submit the form without ajax
        //        }

        //    });

        //    // default form wizard
        //    $('#form_wizard_1').bootstrapWizard({
        //        'nextSelector': '.button-next',
        //        'previousSelector': '.button-previous',
        //        onTabClick: function (tab, navigation, index) {
        //            //alert('on tab click disabled');
        //            return false;
        //        },
        //        onNext: function (tab, navigation, index) {
        //            success.hide();
        //            error.hide();

        //            if (form.valid() == false) {
        //                return false;
        //            }

        //            var total = navigation.find('li').length;
        //            var current = index + 1;
        //            // set wizard title
        //            $('.step-title', $('#form_wizard_1')).text('Step ' + (index + 1) + ' of ' + total);
        //            // set done steps
        //            jQuery('li', $('#form_wizard_1')).removeClass("done");
        //            var li_list = navigation.find('li');
        //            for (var i = 0; i < index; i++) {
        //                jQuery(li_list[i]).addClass("done");
        //            }

        //            if (current == 1) {
        //                $('#form_wizard_1').find('.button-previous').hide();
        //            } else {
        //                $('#form_wizard_1').find('.button-previous').show();
        //            }

        //            if (current >= total) {
        //                $('#form_wizard_1').find('.button-next').hide();
        //                $('#form_wizard_1').find('.button-submit').show();
        //            } else {
        //                $('#form_wizard_1').find('.button-next').show();
        //                $('#form_wizard_1').find('.button-submit').hide();
        //            }
        //            App.scrollTo($('.page-title'));
        //        },
        //        onPrevious: function (tab, navigation, index) {
        //            success.hide();
        //            error.hide();

        //            var total = navigation.find('li').length;
        //            var current = index + 1;
        //            // set wizard title
        //            $('.step-title', $('#form_wizard_1')).text('Step ' + (index + 1) + ' of ' + total);
        //            // set done steps
        //            jQuery('li', $('#form_wizard_1')).removeClass("done");
        //            var li_list = navigation.find('li');
        //            for (var i = 0; i < index; i++) {
        //                jQuery(li_list[i]).addClass("done");
        //            }

        //            if (current == 1) {
        //                $('#form_wizard_1').find('.button-previous').hide();
        //            } else {
        //                $('#form_wizard_1').find('.button-previous').show();
        //            }

        //            if (current >= total) {
        //                $('#form_wizard_1').find('.button-next').hide();
        //                $('#form_wizard_1').find('.button-submit').show();
        //            } else {
        //                $('#form_wizard_1').find('.button-next').show();
        //                $('#form_wizard_1').find('.button-submit').hide();
        //            }

        //            App.scrollTo($('.page-title'));
        //        },
        //        onTabShow: function (tab, navigation, index) {
        //            var total = navigation.find('li').length;
        //            var current = index + 1;
        //            var $percent = (current / total) * 100;
        //            $('#form_wizard_1').find('.bar').css({
        //                width: $percent + '%'
        //            });
        //        }
        //    });

        //    $('#form_wizard_1').find('.button-previous').hide();
        //    $('#form_wizard_1 .button-submit').click(function () {
        //        var dataArray = $('#submit_form').serializeArray();
        //        var reportId = $("#CustomReport_Id").val();
        //        //var baseId = $("#CustomReport_BaseType").data("kendoDropDownList").value();
        //        var baseId = $("#CustomReport_BaseType").val();

        //        $.ajax({
        //            type: "POST",
        //            url: urlUpdate,
        //            data: dataArray,
        //            success: function (result) {

        //            }
        //        });

        //        var fieldData = $("#GridFields").data().kendoGrid.dataSource.data();
        //        var jsonField = JSON.stringify(fieldData);

        //        $.ajax({
        //            type: "POST",
        //            url: urlUpdateField,
        //            data: {
        //                fieldDetails: jsonField
        //            },
        //            success: function (result) {
        //                //alert("ok1");
        //            }
        //        });

        //        var sortData = $("#GridSorts").data().kendoGrid.dataSource.data();
        //        var jsonSort = JSON.stringify(sortData);

        //        $.ajax({
        //            type: "POST",
        //            url: urlUpdateSort,
        //            data: {
        //                sortDetails: jsonSort
        //            },
        //            success: function (result) {
        //                //alert("ok2");
        //            }
        //        });

        //        var conditionData = $("#GridConditions").data().kendoGrid.dataSource.data();
        //        var jsonCondition = JSON.stringify(conditionData);

        //        $.ajax({
        //            type: "POST",
        //            url: urlUpdateCondition,
        //            data: {
        //                conditionDetails: jsonCondition
        //            },
        //            success: function (result) {
        //                //alert("ok3");
        //            }
        //        });

        //        $("#listViewReport").data("kendoListView").dataSource.read();
        //        onCancelView();
        //        //showTab("tabReport", "tabEditing");
        //    }).hide();

        //    $("#fieldCheckBox").on("click", function (e) {
        //        var checked = this.checked;
        //        var grid = $('#GridFields').data("kendoGrid");
        //        var datalength = grid.dataSource.data();
        //        for (var i = 0; i < datalength.length; i++) {
        //            var selectedItem = grid.dataSource.data()[i];
        //            selectedItem.set('IsSelected', checked);
        //            if (checked == false && selectedItem.Id != 0) {
        //                $.ajax({
        //                    type: "POST",
        //                    url: urlDeleteField,
        //                    data: {
        //                        id: selectedItem.Id
        //                    },
        //                    success: function (result) {
        //                    }
        //                });
        //            }
        //            //alert(selectedItem.Id);
        //        }
        //    });

        //    $('#GridFields').on('click', '.check_field', function () {
        //        var checked = this.checked;
        //        var grid = $('#GridFields').data("kendoGrid");
        //        var dataItem = grid.dataItem($(this).closest('tr'));
        //        dataItem.set('IsSelected', checked);

        //        if (checked == false && dataItem.Id != 0) {
        //            $.ajax({
        //                type: "POST",
        //                url: urlDeleteField,
        //                data: {
        //                    id: dataItem.Id
        //                },
        //                success: function (result) {
        //                }
        //            });
        //        }

        //        //alert(dataItem.Id);
        //    });

        //    $('#GridSorts').on('click', '.check_asc', function () {
        //        var checked = this.checked;
        //        var grid = $('#GridSorts').data("kendoGrid");
        //        var dataItem = grid.dataItem($(this).closest('tr'));
        //        dataItem.set('IsAscending', checked);
        //    });
    }

    function onEditReport(id) {
        onCancelView();
        $(".k-cancel-button").click();
        var edit = "#editTemp" + id;
        var view = "#viewTemp" + id;
        $.get("/Report/CustomReport/Edit/" + id, function (data) {
            $(edit).html(data);
            onWizardLoad();
        });
        $(edit).show();
        $(view).hide();
    }

    function onCreateReport() {
        onCancelView();
        $.get("/Report/CustomReport/Create", function (data) {
            $('#addTemp').html(data);
            onWizardLoad();
        });
        $('#addTemp').show();
    }

    function onCancelView() {
        $('#addTemp').hide();
        $('#addTemp').html('');
        $('div[id^="editTemp"]').html('');
        $('div[id^="editTemp"]').hide();
        $('div[id^="viewTemp"]').show();
    }

    function onWizardLoad() {
        $('.selectCustom').select2({
            placeholder: "Select...",
            allowClear: true
        });

        $('.selectBaseType').select2({
            placeholder: "Select...",
            allowClear: true
        }).on("change", function (e) {
            $("#GridFields").data("kendoGrid").dataSource.read();
        });

        if (!jQuery().bootstrapWizard) {
            return;
        }

        var form = $('#submit_form');
        var error = $('.alert-error', form);
        var success = $('.alert-success', form);
        form.validate({
            doNotHideMessage: true, //this option enables to show the error/success messages on tab switch.
            errorElement: 'span', //default input error message container
            errorClass: 'validate-inline', // default input error message class
            focusInvalid: false,
            rules: {
                'CustomReport.Name': {
                    minlength: 3,
                    required: true
                },
                'CustomReport.Description': {
                    minlength: 3,
                    required: true
                },
                'GroupFields': {
                    required: true,
                    minlength: 1
                }
            },

            errorPlacement: function (error, element) { // render error placement for each input type
                if (element.attr("name") == "GroupFields") { // for uniform radio buttons, insert the after the given container
                    error.addClass("no-left-padding").insertAfter("#form_field_error");
                } else {
                    error.insertAfter(element); // for other inputs, just perform default behavior
                }
            },

            //invalidHandler: function (event, validator) { //display error alert on form submit   
            //    success.hide();
            //    error.show();
            //    App.scrollTo(error, -200);
            //},

            highlight: function (element) { // hightlight error inputs
                $(element)
                    .closest('.help-inline').removeClass('ok'); // display OK icon
                $(element)
                    .closest('.control-group').removeClass('success').addClass('error'); // set error class to the control group
            },

            unhighlight: function (element) { // revert the change done by hightlight
                $(element)
                    .closest('.control-group').removeClass('error'); // set error class to the control group
            },

            success: function (label) {
                label.closest('.control-group').removeClass('error').addClass('success');
                label.remove(); // remove error label here
            },

            submitHandler: function (form) {
                success.show();
                error.hide();
                //add here some ajax code to submit your form or just call form.submit() if you want to submit the form without ajax
            }

        });

        var handleTitle = function (tab, navigation, index) {
            var total = navigation.find('li').length;
            var current = index + 1;
            // set wizard title
            $('.step-title', $('#form_wizard_1')).text('Step ' + (index + 1) + ' of ' + total);
            // set done steps
            jQuery('li', $('#form_wizard_1')).removeClass("done");
            var li_list = navigation.find('li');
            for (var i = 0; i < index; i++) {
                jQuery(li_list[i]).addClass("done");
            }

            if (current == 1) {
                $('#form_wizard_1').find('.button-previous').hide();
            } else {
                $('#form_wizard_1').find('.button-previous').show();
            }

            if (current >= total) {
                $('#form_wizard_1').find('.button-next').hide();
                $('#form_wizard_1').find('.button-submit').show();
                //displayConfirm();
            } else {
                $('#form_wizard_1').find('.button-next').show();
                $('#form_wizard_1').find('.button-submit').hide();
            }
            Metronic.scrollTo($('.page-title'));
        }


        // default form wizard
        $('#form_wizard_1').bootstrapWizard({
            'nextSelector': '.button-next',
            'previousSelector': '.button-previous',
            onTabClick: function (tab, navigation, index, clickedIndex) {
                success.hide();
                error.hide();
                if (form.valid() == false) {
                    return false;
                }
                handleTitle(tab, navigation, clickedIndex);
            },
            onNext: function (tab, navigation, index) {
                success.hide();
                error.hide();

                if (form.valid() == false) {
                    return false;
                }

                handleTitle(tab, navigation, index);
            },
            onPrevious: function (tab, navigation, index) {
                success.hide();
                error.hide();

                handleTitle(tab, navigation, index);
            },
            onTabShow: function (tab, navigation, index) {
                var total = navigation.find('li').length;
                var current = index + 1;
                var $percent = (current / total) * 100;
                $('#form_wizard_1').find('.progress-bar').css({
                    width: $percent + '%'
                });
            }
        });

        $('#form_wizard_1').find('.button-previous').hide();

        $('#form_wizard_1 .button-submit').click(function () {
            var dataArray = $('#submit_form').serializeArray();
            var reportId = $("#CustomReport_Id").val();
            var baseId = $("#CustomReport_BaseType").val();

            $.ajax({
                type: "POST",
                url: urlUpdate,
                data: dataArray,
                success: function (result) {

                }
            });

            var fieldData = $("#GridFields").data().kendoGrid.dataSource.data();
            var jsonField = JSON.stringify(fieldData);
            var sortData = $("#GridSorts").data().kendoGrid.dataSource.data();
            var jsonSort = JSON.stringify(sortData);
            var conditionData = $("#GridConditions").data().kendoGrid.dataSource.data();
            var jsonCondition = JSON.stringify(conditionData);

            $.ajax({
                type: "POST",
                url: urlUpdateFieldSortCondition, //"/Report/CustomReport/UpdateFieldSortCondition/",
                data: {
                    fields: jsonField,
                    sorts: jsonSort,
                    conditions: jsonCondition
                },
                success: function (result) {
                }
            });

            $("#listViewReport").data("kendoListView").dataSource.read();
            onCancelView();
        }).hide();

        $("#fieldCheckBox").on("click", function (e) {
            var checked = this.checked;
            var grid = $('#GridFields').data("kendoGrid");
            var datalength = grid.dataSource.data();
            for (var i = 0; i < datalength.length; i++) {
                var selectedItem = grid.dataSource.data()[i];
                selectedItem.set('IsSelected', checked);
                if (checked == false && selectedItem.Id != 0) {
                    $.ajax({
                        type: "POST",
                        url: urlDeleteField,
                        data: {
                            id: selectedItem.Id
                        },
                        success: function (result) {
                        }
                    });
                }
                //alert(selectedItem.Id);
            }
        });

        $('#GridFields').on('click', '.check_field', function () {
            var checked = this.checked;
            var grid = $('#GridFields').data("kendoGrid");
            var dataItem = grid.dataItem($(this).closest('tr'));
            dataItem.set('IsSelected', checked);

            if (checked == false && dataItem.Id != 0) {
                $.ajax({
                    type: "POST",
                    url: urlDeleteField,
                    data: {
                        id: dataItem.Id
                    },
                    success: function (result) {
                    }
                });
            }

            //alert(dataItem.Id);
        });

        $('#GridSorts').on('click', '.check_asc', function () {
            var checked = this.checked;
            var grid = $('#GridSorts').data("kendoGrid");
            var dataItem = grid.dataItem($(this).closest('tr'));
            dataItem.set('IsAscending', checked);
        });
    }

    function onGenerateReport(id) {
        //var url = "/Report/CustomReport/GenerateReport/" + id;
        var url = urlViewReport + "/" + id;
        console.log(url);
        $.ajax({
            type: "POST",
            url: url,
            success: function (data) {
                var win = window.open('', 'CustomReport', '_blank');
                win.document.write(data);
            }
        })
    }

    return {
        init: function () {
            FormWizard();
        },
        createReport: function () {
            onCreateReport();
        },
        editReport: function (e) {
            onEditReport(e);
        },
        cancelView: function () {
            onCancelView();
        },
        generateReport: function (e) {
            onGenerateReport(e);
        }
    };

}();