var UIToastr = function () {

    return {
        
        //main function to initiate the module
        init: function () {
            

            var i = -1,
                toastCount = 0,
                $toastlast,
                getMessage = function () {
                    var msgs = ['Hello, some notification sample goes here #1',
                        'Hello, some notification sample goes here #2',
                        'Hello, some notification sample goes here #3',
                        'Hello, some notification sample goes here #4',
                        'Hello, some notification sample goes here #5'
                    ];
                    i++;
                    if (i === msgs.length) {
                        i = 0;
                    }

                    return msgs[i];
                };

            $('#showtoast').click(function (eventToastr) {
                var shortCutFunction = $('#toastrType').val();
                var msg = '';
                var title = "Event Notification";                
                var $timeOut = $('#TimeOut');
                var position = $("#Toastr_Position").val();
                var toastIndex = toastCount++;
                var closeBtn = $('#Toastr_CloseButton').prop('checked');
                
                toastr.options = {
                    closeButton: closeBtn,
                    debug: false,
                    positionClass: position,
                    onclick: null
                };

                //toastr.options = {
                //    "closeButton": true,
                //    "debug": false,
                //    "positionClass": "toast-top-right",
                //    "onclick": null,
                //    "showDuration": "1000",
                //    "hideDuration": "1000",
                //    "timeOut": "5000",
                //    "extendedTimeOut": "1000",
                //    "showEasing": "swing",
                //    "hideEasing": "linear",
                //    "showMethod": "fadeIn",
                //    "hideMethod": "fadeOut"
                //}

                if ($timeOut.val().length) {
                    toastr.options.timeOut = $timeOut.val();
                    
                }


                if (!msg) {
                    msg = getMessage();
                }                

                var $toast = toastr[shortCutFunction](msg, title); // Wire up an event handler to a button in the toast, if it exists
                $toastlast = $toast;
                if ($toast.find('#okBtn').length) {
                    $toast.delegate('#okBtn', 'click', function () {
                        alert('you clicked me. i was toast #' + toastIndex + '. goodbye!');
                        $toast.remove();
                    });
                }
                if ($toast.find('#surpriseBtn').length) {
                    $toast.delegate('#surpriseBtn', 'click', function () {
                        alert('Surprise! you clicked me. i was toast #' + toastIndex + '. You could perform an action here.');
                    });
                }

                $('#clearlasttoast').click(function () {
                    toastr.clear($toastlast);
                });
            });

            $('#cleartoasts').click(function () {
                toastr.clear();
            });

        }

    };

}();
