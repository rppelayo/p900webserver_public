var GlobalToastr = function () {

    return {

        //main function to initiate the module
        init: function () {

        },
        showToastr: function (eventToastr) {

            var shortCutFunction = eventToastr.Type;
            var msg = eventToastr.Message;
            var title = eventToastr.Title;            
            //var toastIndex = toastCount++;

            toastr.options = {
                closeButton: eventToastr.CloseButton,
                debug: false,
                positionClass: eventToastr.Position,
                onclick: null,
                timeOut: eventToastr.TimeOut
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
        }
    }

}();
