var FormWizard = function () {

    return {
        //main function to initiate the module
        init: function () {
            if (!jQuery().bootstrapWizard) {
                return;
            }

            var formNotification = $('#submit_form');
            var error = $('.alert-error', formNotification);
            var success = $('.alert-success', formNotification);

            // default form wizard
            $('#form_wizard_1').bootstrapWizard({
                'nextSelector': '.button-next',
                'previousSelector': '.button-previous',
                onTabClick: function (tab, navigation, index) {                    
                    return false;
                },
                onNext: function (tab, navigation, index) {
                    var total = navigation.find('li').length;
                    var current = index + 1;
                    if (current == 2) {
                        var result = displayEventTypeDevices();
                        if (result == false) {
                            $('#errorDiv').html('Please choose one of the Event');
                            error.show();
                            return false;
                        } else {
                            error.hide();
                        }
                    }
                    else if (current == 3) {
                        checkTotalDevice();
                        if (totalDevice < 1) {
                            $('#errorDiv').html('Please select at least one device');
                            error.show();
                            return false;
                        }                        
                    }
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
                    } else {
                        $('#form_wizard_1').find('.button-next').show();
                        $('#form_wizard_1').find('.button-submit').hide();
                    }
                    Metronic.scrollTo($('.page-title'));
                },
                onPrevious: function (tab, navigation, index) {
                    var total = navigation.find('li').length;
                    var current = index + 1;
                    error.hide();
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
                    } else {
                        $('#form_wizard_1').find('.button-next').show();
                        $('#form_wizard_1').find('.button-submit').hide();
                    }

                    Metronic.scrollTo($('.page-title'));
                },
                onTabShow: function (tab, navigation, index) {
                    var total = navigation.find('li').length;
                    var current = index + 1;
                    var $percent = (current / total) * 100;
                    $('#form_wizard_1').find('.bar').css({
                        width: $percent + '%'
                    });
                }
            });

            $('#form_wizard_1').find('.button-previous').hide();
            $('#form_wizard_1 .button-submit').click(function () {
                //var result = displaySelectedDevices();
                //if (result == false) {
                checkTotalSchedule();
                if (totalSchedule == false) {
                    $('#errorDiv').html('Please select schedule for each device');
                    error.show();
                    return false;
                } else {
                    error.hide();
                    saveNotification();
                }
            }).hide();

            $('#GridDevices').on('click', '.check_row', function () {
                var checked = this.checked;
                var grid = $('#GridDevices').data("kendoGrid");
                var selectItem = grid.dataItem($(this).closest('tr'));
                selectItem.set('IsSelected', checked);
                if (checked == false) {
                    $("#masterDeviceCheckBox").attr('checked', false);
                }
            });

            $("#masterDeviceCheckBox").on("click", function (e) {
                var checked = this.checked;
                var grid = $('#GridDevices').data("kendoGrid");
                var datalength = grid.dataSource.data();
                for (var i = 0; i < datalength.length; i++) {
                    var selectedItem = grid.dataSource.data()[i];
                    selectedItem.set('IsSelected', checked);
                }
            });
        }

    };

}();