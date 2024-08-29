var FloorplanEdit = function () {

    var floorplan_img;

    var loadFloorplan = function () {
        for (var i = 0; i < $(".pagination li").length; i++) {
            $(".pagination").find("li a").eq(i).text(i + 1)
        }
        var current_id = window.location.href.substring(window.location.href.lastIndexOf('/') + 1)
        //alert(current_id)
        if (current_id) {
            $("#floorplan_" + current_id).find("a").addClass("active");
        } else {
            $(".pagination").find("li a").eq(0).addClass("active");
        }

        var floorplan_img_path = $("#floorplan_img_path").val();
        var $$ = go.GraphObject.make;
        var pageHeight = $(document).height();
        //alert(pageHeight)
        $("#floorplan_img_div").css("height", pageHeight);
        floorplan_img =
            $$(go.Diagram, "floorplan_img_div",
                {
                    initialAutoScale: go.Diagram.Uniform,
                    "toolManager.hoverDelay": 100,
                    draggingTool: new GuidedDraggingTool(),
                    "draggingTool.horizontalGuidelineColor": "blue",
                    "draggingTool.verticalGuidelineColor": "blue",
                    "draggingTool.centerGuidelineColor": "green",
                    "draggingTool.guidelineWidth": 1,
                    // enable undo & redo
                    "undoManager.isEnabled": true
                });

        // To simplify this code we define a function for creating a context menu button:
        function makeButton(text, action, visiblePredicate) {
            return $$("ContextMenuButton",
                     $$(go.TextBlock, text, { font: "12pt sans-serif" }),
                     { click: action },
                     // don't bother with binding GraphObject.visible if there's no predicate
                     visiblePredicate ? new go.Binding("visible", "", visiblePredicate).ofObject() : {});
        }

        var partContextMenu =
            $$(go.Adornment, "Vertical",
                makeButton("Delete",
                    function (e, obj) { e.diagram.commandHandler.deleteSelection(); },
                    function (o) { return o.diagram.commandHandler.canDeleteSelection(); })
            );

        function nodeTypeImage(node) {
            switch (node["status"]) {
                case "Normal": var status = "G"; break;
                case "Fault": var status = "Y"; break;
                case "Alarm": var status = "R"; break;
                case "Isolate": var status = "B"; break;
                default: var status = "Bk"; break;
            }
            //alert(status)
            return "/media/icons/" + node["type"] + "/" + node["type"] + "-" + status + ".png";
        }

        floorplan_img.add(
            $$(go.Part,
                { layerName: "Background", position: new go.Point(0, 0), selectable: false, pickable: false },
                $$(go.Picture, floorplan_img_path)
            )
        );

        floorplan_img.nodeTemplate =
            $$(go.Node, "Vertical",
                {
                    background: "rgba(255,255,255,0.4)",
                    contextMenu: partContextMenu
                },
                new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
                $$(go.Picture,
                // Pictures should normally have an explicit width and height.
                // This picture has a red background, only visible when there is no source set
                // or when the image is partially transparent.
                    //{ margin: 10, width: 50, height: 50 },
                    // Picture.source is data bound to the "source" attribute of the model data
                    new go.Binding("source", "", nodeTypeImage),
                    new go.Binding("desiredSize", "size", go.Size.parse)
                ),
                $$(go.TextBlock,
                    { name: "LABEL" },
                    new go.Binding("text", "devicename")
                )
            );

        function load() {
            floorplan_img.model = go.Model.fromJson($("#floorplan_coordinates").val());
        }
        load();

        floorplan_img.addDiagramListener("Modified", function (e) {
            var button = document.getElementById("SaveButton");
            if (button) button.disabled = !floorplan_img.isModified;
            var idx = document.title.indexOf("*");
            if (floorplan_img.isModified) {
                if (idx < 0) document.title += "*";
            } else {
                if (idx >= 0) document.title = document.title.substr(0, idx);
            }
        });
    }

    $("#SaveButton").on("click", function () {
        document.getElementById("floorplan_coordinates").value = floorplan_img.model.toJson();
        floorplan_img.isModified = false;
        var new_coordinates = document.getElementById("floorplan_coordinates").value
        //alert(new_coordinates)
        var url = $(this).data("url")
        $.ajax({
            data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), coordinates: new_coordinates },
            type: "POST",
            url: url,
            success: function () {
                Metronic.alert({
                    type: "success",  // alert's type
                    message: " Changes are saved successfully!",  // alert's message
                    reset: ":checked", // close all previouse alerts first
                    closeInSeconds: 5, // auto close after defined seconds
                    icon: "check" // put icon before the message
                });
            }
        })
    })

    $('.new-floorplan').on('click', function (e) {
        e.preventDefault();
        var url = $(this).data("url");
        var total_floorplan = $("#total_floorplan").val();
        if (total_floorplan >= 5) {
            //alert(total_floorplan);
            Metronic.alert({
                //container: $('#alert_container').val(), // alerts parent container(by default placed after the page breadcrumbs)
                //place: $('#alert_place').val(), // append or prepent in container 
                type: "danger",  // alert's type
                message: " You have reached the limit of floorplan that can be saved!",  // alert's message
                //close: $('#alert_close').is(":checked"), // make alert closable
                reset: ":checked", // close all previouse alerts first
                //focus: $('#alert_focus').is(":checked"), // auto scroll to the alert after shown
                closeInSeconds: 10, // auto close after defined seconds
                icon: "warning" // put icon before the message
            });
        } else {
            $("#new-floorplan-form").load(url, function () {
                $(this).modal('show');
                $(".form-content").prop("action", url);
            });
        }
    });

    $(".edit-floorplan").on("click", function (e) {
        e.preventDefault();
        var url = $(this).data("url");
        $("#new-floorplan-form").load(url, function () {
            $(this).modal('show');
            $(".form-content").prop("action", url);
        });
    })

    function delFloorplan(id) {
        //alert($("#del_floorplan_url").val());
        //alert($("#id_name").val());
        $("#new-floorplan-form").modal("hide");
        bootbox.dialog({
            message: "Are you sure to delete " + $("#id_name").val(),
            buttons: {
                confirm: {
                    label: "Remove",
                    className: "red",
                    callback: function () {
                        $.ajax({
                            data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), id: id },
                            type: 'POST',
                            url: $("#del_floorplan_url").val(),
                            success: function (response) {
                                //window.location.href = ($(".pagination li a").eq(0).prop("href").substring($(".pagination li a").eq(0).prop("href").lastIndexOf('/') + 1));
                                window.location.href = $("#floorplan_design_url").val()
                            },
                            ////// TO-DO: Internal server error when project run in P900
                            error: function (response) {
                                window.location.href = $("#floorplan_design_url").val()
                                console.log("error");
                            }
                        });
                    }
                },
                cancel: {
                    label: "Cancel",
                    className: "btn-default",
                }
            }
        });
    }

    $('.floorplan-device').on('click', function (e) {
        e.preventDefault();
        var url = $(this).data("url");
        $("#floorplan-device-form").load(url, function () {
            $(this).modal('show');
            $("#id_floorplan_id").val($("#floorplan_id").val());
            $("#id_type").on('change', function () {
                var selection = $(this).val();
                switch (selection) {
                    case "Reader":
                        $("#device-list").empty();
                        $("#id_rd option").each(function () {
                            var rd_option = '<option value="' + $(this).val() + '">' + $(this).text() + '</option>'
                            $("#device-list").append(rd_option);
                        })
                        break;
                    case "Input":
                        $("#device-list").empty();
                        $("#id_input option").each(function () {
                            var in_option = '<option value="' + $(this).val() + '">' + $(this).text() + '</option>'
                            $("#device-list").append(in_option);
                        })
                        break;
                    case "Output":
                        $("#device-list").empty();
                        $("#id_output option").each(function () {
                            var out_option = '<option value="' + $(this).val() + '">' + $(this).text() + '</option>'
                            $("#device-list").append(out_option);
                        })
                        break;
                    default:
                        $("#device-list").empty();
                }
            })
            $("#device-list").on('change', function () {
                //alert($("#id_devicename option:selected").val())
                $("#id_deviceid").val($("#device-list option:selected").val())
                $("#id_devicename").val($("#device-list option:selected").text())
            });
        });
    });

    $(".dev-form-content").live("submit", function (e) {
        e.preventDefault();
        $.ajax({
            type: $(this).attr('method'),
            url: this.action,
            data: $(this).serialize(),
            context: this,
            success: function (data) {
                var node_key = $("#id_type").val() + ":" + $("#id_deviceid").val()
                var new_node = { "key": node_key, "deviceid": $("#id_deviceid").val(), "size": "32 32", "type": $("#id_type").val(), "status": "Normal", "loc": "0 0", "devicename": $("#id_devicename").val() }
                if (floorplan_img.findPartForKey(node_key)) {
                    Metronic.alert({
                        container: "#error_msg", // alerts parent container(by default placed after the page breadcrumbs)
                        type: "danger",  // alert's type
                        message: " Device selected is already existed in floorplan!",  // alert's message
                        reset: ":checked", // close all previouse alerts first
                        closeInSeconds: 10, // auto close after defined seconds
                        icon: "warning" // put icon before the message
                    });
                } else {
                    floorplan_img.model.addNodeData(new_node);
                    $("#floorplan-device-form").modal("hide");
                }
            },
            // TO-DO: Internal server error when project run in P900
            error: function () {
                console.log("error");
            }
        });
        return false;
    });

    return {
        init: function () {
            loadFloorplan();
        },
        delFloorplan: function (id) {
            delFloorplan(id);
        }
    };
}();