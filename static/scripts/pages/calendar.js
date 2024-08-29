var Calendar = function () {

    var handleDialogs = function() {
        $("#dialog_confirm").dialog({
            dialogClass: 'ui-dialog-green',
            autoOpen: false,
            resizable: false,
            height: 210,
            modal: true,
            buttons: [
                {
                    'class': 'btn red',
                    "text": "Delete",
                    click: function() {
                        $(this).dialog("close");
                        var id = $(this).data("eventId");
                        //alert(id);
                        $.ajax({
                            type: "POST",
                            url: deleteHolidayAction,
                            data: { holidayId: id },
                            success: function(result) { if (result.success) alert("ok"); }
                        });
                        //alert(id);
                        $('#calendar').fullCalendar("removeEvents", id);
                        $('#calendar').fullCalendar("rerenderEvents");

                    }
                },
                {
                    'class': 'btn',
                    "text": "Cancel",
                    click: function() {
                        $(this).dialog("close");
                    }
                }
            ]
        });
    };
    

    return {
        //main function to initiate the module
        init: function () {

            handleDialogs();

            App.addResponsiveHandler(function () {
                Calendar.initCalendar();
            });

            $('.page-sidebar .sidebar-toggler').click(function () {
                Calendar.initCalendar();
            });

            Calendar.initCalendar();
        },

        initCalendar: function () {

            if (!jQuery().fullCalendar) {
                return;
            }

            var date = new Date();
            var d = date.getDate();
            var m = date.getMonth();
            var y = date.getFullYear();

            var h = {};
            if ($('#calendar').parents(".portlet").width() <= 720) {
                $('#calendar').addClass("mobile");
                h = {
                    left: 'title, prev, next',
                    center: '',
                    right: 'today,month,agendaWeek,agendaDay'
                };
            } else {
                $('#calendar').removeClass("mobile");
                h = {
                    left: 'title',
                    center: '',
                    right: 'prev,next'
                };
            }

            var initDrag = function(el) {
                // create an Event Object (http://arshaw.com/fullcalendar/docs/event_data/Event_Object/)
                // it doesn't need to have a start or end
                var eventObject = {
                    title: $.trim(el.text()) // use the element's text as the event title
                };
                // store the Event Object in the DOM element so we can get to it later
                el.data('eventObject', eventObject);
                // make the event draggable using jQuery UI
                el.draggable({
                    zIndex: 999,
                    revert: true, // will cause the event to go back to its
                    revertDuration: 0 //  original position after the drag
                });
            };

            var addEvent = function(title) {
                title = title.length == 0 ? "Untitled Event" : title;
                var html = $('<div class="external-event label">' + title + '</div>');
                jQuery('#event_box').append(html);
                initDrag(html);
                $('#event_title').val('');

            };

            $('#external-events div.external-event').each(function () {
                initDrag($(this));
            });

            $('#event_add').unbind('click').click(function () {
                var title = $('#event_title').val();
                addEvent(title);
                $('#event_title').value = " ";
            });

            
            $('#calendar').fullCalendar('destroy'); // destroy the calendar            
            $('#calendar').fullCalendar({ //re-initialize the calendar
                header: h,
                slotMinutes: 15,
                editable: true,
                droppable: true, // this allows things to be dropped onto the calendar !!!
                drop: function (date, allDay) { // this function is called when something is dropped

                    // retrieve the dropped element's stored Event Object
                    var originalEventObject = $(this).data('eventObject');
                    // we need to copy it, so that multiple events don't have a reference to the same object
                    var copiedEventObject = $.extend({}, originalEventObject);

                    // assign it the date that was reported
                 
                    copiedEventObject.start = date;
                    copiedEventObject.allDay = allDay;
                    copiedEventObject.className = $(this).attr("data-class");                                    

                    $.ajax({
                        type: "POST", url: saveHolidayAction,
                        data: { holidayDescription: copiedEventObject.title, holidayDate: copiedEventObject.start.toUTCString() },
                        success: function (result) {                            
                            copiedEventObject.id = JSON.stringify(result);
                            //copiedEventObject.id = result;
                        }
                    });

                   

                    // render the event on the calendar
                    // the last `true` argument determines if the event "sticks" (http://arshaw.com/fullcalendar/docs/event_rendering/renderEvent/)
                    //$('#calendar').fullCalendar('renderEvent', copiedEventObject, true);
                    $('#calendar').fullCalendar('refetchEvents')
                    $(this).remove();
                    
                },
                             


                eventClick: function (event) {                    
                    var event_id = event.id;
                    
                    $("#dialog_confirm")
                        .data("eventId", event.id)
                        .dialog("open");
                    $('.ui-dialog button').blur();
                    
                },

                

                eventDrop: function (event, dayDelta, minuteDelta, allDay, revertFunc) {                             


                    $.ajax({
                        type: "POST", url: updateHolidayAction,
                        data: { holidayId: event.id, holidayDescription: event.title, holidayDate: event.start.toUTCString() },
                        success: function (result) { if (result.success) alert("ok"); }
                    });



                },
                events: {
                    url: getHolidayAction,                                        
                }
               

                
            });

        }

    };

}();

