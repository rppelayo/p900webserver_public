var handleCardholder = function () {

    function detailInit(e) {
        var detailRow = e.detailRow;
        var cid = e.data.Id;
        var divId = "#detail_" + cid;

        detailRow.find(".tabstrip").kendoTabStrip({
            animation: {
                open: { effects: "fadeIn" }
            }
        });

        $.get($("#detail-grid-cardholder-url").val() + '/' + cid, function (data) {
            detailRow.find('.tab_cardholder').html(data);
        });

        detailRow.find(".tab_card").kendoGrid({
            dataSource: {
                type: "json",
                transport: {
                    read: {
                        url: $("#card-grid-cardholder-url").val(),
                        data: function () {
                            return {
                                cardholderId: e.data.Id
                            };
                        },
                        dataType: "json"
                    }
                },
                schema: {
                    model: {
                        id: "CardId",
                        fields: {
                            CardId: { editable: false },
                            StartDatetime: { type: "date", nullable: true },
                            ExpiredDatetime: { type: "date", nullable: true }
                        }
                    }
                }
            },
            pageable: false,
            columns: [
            { field: "Status" },
            { field: "CardId", title: "Card Id" },
                { field: "StartDatetime", format: "{0:dd/MM/yyyy}", title: "Start Date" },
                { field: "ExpiredDatetime", format: "{0:dd/MM/yyyy}", title: "Expiry Date" },
                { field: "sUAG1", title: "UAG1", template: "<span class='label bg-green-meadow'>#= sUAG1 == null? '-' :  sUAG1 # </span>" },
                { field: "sUAG2", title: "UAG2", template: "<span class='label bg-green-seagreen'>#= sUAG2 == null? '-' :  sUAG2 # </span>" },
                { field: "sUAG3", title: "UAG3", template: "<span class='label bg-green-haze'>#= sUAG3 == null? '-' :  sUAG3 # </span>" },
                { field: "sUAG4", title: "UAG4", template: "<span class='label bg-green-jungle'>#= sUAG4 == null? '-' :  sUAG4 # </span>" },
                { field: "Id", title: "Action", template: "<span class='btn btn-sm blue-hoki' onclick='handleCardholder.downloadSingleCard(#=Id#)'><i class='fa fa-download'></i></span>&nbsp;<span class='btn btn-sm blue-hoki' onclick='handleCardholder.printCard(#=Id#, #=CardholderId#)'><i class='fa fa-print'></i></span>", width: "100px" }
            ]
        });

    }

    function loadGridCardholder() {
        $("#GridCardholder").kendoGrid({
            dataSource: {
                type: "aspnetmvc-ajax",
                filter: [],
                serverPaging: true,
                serverSorting: true,
                serverFiltering: true,
                serverGrouping: true,
                serverAggregates: true,
                pageSize: 10,
                transport: {
                    read: {
                        url: $("#read-grid-cardholder-url").val(),
                        data: GetTxtSearch,
                        dataType: "json"
                    }
                },
                schema: { data: "Data", total: "Total", errors: "Errors" }
            },
            rowTemplate: kendo.template($("#rowTemplate").html()),
            detailTemplate: kendo.template($("#detailTemplate").html()),
            detailInit: detailInit,
            pageable: true,
            columns: [
                { field: "Id", title: "&nbsp;" }
            ]
        });
    }

    function GetTxtSearch() {
        var searchBy = $("#SearchBy").val();
        var txt = $("#txtSearch").val();
        var userId = $("#hUserId").val();
        var sortBy = $("#cboSortBy").val();
        var sortOpt = $('input[name="sortOpt"]:checked').val();
        if (sortBy != "") {
            sortBy = sortBy + " " + sortOpt;
        }

        return {
            searchBy: searchBy,
            searchTxt: txt,
            userId: userId,
            sortBy: sortBy
        };
    }

    function addCard() {
        var listView = $("#listViewCard").data("kendoListView");
        listView.add();     
    }

    function deleteCard(id) {
        bootbox.dialog({
            message: "This Card will be deleted!<br/>Are you sure?",
            title: "Deleting Card",
            buttons: {
                danger: {
                    label: "Delete",
                    className: "btn-danger",
                    callback: function () {
                        $.ajax({
                            type: "POST",
                            url: $("#delete-card-url").val() + '/' + id,
                            success: function () {
                                $("#listViewCard").data("kendoListView").dataSource.read();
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

    function deleteCardholder(id) {
        bootbox.dialog({
            message: "This Cardholder will be deleted!<br/>Are you sure?",
            title: "Deleting Cardholder",
            buttons: {
                danger: {
                    label: "Delete",
                    className: "btn-danger",
                    callback: function () {
                        $.ajax({
                            type: "POST",
                            url: $("#delete-cardholder-url").val() + '/' + id,
                            success: function () {
                                $("#GridCardholder").data("kendoGrid").dataSource.read();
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

    function onCardGridDataBound(e) {
    }

    function onError(args) {
        if (args.errors) {
            var listView = $("#listViewCard").data("kendoListView");
            listView.one("dataBinding", function (e) {
                e.preventDefault();
            });

            var message = '';
            for (var error in args.errors) {
                message += args.errors[error].errors + "\n";

            }
            $("#card-form-error-block-message").text(message);
            $("#card-form-error-block").show();
        }
    }


    function onEditCard(e) {

        $("#cardTabs").on("click", "li a", function () {
            if ($(this).parent().attr("id") == "readerAccessTab") {
                $("#AccessRightsGrid").data("kendoGrid").dataSource.read();
            }
            //$(this).find("a").text()
            //$("#AccessRightsGrid").data("kendoGrid").dataSource.read();
        });

        $("#card-form-error-block").hide();

        if (e.model.isNew()) {
            var cid = $("#Cardholder_Id").val();
            e.model.set("CardholderId", cid);
            e.model.set("Status", "Normal");
        }

        CheckboxSwitch.init();

        $(".cardCombobox").select2({
            placeholder: "Select...",
            allowClear: true
        });

        $('.cardSpinner').spinner({ min: 0, max: 1000 });

        $.get($("#individual-reader-selection-url").val(), function (result) {
            if (result) {
                $('#UAG4').prop('disabled', true);
            } else {
                $("#readerAccessTab").hide();
            }
        });


        $(".cardDatetime").datepicker({
            autoclose: true,
            format: 'dd M yyyy',
            clearBtn: true
        });


        $('.hiddenCheckBox').trigger('change');

        e.model.dirty = true;

    }



    function leftPad(nr, n, str) {
        return Array(n - String(nr).length + 1).join(str || '0') + nr;
    }

    $(document).on("click", "#cardDisplayFormatSelection ul li", function () {

        var selection = $(this).children().text();
        var cardId = $("#CardId").val();
        if (selection == "Hex") {
            $("#CardId").val(leftPad(parseInt(cardId).toString(16).toUpperCase(), 16));
        } else if (selection == "Decimal") {
            $("#CardId").val(parseInt(cardId, 16));
        }
    });




    function onEditCardholder() {
        CheckboxSwitch.init();
        $('.hiddenCheckBox').trigger('change');

        var listView = $("#listViewCard").data("kendoListView");
        listView.bind("save", function (e) {
            if (this.dataSource.hasChanges()) {
                e.preventDefault();
                this.dataSource.sync();
            }
        });

        $("#cardholderPhoto").kendoUpload({
            async: {
                saveUrl: $("#upload-pic-url").val(),
                autoUpload: false
            },
            multiple: false,
            select: function () {
                $(".k-upload-files.k-reset").find(".k-file.k-file-success").remove();
            }
        });

        if ($("#Cardholder_Id").val() == 0) {
            $('#newCardholderDiv').show();          
            $('#existCardholderDiv').hide();
        }
        else {
            $('#newCardholderDiv').hide();
            $('#existCardholderDiv').show();
        }


        $(".cardholderCombobox").select2({
            placeholder: "Select...",
            allowClear: true
        });

        $(".cardholderDatetime").datepicker({
            autoclose: true,
            format: 'dd/mm/yyyy'
        });

        $('.cardholderSpinner').spinner({ min: 0, max: 1000 });
    }

    function onSaveCardholder(saveType) {
               
        var validator = $("#hasValidation").kendoValidator().data("kendoValidator");
        if (!validator.validate()) {
            e.preventDefault();
        }
        else {
            $(".k-upload-selected").click();

            var dataArray = $('#cardholder_form').serialize();

            $.ajax({
                type: "POST",
                url: $("#update-cardholder-url").val(),
                data: dataArray,
                success: function (data) {
                    if (data.success) {
                        if (saveType == 1) {
                            bootbox.alert("Successfully save cardholder!");
                            $('#Cardholder_Id').val(data.NewId);                           
                            $('#newCardholderDiv').hide();                     
                            $('#existCardholderDiv').show();
                        }
                        else {
                            $('#cardholderModal').modal('hide');
                        }
                        console.log(data.NewId);
                        if ($('#Card_CardId').val().toString() != '')
                        {
                            $.get($("#edit-cardholder-url").val() + "/" + $('#Cardholder_Id').val(), function (data) {
                                $('#cardholderModal .modal-content').html(data);
                            })                           
                        }                                                                          
                        else
                            $("#GridCardholder").data("kendoGrid").dataSource.read();
                    }
                    else {
                        $(".alert").show();
                        $(".alert").html(data.Error);
                    }
                },
                error: function (data, errorThrown) {
                    alert('request failed :' + errorThrown);
                }
            });
        }
    }

    function onSaveCard(e) {
        $("#listViewCard").data("kendoListView").dataSource.read();
    }

    function addCardholder() {
        $.get($("#add-cardholder-url").val(), function (data) {
            $('#cardholderModal .modal-content').html(data);
        });
        $('#cardholderModal').modal('show');
    }

    function editCardholder(id) {

        $('#cardholderModal').modal('show');
        $.get($("#edit-cardholder-url").val() + "/" + id, function (data) {
            $('#cardholderModal .modal-content').html(data);
        })
            .fail(function (jqXHR, textStatus, errorThrown) {
                console.error(jqXHR + " " + textStatus + " " + errorThrown);
            });
    }

    function readImage(input) {
        if (input.files && input.files[0]) {
            var reader = new FileReader();
            reader.onload = function (e) {
                $('#previewImage').attr('src', e.target.result);
                $('#previewImage').show();
            }
            reader.readAsDataURL(input.files[0]);
        }
        else {
            $('#previewImage').hide();
        }
    }

    $("#btnSearch").click(function () {
        var grid = $("#GridCardholder").data("kendoGrid");
        grid.dataSource.read();
    });

    function downloadSingleCard(cid, csn) {

        var sid = $("#signalRConnId").val();
        var tasklist = [];
        tasklist[0] = "SGL_Card";
        tasklist[1] = "AFR86_Cards_and_Fingerprint";

        var param = [];
        param[0] = "0"; // all controller
        param[1] = cid;
        param[2] = csn;

        DownloadModal.runDownload(sid, tasklist, param);
    }

    $("#cboSortBy").change(function () {
        var grid = $("#GridCardholder").data("kendoGrid");
        grid.dataSource.read();
    });

    $('input[name="sortOpt"]').change(function () {
        var grid = $("#GridCardholder").data("kendoGrid");
        grid.dataSource.read();
    });

    function selectCardDesign(cardid, cardholderid) {

        $('#printPreview').html("");

        $.ajax({
            url: $('#pvTemplates').val(),
            dataType: 'html',
            data: {
                CardId: cardid,
                CardholderId: cardholderid
            },
            success: function (result) {
                bootbox.dialog({
                    message: result,
                    title: "Select a template",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () { Print($('#selTemplates').val()); }
                        },
                        danger: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            },
            error: function (msg) { alert(msg.error); }
        });
    }

    function Print(id) {

        $('#printPreview').html("");

        $.ajax({
            url: $('#actCardPreview').val(),
            dataType: 'html',
            data: {
                DesignId: id,
                CardId: $('#CardId').val(),
                CardholderId: $('#CardholderId').val(),
                CSN: $('#CSN').val()
            },
            success: function (result) {
                bootbox.dialog({
                    message: result,
                    title: "Print Preview",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success"
                            //callback: function () { Print($('#selTemplates').val()); }
                        },
                        danger: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
                // $('div #printPreview').html(data);
            },
            error: function (msg) { alert(msg.error); }
        });
    }

    function switchChange(e) {
        var n = "#" + e.name.replace("bs-", "");
        $(n).attr('checked', e.checked);
    }

    function checkboxChange(e) {
        var n = ".bs-" + (e.name).replace(".", "_");
        $(n).bootstrapSwitch('state', e.checked);
    }

    function downloadSingleUag() {
        console.log($("#Id").val());
        var cardDatabaseId = $("#Id").val();
        $.get($("#get-uag4-id").val(), { cardDatabaseId: cardDatabaseId })
            .done(function (uagId) {
                console.log("UAG4: " + uagId);
                if (uagId == 0) {
                    //alert("Please assign rights to this user first");
                    bootbox.alert("Please assign rights to this user first", function () {
                        
                    });
                } else {
                    var tasklist = [];
                    tasklist[0] = "ACU_User_Access_Group";
                    var sid = $("#signalRConnId").val();
                    var cid = [];
                    cid[0] = '0';

                    DownloadModal.runDownload(sid, tasklist, cid, uagId);
                }
            });
    }


    return {
        init: function () {
            handleCardholder();
        },
        addCard: function () {
            addCard();
            //$('#CardId').val($('#Card_CardId').val().toString());
        },
        deleteCard: function (id) {
            deleteCard(id);
        },
        deleteCardholder: function (id) {
            deleteCardholder(id);
        },
        onEditCard: function (e) {
            onEditCard(e);
        },
        onError: function (e) {
            onError(e);
        },
        onEditCardholder: function () {
            onEditCardholder();
        },
        onSaveCard: function (e) {
            onSaveCard(e);
        },
        onSaveCardholder: function (saveType) {
            onSaveCardholder(saveType);
        },
        addCardholder: function () {
            addCardholder();
        },
        editCardholder: function (id) {
            editCardholder(id);
        },
        processImage: function (e) {
            readImage(e);
        },
        downloadSingleCard: function (cid, csn) {
            downloadSingleCard(cid, csn);
        },
        loadGridCardholder: function () {
            loadGridCardholder();
        },
        onCardGridDataBound: function (e) {
            onCardGridDataBound(e);
        },
        printCard: function (cardid, cardholderid, csn) {
            selectCardDesign(cardid, cardholderid, csn);
        },
        onSwitchChange: function (e) {
            switchChange(e);
        },
        onCheckboxChange: function (e) {
            checkboxChange(e);
        },
        getFixedUagId: function () {
            console.log($("#UAG4").val());
            return { uagId: $("#UAG4").val() };
        },
        getCardDatabaseId: function () {
            return { cardDatabaseId: $("#Id").val() };
        },
        downloadSingleUag: function () {
            //console.log("download single uag");
            downloadSingleUag();
        }
    };
}();

