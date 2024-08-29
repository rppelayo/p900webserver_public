var dataImport = function () {

    function onLoadDataImport() {
        $(".dataImportCombobox").select2({
            placeholder: "Select...",
            allowClear: true
        });

        $(".dataImportSpinner").spinner({ min: 0, max: 1000 });

        $('#DataConfiguration_FileOption').change(function () {
            if (this.value == "Local") {
                $("#fileOption1").show();
                $("#fileOption2").hide();
            }
            else {
                $("#fileOption1").hide();
                $("#fileOption2").show();
            }
        }).change();

        $('#DataImportTask_ImportType').change(function () {
            if (this.value == "CardholderImport") {
                $("#moreDetails").show();
            }
            else {
                $("#moreDetails").hide();
            }
        }).change();

        handleWizard();

        $('INPUT[type="file"]').change(function () {
            if (this.value != "") {
                var ext = this.value.match(/\.(.+)$/)[1];
                switch (ext) {
                    case 'xls':
                    case 'xlsx':
                        $(".divNotXls").hide();
                        break;
                    default:
                        $(".divNotXls").show();
                        break;
                }
            }
            else {
                $(".divNotXls").show();
            }
        });

        if ($(".fileinput-filename").text() != "") {
            var ext = $(".fileinput-filename").text().match(/\.(.+)$/)[1];
            switch (ext) {
                case 'xls':
                case 'xlsx':
                    $(".divNotXls").hide();
                    break;
                default:
                    $(".divNotXls").show();
                    break;
            }
        }
    }

    function handleWizard() {
        if (!jQuery().bootstrapWizard) {
            return;
        }

        function format(state) {
            if (!state.id) return state.text; // optgroup
            return "<img class='flag' src='../../assets/global/img/flags/" + state.id.toLowerCase() + ".png'/>&nbsp;&nbsp;" + state.text;
        }

        var form = $('#submit_form');
        var error = $('.alert-danger', form);
        var success = $('.alert-success', form);

        form.validate({
            doNotHideMessage: true, //this option enables to show the error/success messages on tab switch.
            errorElement: 'span', //default input error message container
            errorClass: 'help-block', // default input error message class
            focusInvalid: false, // do not focus the last invalid input
            rules: {
                'DataImportTask.Name': {
                    minlength: 3,
                    required: true
                },
                'DataImportTask.Description': {
                    minlength: 3,
                    required: true
                },
                'DataImportTask.Separator': {
                    required: true
                }
            },

            errorPlacement: function (error, element) { // render error placement for each input type
                error.insertAfter(element);
            },

            invalidHandler: function (event, validator) { //display error alert on form submit   
                success.hide();
                error.show();
                Metronic.scrollTo(error, -200);
            },

            highlight: function (element) { // hightlight error inputs
                $(element)
                    .closest('.form-group').removeClass('has-success').addClass('has-error'); // set error class to the control group
            },

            unhighlight: function (element) { // revert the change done by hightlight
                $(element)
                    .closest('.form-group').removeClass('has-error'); // set error class to the control group
            },

            success: function (label) {
                label
                    .addClass('valid') // mark the current input as valid and display OK icon
                    .closest('.form-group').removeClass('has-error').addClass('has-success'); // set success class to the control group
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

                if (checkFile() == false) {
                    error.show();
                    return false;
                }

                proceedStep2();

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
            var dataArray = $("#submit_form").serializeArray();
            var fieldData = $("#GridFilter").data().kendoGrid.dataSource.data();
            var jsonField = JSON.stringify(fieldData);

            dataArray.push({ name: 'DataImportTask.Mappings', value: jsonField });

            $.ajax({
                type: "POST",
                url: urlSaveField,
                data: dataArray,
                success: function () {
                    $(".btn-wizard-close").click();
                },
                error: function () {
                }
            });

            $("#listViewImport").data("kendoListView").dataSource.read();
        }).hide();
    }

    function checkFile() {
        var filename;
        if ($("#DataConfiguration_FileOption").val() == "Local") {
            filename = $('.fileinput-filename').text();
        }
        else {
            filename = $("#DataImportTask_FileName").val();
        }
        if (filename != "") {
            return true;
        }
        else {
            return false;
        }
    }

    function proceedStep2() {
        var fileVal = $("#UploadFile").val();

        if (fileVal != "") {
            var file_data = $("#UploadFile").prop("files")[0];
            var form_data = new FormData();
            form_data.append("csvFile", file_data);
            $.ajax({
                url: urlReadFile,
                dataType: 'script',
                cache: false,
                contentType: false,
                processData: false,
                data: form_data,
                type: 'post',
                success: function () {
                    //alert('success');
                }
            });
        }

        var data = $("#submit_form").serializeArray();
        var ds = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        type: "POST",
                        url: urlReadForm,
                        data: data,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            },
            schema: {
                model: {
                    fields: {
                        Name: { editable: false, nullable: true },
                        CardholderDataImportFieldName: { nullable: true },
                    }
                }
            }
        });

        $("#GridFilter").kendoGrid({
            dataSource: ds,
            height: 400,
            columns: [
                { field: "Name", title: "Name" },
                {
                    field: "CardholderDataImportFieldName", title: "Field", editor: importFieldEditor,
                    values: [{ "value": 0, "text": "NotImport" },
                                { "value": 1, "text": "CardholderNo" },
                                { "value": 2, "text": "FirstName" },
                                { "value": 3, "text": "LastName" },
                                { "value": 4, "text": "Department" },
                                { "value": 5, "text": "CardId" },
                                { "value": 6, "text": "UAG" },
                                { "value": 7, "text": "StartDate" },
                                { "value": 8, "text": "ExpiryDate" }]
                }
            ],
            editable: true
        });
    }

    function importFieldEditor(container, options) {

        var listDataSource = new kendo.data.DataSource({
            transport: {
                read: function (options) {
                    $.ajax({
                        url: urlImportField,
                        dataType: 'json',
                        success: function (data) {
                            options.success(data);
                        }
                    });
                }
            }
        });

        $("<input data-bind='value:CardholderDataImportFieldName' />")
                     .appendTo(container)
                     .kendoDropDownList({
                         dataSource: listDataSource,
                         dataTextField: "Text",
                         dataValueField: "Value",
                         selectedIndex: 0,
                         template: "<span data-id='${data.Value}'>${data.Text}</span>",
                     });


    }

    function addImport() {
        $.get(urlCreate, function (data) {
            $('#dataImportModal').html(data);
        });
        $('#dataImportModal').modal('show');
    }

    function editImport(id) {
        $.get(urlEdit + "/" + id, function (data) {
            $('#dataImportModal').html(data);
        });
        $('#dataImportModal').modal('show');
    }

    function ImportTypeChange() {
        var dataItem = $("#DataImportTask_ImportType").val();
        if (dataItem == "CardholderImport") {
            $("#moreDetails").show();
        }
        else {
            $("#moreDetails").hide();
        }
    }

    function deleteDataImport(id) {
        bootbox.dialog({
            message: "This Data Import Task will be permanently deleted and cannot be recovered!<br/>Are you sure?",
            title: "Deleting",
            buttons: {
                danger: {
                    label: "Delete",
                    className: "btn-danger",
                    callback: function () {
                        $.ajax({
                            type: "POST",
                            url: urlDelete + '/' + id,
                            success: function (result) {
                                $("#listViewImport").data("kendoListView").dataSource.read();
                            }
                        });
                    }
                },
                main: {
                    label: "Cancel",
                    className: "btn-default"
                }
            }
        });
    }

    function runImport(id) {
        $('#modalRunTask').modal('show');
        $('#newFileRow').hide();
        $('#btnRunTask').click(function () {
            Metronic.blockUI({
                target: '#modalRunTask',
                boxed: true,
                message: 'Processing...',
                textOnly: true
            });

            $.ajax({
                type: "POST",
                url: urlRunTask + '/' + id,
                success: function (result) {
                    Metronic.unblockUI('#modalRunTask');
                    setTimeout(function () {
                        $("#btnDismiss").click();
                    }, 600);

                }
            });
        });

    }

    function generateImport(id) {
        var url = urlGenerateImport + '/' + id;
        $.ajax({
            type: "POST",
            url: url,
            success: function (data) {
                var win = window.open('', 'DataImportTask', '_blank');
                win.document.write(data);
            }
        });
    }

    function selectNewFileThenImport(id) {
        $('#modalRunTask').modal('show');
        $('#newFileRow').show();

        $('#NewFileOption').change(function () {
            if (this.value == "Local") {
                $("#newFileOption1").show();
                $("#newFileOption2").hide();
            }
            else {
                $("#newFileOption1").hide();
                $("#newFileOption2").show();
            }
        }).change();


        $('#btnRunTask').click(function () {
            Metronic.blockUI({
                target: '#modalRunTask',
                boxed: true,
                message: 'Processing...',
                textOnly: true
            });

            //upload file and run
            var fileVal = $("#UploadFile").val();

            if (fileVal != "") {
                var file_data = $("#UploadFile").prop("files")[0];
                var form_data = new FormData();
                form_data.append("csvFile", file_data);
                $.ajax({
                    url: urlReadFile,
                    dataType: 'script',
                    cache: false,
                    contentType: false,
                    processData: false,
                    data: form_data,
                    type: 'post',
                    success: function () {
                        $.ajax({
                            type: "POST",
                            url: urlRunWithNewFile + '/' + id,
                            success: function (result) {
                                Metronic.unblockUI('#modalRunTask');
                                setTimeout(function () {
                                    $("#btnDismiss").click();
                                }, 600);

                            }
                        });
                    }
                });

                
            }
        });
    }

    return {
        init: function () {
            dataImport();
        },
        addImport: function () {
            addImport();
        },
        editImport: function (id) {
            editImport(id);
        },
        onLoadDataImport: function () {
            onLoadDataImport();
        },
        importTypeChange: function () {
            ImportTypeChange();
        },
        deleteImport: function (id) {
            deleteDataImport(id);
        },
        runImport: function (id) {
            runImport(id);
        },
        onGenerateImport: function (id) {
            generateImport(id);
        },
        selectNewFileThenImport: function (id) {
            selectNewFileThenImport(id);
        }


    };

}();