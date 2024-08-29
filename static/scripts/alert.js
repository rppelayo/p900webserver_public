
function alertupdate() {
    $.ajax({
        type: 'GET',
        url: '/monitoring/alert/update',
        dataType: 'json',
        success: function (data, textStatus, xhr) {
            if (xhr.status == 200 && data.length != 0 && $('.alert-table')[0]) {
                $.each(data, function (k, v) {
                    /*if ($('#code_' + v.event_code + '_' + v.devicetag)[0]) {
                        //alert(v.event_code)
                        $('#code_' + v.event_code + '_' + v.devicetag).closest('tr').remove();
                    }*/
                    if ($('#code_' + v.devicetag)[0]) {
                        //alert(v.event_code)
                        $('#code_' + v.devicetag).closest('tr').remove();
                    }
                    var status = (v.ack == true) ? "'Reset'" : "'Acknowledge'";
                    //$('.alert-table tbody').prepend('<tr><td style="display:none;" id="code_' + v.event_code + '_' + v.devicetag + '"></td>' +
                    $('.alert-table tbody').prepend('<tr><td style="display:none;" id="code_' + v.devicetag + '"></td>' +
                        '<td style="width:30px;"><span id="icon_' + v.id + '" class="iconBox" style="background-color:' + v.backcolor + '; color:' + v.color + '"><i class="fa ' + v.icon + '"></i></span><input id="acknowledge_' + v.id + '" class="ack_val" type="hidden" value="' + v.ack + '"/></td>' +
                        '<td style="width:200px;">' + v.datevalue + '</td>' +
                        '<td style="width:200px;">' + v.device + '</td>' +
                        '<td style="width:200px;">' + v.event_msg + '</td>' +
                        '<td id="event_' + v.id + '" onmouseover="ShowButton(' + v.id + ', ' + status + ')" onmouseout="HideButton(' + v.id + ')"><div class="btn-group pull-right" id="moreBtn_' + v.id + '"></div></td></tr>')
                    $('#icon_' + v.id).pulsate({
                        color: "#ff0000"
                    });
                })
            }
        },
        error: function (xhr) {
        	console.log('UPDATE ALERT ERROR');
            console.log(xhr.status)
        }
    });
}


function ShowButton(id, ack) {
    var alarm = '';
    var btn = '';
    var actionBtn = "<a href='javascript:;' onclick='AcknowledgeUserAlert(" + id + ")' class='btn default btn-xs green'><i class='fa fa-check'></i>  Acknowledge</a>";

    if ($('#moreBtn_' + id).html() == "") {
        switch (ack) {
            case 'Reset':
                actionBtn = "<a href='javascript:;' onclick='Resetalert(" + id + ")' class='btn default btn-xs blue'><i class='fa fa-rotate-left'></i>  Reset</a>";
                break;
            case 'Acknowledge':
                actionBtn = "<a href='javascript:;' onclick='Acknowledgealert(" + id + ")' class='btn default btn-xs green'><i class='fa fa-check'></i>  Acknowledge</a>";
                break;
        }

        btn = '<a href="\#" class="btn default btn-xs blue dropdown-toggle" data-toggle="dropdown">More &nbsp; <i class="fa fa-angle-down"></i></a>' +
        '<ul class="dropdown-menu">' +
            '<li id=\"action_' + id + '\">' + actionBtn + '</li>' +
            '<li><a href="javascript:;" class="btn-xs" onclick="" id="\guidance_' + id + '\" ><i class="fa fa-info"></i>Guidance</a></li>' +
            '<li><a href="javascript:;" class="btn-xs" onclick="" id="\fp_' + id + '\" ><i class="fa fa-map-marker"></i>Floor Plan</a></li>' +
            '</ul>';
        $('#moreBtn_' + id).html(btn);
    }
    $('#moreBtn_' + id).show();
}


function HideButton(id) {
    $('#moreBtn_' + id).hide();
}


function Acknowledgealert(id) {
    //alert($('#acknowledge_alert_url').val());
    $.ajax({
        url: $('#acknowledge_alert_url').val(),
        type: 'POST',
        data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), id: id },
        success: function () {
            $('#icon_' + id).pulsate('destroy');
            //$('#icon_' + id).css('opacity', 0.2);
            $('#action_' + id).html("<a href='javascript:;' onclick='Resetalert(" + id + ")' class='btn default btn-xs blue'><i class='fa fa-rotate-left'></i>  Reset</a>");
        }
    })
}


function Resetalert(id) {
    $.ajax({
        url: $('#reset_alert_url').val(),
        type: 'POST',
        data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), id: id },
        success: function (result) {
            if (result) {
                console.log(result)
                $('#event_' + id).closest('tr').remove();
            }
            else {
                bootbox.alert("Event cannot be reset!");
            }
        }
    })
}