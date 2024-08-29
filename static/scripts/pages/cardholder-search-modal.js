var cardholderSearchModal = function () {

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
                pageSize: 5,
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

    $("#btnSearch").click(function () {       
        var grid = $("#GridCardholder").data("kendoGrid");
        grid.dataSource.read();
    });

    function attachCard(cardholderId) {        

        $.ajax({
            url: $('#attach-card-url').val(),
            dataType: 'html',
            data: {
                cardholderId: cardholderId,
                csn: $('#cardId').val()
            },
            success: function (data) {

                $('#cardholderModal .modal-content').html(data);
                $('#cardholderModal').modal('show');
            },
            error: function (msg) { alert(msg.error); }
        });

    }

    return {
        init: function () {           
            loadGridCardholder();
        },
        attach: function (cardholderId) {

            attachCard(cardholderId);
        }
    };

}();