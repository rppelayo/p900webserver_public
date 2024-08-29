

var onSelect = function (e) {
    $(e).open();
};

function DownloadErrorHandling(task, message)
{            
    $('#progressDiv_' + task).removeClass("progress progress-striped active");
    $('#progressDiv_' + task).addClass("progress progress-striped progress-danger active");
    $('#progress_' + task).css('width', '100%');
    $('#item_' + task).html('<span class="text-error">Error occured. Download not complete.</span>');
    var controllers = $('#crtl_' + task).val();
    $('#action_' + task).html("<a href='#' onclick='RunDownload(\"" + task + "\",\"" + controllers + "\")' class='btn green mini icn-only' id='run_" + task + "' ><i class='icon-play'></i></a>");

}

function AddTask(itemLbl, controllers) {
  //  alert(itemLbl);
    var item = itemLbl.replace(/_/g, ' ');
 //   alert(item);
//    console.log(item);

    var flag = false;
    $("tr.taskList").each(function () {
        $this = $(this)
        var task = $this.find("span.task").html();
        if (itemLbl == task)
            flag = true;
    });

    //alert(controllers);
    //alert(JSON.stringify(controllers));

    if (!flag) {
        $.ajax({
            type: "POST",
            url: '@Url.Action("CountDownloadItem", "GeneralDownload")',
            data: { Task: itemLbl, ControllersStr: controllers.toString() },
            dataType: "json",                    
            success: function (total) {
                // alert(total);
                var list_crtl = "<tr class='taskList'><td><a href='javascript:;' onclick='RemoveTask(\"" + itemLbl + "\")' id='remove_" + itemLbl + "'><i class='icon-trash'></i></a></td><td><span class='task'>" + item + "</span>" +
                    "<input type='hidden' class='controller' id='crtl_" + itemLbl + "' value='" + controllers + "' /></td>" +
                      "<td><div id='progressDiv_" + itemLbl + "' class='progress progress-striped active'><div id='progress_" + itemLbl + "' style='width: 0%;' class='bar'></div></div>" +
                      "<h6><span id='item_" + itemLbl + "'>Download Ready... </span></h6></td>" +
                      "<td><center><a class='badge badge-info' id='total_" + itemLbl + "'>" + total + "</a></center></td>" +
                      "<td><center><span class='badge badge-success' id='success_" + itemLbl + "'>0</span></center></td>" +
                      "<td><center><span class='badge badge-important' id='fail_" + itemLbl + "'>0</span><div class='btn-group mini pull-right'><button mini class='btn mini dropdown-toggle' data-toggle='dropdown'><i class='icon-chevron-down'></i></button>" +
                      "<ul id='popfail_" + itemLbl + "' class='dropdown-menu'><li><a href='#'>Fail Items</a></li><li class='divider'></li></ul></div></center></td>" +
                      "<td><center><div id='action_" + itemLbl + "'><a href='#' onclick='RunDownload(\"" + itemLbl + "\",\"" + controllers + "\")' class='btn green mini icn-only' id='run_" + itemLbl + "' ><i class='icon-play'></i></a></div></center></td></tr>";

                $('#downloadTask').append(list_crtl);

                $('#n_total').text(parseInt($('#n_total').text()) + total);
                $('#n_task').text(parseInt($('#n_task').text()) + 1);

            },
            error: function (req, status, error) { }
        });
    }
    else { ShowErrorMessage("Task already exist: ", itemLbl); }
}



function RemoveTask(task) {

    var taskLbl = task.replace(/\s/g, '_');

    if ($('#item_' + taskLbl).text().trim() != "Download Ready..." && $('#item_' + taskLbl).text().trim() != "Download completed." && $('#item_' + taskLbl).text().trim() != 'Error occured. Download not complete.') {
        ShowErrorMessage("Unable to remove on going task: ", task);
    }
    else {
                
        if($('#item_' + taskLbl).text().trim() == "Download completed.")
        {
            $('#n_completedtask').text(parseInt($('#n_completedtask').text()) - 1);
            $('#n_success').text(parseInt($('#n_success').text()) - parseInt($('#success_' + task).text()));
            $('#n_fail').text(parseInt($('#n_fail').text()) - parseInt($('#fail_' + task).text()));
        }
                                
        $('#n_task').text(parseInt($('#n_task').text()) - 1);
        $('#n_total').text(parseInt($('#n_total').text()) - parseInt($('#total_' + task).text()));
        $('#remove_' + taskLbl).closest('tr').remove();
    }


    if ((parseInt($('#success_' + task).text()) + parseInt($('#fail_' + task).text())) == parseInt($('#total_' + task).text())) {
        $('#item_' + task).html("Download completed.");
    }
}

function ShowErrorMessage(message, messageBold) {
    $("#errorBlock").html("<div class='alert alert-error' ><button class='close' data-dismiss='alert'></button>" + message + "<strong>" + messageBold + "</strong></div>");
}

function HideErrorMessage() {
    $("#errorBlock").html("<span></span>");
}



function RefreshControllerSellector() {
    var multiselect1 = $("#msController").data("kendoMultiSelect");
    multiselect1.value([1, 5]);
    multiselect1.refresh();
}

function RefreshDownloadTypeSelector() {
    var multiselect = $("#msDownloadType").data("kendoMultiSelect");
    multiselect.value([1, 5]);
    multiselect.refresh();
}


function showSetting() {

    HideErrorMessage();
    $('#divSummary').fadeOut('slow', function () {
        $('#divSetting').fadeIn('slow');
    });

    RefreshControllerSellector();
    RefreshDownloadTypeSelector();
}

function showSummary() {


    $('#divSetting').fadeOut('slow', function () {
        $('#divSummary').fadeIn('slow');
    });
}

function RunDownload(task, controllers) {      

    $('#popfail_' + task).empty();
    $('#progress_' + task).css('width', '0%');
    $('#progressDiv_' + task).removeClass("progress progress-striped progress-danger active");
    $('#progressDiv_' + task).addClass("progress progress-striped active");

    var ntotal = parseInt($('#total_' + task).text());
    var nsuccess = parseInt($('#success_' + task).text());
    var nfail = parseInt($('#fail_' + task).text());
    // var login = @HttpContext.Current.User.Identity.Name;

    if (ntotal == 0)
        ShowErrorMessage("No download item available", "");
    else {
        ///check if re-download
        if (nsuccess != 0 || nfail != 0) {
            ///update summary
            $('#n_total').text(parseInt($('#n_total').text()) + ntotal);
            $('#n_task').text(parseInt($('#n_task').text()) + 1);
            ///reset indivudual task
            $('#success_' + task).text('0');
            $('#fail_' + task).text('0');
        }


        $('#item_' + task).html("Starting download... ");
        $('#action_' + task).html("<a href='#' onclick='StopDownload(\"" + task + "\",\"" + controllers + "\")' class='btn yellow mini icn-only' id='stop_" + task + "' ><i class='icon-stop'></i></a>");

        myClientId = $("#signalRConnId").val();
        $.ajax({
            type: "POST",
            url: '@Url.Action("Download", "GeneralDownload")',
            data: { Task: task, ControllersStr: controllers, SrConnectionId: myClientId },
                        
            success: function (message) {

                if (messa.length > 0)
                    ErrorHandling(task, message);
            }
            // error: function (req, status, error) { alert("error.") }
        });
    }
}

