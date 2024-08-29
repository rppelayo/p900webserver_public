//Used in Monitor.cshtml
var FloorplanMonitoring = function () {

    var controllerPrefix = "ctr:";
    var devicePrefix = "dvc:";
    var cameraPrefix = "cam:";



    var myDiagram;
    var myBackground;
    var displayBox;
    var $$ = go.GraphObject.make;  // for more concise visual tree definitions


    var graygrad = $$(go.Brush, go.Brush.Linear, { 0: "rgb(125, 125, 125)", 0.5: "rgb(86, 86, 86)", 1: "rgb(86, 86, 86)" });
    var redgrad = $$(go.Brush, go.Brush.Linear, { 0: "#C45245", 1: "#7D180C" });
    var green = $$(go.Brush, go.Brush.Linear, { 0: "#9CCB19", 1: "#698B22" });
    var white = $$(go.Brush, go.Brush.Linear, { 0: "#FFFFFF", 1: "#FFFFFF" });
    var grey = $$(go.Brush, go.Brush.Linear, { 0: "#D3D3D3", 1: "#D3D3D3" });
    var orangegrad = $$(go.Brush, go.Brush.Linear, { 0: "#D77D00", 1: "#EB9100" });

    var handleDiagram = function () {
        var pageHeight = $(document).height();
        $("#myDiagram").css("height", pageHeight);



        myDiagram =
          $$(go.Diagram, "myDiagram",
            {
                initialAutoScale: go.Diagram.Uniform,
                isReadOnly: true,  // allow selection but not moving or copying or deleting                
                "toolManager.hoverDelay": 100
            });

        myBackground = $$(go.Part,
            { layerName: "Background", position: new go.Point(0, 0), selectable: false, pickable: false },
            $$(go.Picture, ""));

        myDiagram.add(myBackground);

        // converts data about the item into a string
        function tooltipTextConverter(data) {
            if (data.item != undefined) return data.item;
            return "(unnamed item)";
        }

        // sets the qualities of the tooltip
        var tooltiptemplate =
          $$(go.Adornment, go.Panel.Auto,
            $$(go.Shape, "RoundedRectangle",
              { fill: "whitesmoke", stroke: "gray" }),
            $$(go.TextBlock,
              { margin: 3, editable: true },
              new go.Binding("text", "", tooltipTextConverter)));

        // Define the generic furniture and structure Nodes.
        // The Shape gets its Geometry from a geometry path string in the bound data.
        myDiagram.nodeTemplate =
            $$(go.Node, "Spot",
                {
                    locationObjectName: "SHAPE",
                    locationSpot: go.Spot.Center,
                    //toolTip: tooltiptemplate,
                    selectionAdorned: false // use a Binding on the Shape.stroke to show selection
                },
                // remember the location of this Node
                new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
                // move a selected part into the Foreground layer, so it isn't obscured by any non-selected parts
                new go.Binding("layerName", "isSelected", function (s) { return s ? "Foreground" : ""; }).ofObject(),
                $$(go.Shape,
                    {
                        name: "SHAPE",
                        // the following are default values;
                        // actual values may come from the node data object via data-binding
                        geometryString: "F1 M0 0 L20 0 20 20 0 20 z",
                        fill: "rgb(130, 130, 256)",
                        //mouseOver: function (e, obj) { displayAlertInfo(e, "ALERT!!"); },                  
                        mouseOver: function (e, obj) { displayAlertInfo(e, obj); },
                        mouseLeave: function (e, obj1, obj2) { hideAlertInfo(); }
                    },
                    // this determines the actual shape of the Shape
                    new go.Binding("geometryString", "geo"),
                    // allows the color to be determined by the node data
                    new go.Binding("fill", "color"),
                    // selection causes the stroke to be blue instead of black
                    new go.Binding("stroke", "isSelected", function (s) { return s ? "dodgerblue" : "black"; }).ofObject(),
                    // remember the size of this node
                    new go.Binding("desiredSize", "size", go.Size.parse),
                    // can set the angle of this Node
                    new go.Binding("angle", "angle")
                )
            );

        function showDeviceWindow(controllerid, deviceid) {
            $.ajax({
                url: $("#get_device_properies_url").val(),
                data: {
                    ControllerId: controllerid,
                    DeviceId: deviceid,
                    View: "FloorPlan"
                },
                success: function (data) {
                    $('#extraModal').html(data);
                    $('#extraModal').modal('show');
                },
                error: function (XMLHttpRequest, textStatus, errorThrown) {
                    console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
                }
            });
        }

        myDiagram.addDiagramListener("ObjectDoubleClicked",
            function (e) {

                var selectedNode = e.diagram.selection.first();
                var split = selectedNode.data.key.split(':');
                var deviceType = split[0];
                if (deviceType === "ctr") {
                    showDeviceWindow(selectedNode.data.id, 0);
                } else if (deviceType === "dvc") {
                    console.log(selectedNode.data.color);
                    showDeviceWindow(0, selectedNode.data.id);
                } else {
                    var cameraData = selectedNode.data.camera;
                    if (cameraData.Channel == 0) {
                        var cameraFQID = selectedNode.data.data;
                        GlobalEvents.popupSingleVideo(cameraFQID, GlobalUtility.videoSurveillanceType().Milestone, 'Popup', GlobalUtility.windowSize().PopupWidth1, GlobalUtility.windowSize().PopupHeight1);
                    } else {
                        GlobalEvents.popupSingleVideo(GlobalUtility.microdigitalDvrParmsLite(cameraData.Ip, cameraData.Port, cameraData.Channel), GlobalUtility.videoSurveillanceType().Microdigital, 'Popup', GlobalUtility.windowSize().PopupWidth1, GlobalUtility.windowSize().PopupHeight1);
                    }
                }
            });

        //group settings from basic.html to lock things together
        myDiagram.groupTemplate =
            $$(go.Group, go.Panel.Auto,
                { toolTip: tooltiptemplate },
                $$(go.Shape, "Rectangle", // the Group is not seen but can be selected due to the transparent fill
                { fill: "transparent", stroke: "lightgray", strokeWidth: 1 }),
                $$(go.Placeholder)
            );

        // linear brushes for the gradient of the alert adornment
        var redAlertBrush = go.GraphObject.make(go.Brush, go.Brush.Linear, { 0: "#EEB4B4", 1: "#FF0000" });
        var greenAlertBrush = go.GraphObject.make(go.Brush, go.Brush.Linear, { 0: "#BCED91", 1: "#397D02" });


        // Call this to add an Adornment for a particular GraphObject.
        // Pass "" or undefined as the text value to remove any Adornment for that GraphObject.
        function adorn(obj, id, text, color, info) {
            // for changing the brush
            var red = (color == "red");
            // removes adornment
            if (!text) {
                obj.part.removeAdornment(id.toString());
            } else {
                var $ = go.GraphObject.make;
                var ad =
                  $$(go.Adornment, "Auto",
                    {
                        locationSpot: go.Spot.Center,
                        mouseOver: function (e, obj) { displayAlertInfo(e); },
                        mouseLeave: function (e, obj1, obj2) { hideAlertInfo(); }
                    },
                    $$(go.Shape,
                      {
                          geometryString: "F1 M0,0 L30,0 30,60 15,95 0,60z",
                          fill: (red ? redAlertBrush : greenAlertBrush),
                          stroke: "black", strokeWidth: 1
                      }),
                    $$(go.TextBlock, text,
                      {
                          font: "small-caps bold 20px sans-serif",
                          stroke: "white",
                          textAlign: "center",
                          margin: 5
                      }));
                var p = obj.getDocumentPoint(go.Spot.Center);
                p.y = p.y - 10;
                ad.location = p;
                ad.adornedObject = obj;
                obj.part.addAdornment(id.toString(), ad);
            }
        }



        displayBox =
            $$(go.Part, go.Panel.Auto, { layerName: "Tool" },
                $$(go.Shape, "RoundedRectangle",
                { name: "SHAPE", fill: graygrad, stroke: "black", strokeWidth: 1 }),
                $$(go.Panel, "Table",
                    {
                        //maxSize: new go.Size(150, 999),
                        margin: new go.Margin(10, 10, 10, 10),
                        defaultAlignment: go.Spot.Left
                    },
                    $$(go.RowColumnDefinition, { column: 1, width: 5 }),
                    $$(go.TextBlock, // the name
                    {
                        name: "TITLE",
                        row: 0,
                        column: 0,
                        columnSpan: 5,
                        font: "bold 14pt sans-serif",
                        editable: false,
                        isMultiline: false,
                        stroke: "white",
                        minSize: new go.Size(10, 14),
                        margin: new go.Margin(0, 0, 10, 0)
                    }),
                    $$(go.TextBlock, "Title: ",
                    {
                        name: "DESCRIPTION",
                        row: 1,
                        column: 0,
                        font: "9pt sans-serif",
                        stroke: "white",
                        editable: false,
                        isMultiline: true,
                        margin: new go.Margin(0, 0, 5, 0)
                    }),
                    $$(go.TextBlock,
                    {
                        name: "STATUS",
                        row: 2,
                        column: 0,
                        columnSpan: 4,
                        font: "9pt sans-serif",
                        editable: true,
                        isMultiline: false,
                        stroke: "white"
                    })
                ));


        function displayAlertInfo(e, obj) {
            var title = displayBox.findObject("TITLE");
            var description = displayBox.findObject("DESCRIPTION");
            var status = displayBox.findObject("STATUS");
            //var shape = displayBox.findObject("SHAPE");
            title.text = obj.part.data.name;
            description.text = obj.part.data.description;
            status.text = obj.part.data.status;
            //displayBox.elt(1).text = obj.part.data.name;
            displayBox.move(new go.Point(e.documentPoint.x, e.documentPoint.y));
            myDiagram.add(displayBox);
        }
        function hideAlertInfo() {
            myDiagram.remove(displayBox);
        }



    } // end init


    $("#toggle-toolbar").click(function () {
        var isVisible = $("#floorplan-toolbar").is(":visible");
        if (isVisible) {
            $("#floorplan-toolbar").hide();
        } else {
            $("#floorplan-toolbar").show();
        }

    });

    function getDeviceTypePrefix(item) {
        var prefix;
        switch (item) {
            case "Controller":
                prefix = controllerPrefix;
                break;
            case "Reader":
            case "Input":
            case "Output":
                prefix = devicePrefix;
                break;
            case "Camera":
                prefix = cameraPrefix;
                break;
            default:
                prefix = devicePrefix;
                break;
        }

        return prefix;
    }

    function updateBackgroundImage() {
        var baseUrl = $("#application-base-url").val();
        var imageUrl = baseUrl + $("#floorplan_image_directory").val() + $("#floorplan_image_name").val();

        myBackground.elt(0).source = imageUrl;
    }

    function changeAppearance(part, isAlert, hasOutstandingAlerts, hasUnrestoredAlerts, hasUnacknowledgedAlerts) {
        var nodeShape = part.findObject("SHAPE");

        var alertBoxshape = displayBox.findObject("SHAPE");

        if (isAlert) {
            alertBoxshape.fill = redgrad;            
            part.data.color = redgrad;
        } else {
            if (hasUnrestoredAlerts && !hasUnacknowledgedAlerts) {
                part.data.color = orangegrad;
            }
            else if (hasUnrestoredAlerts) {
                alertBoxshape.fill = redgrad;                
                part.data.color = redgrad;

            } else if (hasUnacknowledgedAlerts) {
                alertBoxshape.fill = redgrad;                
                part.data.color = redgrad;
            } else {
                alertBoxshape.fill = graygrad;                
                part.data.color = green;
            }

        }
        if (part.data.isIsolate) {
            part.data.color = grey;
        }
    }

    function loadDiagram() {
        updateBackgroundImage();
        var coordinates = $("#floorplan_coordinates").val();
        myDiagram.model = go.Model.fromJson(coordinates);
        myDiagram.undoManager.isEnabled = true;

        $.ajax({
            type: "POST",
            url: $("#get_properties_from_coordinates").val(),
            data: { coordinates: coordinates },
            success: function (data) {
                if (data) {
                    $.each(data, function (key, value) {

                        var partKey = getDeviceTypePrefix(value.Type) + value.Id;
                        var part = myDiagram.findNodeForKey(partKey);
                        if (part) {
                            part.data.camera = value.Camera;
                            part.data.description = value.Description;
                            part.data.status = value.Status;

                            part.data.data = value.Data;
                            part.data.priority = value.Event.CategoryPriority;
                            part.data.category = value.Event.LastCategoryId;
                            part.data.alert = value.Event.IsAlert;
                            part.data.isFlashingRed = true;
                            part.data.isIsolate = value.IsIsolate;
                            if (value.Type == "Camera") {
                                changeAppearance(part);
                                //part.data.color = green;
                            } else {
                                part.data.hasUnrestored = value.AlertStatus.HasUnrestored;
                                part.data.hasUnacknowledged = value.AlertStatus.HasUnacknowledged;
                                changeAppearance(part, value.Event.IsAlert, value.AlertStatus.HasOutstanding, value.AlertStatus.HasUnrestored, value.AlertStatus.HasUnacknowledged);
                                //part.data.color = green;
                            }
                            myDiagram.model.updateTargetBindings(part.data);
                        }
                    });
                }
            }
        });
    }






    var handleSignalR = function () {
        var serverHub = $.connection.broadcaster;

        serverHub.client.sendFloorPlanEvent = function (controllerId, deviceId, eventProperties, lastEventCategoryId) {

            if (deviceId == 0) {
                processEvent(controllerPrefix + controllerId, eventProperties, lastEventCategoryId);
            } else {
                processEvent(devicePrefix + deviceId, eventProperties, lastEventCategoryId);
            }

        };

        function processEvent(nodeKey, eventProperties, lastEventCategoryId) {

            var part = myDiagram.findNodeForKey(nodeKey);
            if (part == null) return;
            //console.log(eventProperties);                        
            part.data.status = eventProperties.EventCategory;
            part.data.hasUnrestored = eventProperties.HasUnrestoredAlerts;
            part.data.hasUnacknowledged = eventProperties.HasUnacknowledgedAlerts;
            changeAppearance(part, eventProperties.RaiseAlert, eventProperties.OutstandingAlertsCount > 0, eventProperties.HasUnrestoredAlerts, eventProperties.HasUnacknowledgedAlerts);
        }


    }

    var resetNode = function (controllerId, deviceId) {
        console.log(controllerId + " : " + deviceId);
        var nodeKey;
        if (deviceId == 0) {
            nodeKey = controllerPrefix + controllerId;
        } else {
            nodeKey = devicePrefix + deviceId;
        }
        var part = myDiagram.findNodeForKey(nodeKey);
        if (part == null) return;
        changeAppearance(part);
    }

    var setAlarmNodeColours = function () {
        setTimeout(function () {
            var model = myDiagram.model;
            var arr = model.nodeDataArray;
            for (var i = 0; i < arr.length; i++) {
                var data = arr[i];
                if (data.hasUnrestored) {
                    if (data.isFlashingRed === true) {
                        data.color = white;
                        data.isFlashingRed = false;
                    } else {
                        data.color = redgrad;
                        data.isFlashingRed = true;
                    }

                }
                model.updateTargetBindings(data);
            }
            setAlarmNodeColours();
        }, 1000);
        
    }

    return {
        init: function () {
            handleDiagram();
        },
        load: function () {
            loadDiagram();
        },
        signalR: function () {
            handleSignalR();
        },
        resetNode: function (controllerId, deviceId) {
            resetNode(controllerId, deviceId);
        },
        animateAlarmNodes: function () {
            setAlarmNodeColours();
        }
    };
}();



$(document).ready(function () {
    FloorplanMonitoring.init();
    FloorplanMonitoring.load();
    FloorplanMonitoring.signalR();
    FloorplanMonitoring.animateAlarmNodes();
});
