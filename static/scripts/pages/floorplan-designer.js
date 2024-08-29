//Used in Design.cshtml
var FloorplanDesigner = function () {

    var controllerPrefix = "ctr:";
    var devicePrefix = "dvc:";
    var cameraPrefix = "cam:";
    var btnPrefix = "bttn:";
    var intercomPrefix = "intercom:";
    var newFileName = "new file";
    var myDiagram;
    var myPalette;
    var myBackground;
    var $$ = go.GraphObject.make;

    var handleDiagram = function () {
        myDiagram =
            $$(go.Diagram, "myDiagram",
            {
                allowDrop: true, // accept drops from palette
                allowLink: false // no user-drawn links
            });

        myDiagram.commandHandler = new DrawCommandHandler();
        myDiagram.commandHandler.arrowKeyBehavior = "move";

        myDiagram.toolManager.rotatingTool = new RotateMultipleTool();

        myDiagram.toolManager.resizingTool = new ResizeMultipleTool();

        myDiagram.toolManager.draggingTool = new GuidedDraggingTool();
        myDiagram.toolManager.draggingTool.horizontalGuidelineColor = "blue";
        myDiagram.toolManager.draggingTool.verticalGuidelineColor = "blue";
        myDiagram.toolManager.draggingTool.centerGuidelineColor = "green";
        myDiagram.toolManager.draggingTool.guidelineWidth = 1;

        //allow Ctrl-G to call groupSelection()
        myDiagram.commandHandler.archetypeGroupData = { text: "Group", isGroup: true };


        // converts data about the part into a string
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

        myBackground = $$(go.Part,
            { layerName: "Background", position: new go.Point(0, 0), selectable: false, pickable: false },
            $$(go.Picture, ""));

        myDiagram.add(myBackground);
        myDiagram.addLayerAfter(myDiagram.findLayer("Grid"), myDiagram.findLayer("Background"));

        myDiagram.nodeTemplate =
            $$(go.Node, "Vertical",
                {
                    locationObjectName: "SHAPE",
                    locationSpot: go.Spot.Center,
                    toolTip: tooltiptemplate,
                    selectionAdorned: false // use a Binding on the Shape.stroke to show selection
                },
                // remember the location of this Node
                new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
                // move a selected part into the Foreground layer, so it isn't obscured by any non-selected parts
                new go.Binding("layerName", "isSelected", function (s) { return s ? "Foreground" : ""; }).ofObject(),
                // can be resided according to the user's desires
                { resizable: true, resizeObjectName: "SHAPE" },
                { rotatable: true, rotateObjectName: "SHAPE" },
                    $$(go.Shape,
                {
                    name: "SHAPE",
                    geometryString: "F1 M0 0 L20 0 20 20 0 20 z",
                    fill: "rgb(130, 130, 256)"
                },
                    // this determines the actual shape of the Shape
                    new go.Binding("geometryString", "geo"),
                    // allows the color to be determined by the node data
                    new go.Binding("fill", "color"),
                    // selection causes the stroke to be blue instead of black
                    new go.Binding("stroke", "isSelected", function (s) { return s ? "dodgerblue" : "black"; }).ofObject(),
                    // remember the size of this node
                    new go.Binding("desiredSize", "size", go.Size.parse).makeTwoWay(go.Size.stringify),
                    // can set the angle of this Node
                    new go.Binding("angle", "angle").makeTwoWay()
                ),
                $$(go.TextBlock,
                    { editable: true, name: "LABEL" },
                    new go.Binding("text", "name"))
            );
        // brushes for furniture structures
        var wood = $$(go.Brush, go.Brush.Linear, { 0: "#964514", 1: "#5E2605" });
        var wall = $$(go.Brush, go.Brush.Linear, { 0: "#A8A8A8", 1: "#545454" });
        var blue = $$(go.Brush, go.Brush.Linear, { 0: "#42C0FB", 1: "#009ACD" });
        var metal = $$(go.Brush, go.Brush.Linear, { 0: "#A8A8A8", 1: "#474747" });
        var green = $$(go.Brush, go.Brush.Linear, { 0: "#9CCB19", 1: "#698B22" });



        myPalette =
            $$(go.Palette, "myPalette",
            {
                nodeTemplate: myDiagram.nodeTemplate, // shared with the main Diagram
                "contextMenuTool.isEnabled": false, // but disable context menus
                allowZoom: false,
                layout: $$(go.GridLayout, { cellSize: new go.Size(1, 1), spacing: new go.Size(5, 5) }),
                // initialize the Palette with a few furniture and structure nodes
                model: $$(go.GraphLinksModel,
                {
                    nodeDataArray: [
                        {
                            key: controllerPrefix,
                            name: "",
                            id: "",
                            geo: "F1 M26,28.5c0,0.3-0.2,0.5-0.5,0.5h-23 C2.2,29,2,28.7,2,28.5V3.5C2,3.3,2.2,3,2.5,3h23C25.8,3,26,3.3,26,3.5V28.5z x F1 M22.7,14c0.5,0,1,0,1.5,0c0.1,0.1,0.2,0.2,0.2,0.3 c0.1,0.4,0.3,0.8,0.4,1.2c0.1,0.4,0.3,0.7,0.8,0.8c0.2,0,0.3,0.1,0.5,0.2c0.2,0.1,0.3,0,0.4-0.1c0.4-0.3,0.9-0.7,1.3-1 c0.1-0.1,0.2-0.1,0.4,0c0.3,0.2,0.6,0.5,0.9,0.7c0.1,0.1,0.2,0.2,0.1,0.4c-0.2,0.4-0.3,0.8-0.5,1.2c-0.2,0.4-0.2,0.7,0.2,1 c0.1,0.1,0.2,0.2,0.3,0.4c0.1,0.2,0.2,0.2,0.4,0.2c0.6,0,1.1,0,1.7-0.1c0.2,0,0.3,0,0.3,0.2c0.1,0.4,0.2,0.7,0.4,1.1 c0.1,0.2,0,0.2-0.1,0.3c-0.5,0.3-0.9,0.6-1.4,0.9c-0.1,0.1-0.2,0.2-0.2,0.4c0,0.3,0,0.5,0,0.8c0,0.2,0.1,0.3,0.2,0.4 c0.5,0.3,0.9,0.6,1.4,0.9c0.1,0.1,0.2,0.2,0.1,0.3c-0.1,0.3-0.2,0.7-0.4,1.1c-0.1,0.2-0.2,0.2-0.4,0.2c-0.6,0-1.1,0-1.7-0.1 c-0.2,0-0.3,0.1-0.4,0.2c-0.2,0.3-0.3,0.5-0.5,0.7c-0.1,0.1-0.1,0.2-0.1,0.4c0.2,0.5,0.4,1,0.6,1.5c0.1,0.2,0,0.3-0.1,0.4 c-0.3,0.2-0.6,0.4-0.9,0.7c-0.1,0.1-0.2,0.1-0.4,0c-0.4-0.3-0.8-0.6-1.2-0.9c-0.2-0.2-0.5-0.3-0.8-0.1c-0.2,0.1-0.4,0.2-0.7,0.2 c-0.2,0-0.3,0.1-0.3,0.3c-0.2,0.5-0.3,1.1-0.5,1.6c0,0.1-0.1,0.2-0.3,0.2c-0.4,0-0.8,0-1.2,0c-0.2,0-0.3-0.1-0.4-0.3 c-0.1-0.5-0.3-1-0.5-1.6c-0.1-0.2-0.2-0.3-0.3-0.3c-0.3-0.1-0.5-0.2-0.8-0.2c-0.1,0-0.3,0-0.4,0.1c-0.5,0.3-0.9,0.7-1.4,1 c-0.1,0.1-0.2,0.1-0.4,0c-0.3-0.2-0.6-0.5-1-0.7c-0.1-0.1-0.2-0.2-0.1-0.3c0.2-0.4,0.3-0.9,0.5-1.3c0.2-0.4,0.2-0.7-0.2-1 c-0.1-0.1-0.2-0.3-0.3-0.4c-0.1-0.2-0.2-0.2-0.4-0.2c-0.5,0-1.1,0-1.6,0.1c-0.3,0-0.4-0.1-0.4-0.3c-0.1-0.4-0.2-0.7-0.4-1.1 c0,0,0-0.1,0-0.1c0.5-0.3,1-0.7,1.5-1c0.2-0.1,0.3-0.3,0.2-0.5c0-0.2,0-0.5,0-0.7c0-0.2,0-0.3-0.2-0.4c-0.5-0.3-1.1-0.7-1.6-1.1 c0,0,0-0.1,0-0.1c0.1-0.4,0.3-0.8,0.4-1.1c0.1-0.2,0.1-0.2,0.3-0.2c0.6,0,1.2,0,1.7,0c0.1,0,0.2-0.1,0.3-0.2 c0.2-0.2,0.4-0.5,0.6-0.7c0.1-0.1,0.1-0.2,0.1-0.4c-0.2-0.5-0.4-1.1-0.6-1.6c-0.1-0.2,0-0.3,0.1-0.4c0.3-0.2,0.6-0.4,1-0.7 c0.1-0.1,0.2-0.1,0.4,0c0.4,0.3,0.9,0.7,1.3,1c0.2,0.1,0.3,0.2,0.5,0.1c0.3-0.1,0.5-0.2,0.8-0.2c0.2,0,0.3-0.1,0.3-0.3 C22.3,15.2,22.5,14.6,22.7,14z M23.4,26.5c2.2,0,4-1.8,4.1-4c0-2.2-1.8-4.1-4.1-4.1c-2.2,0-4,1.9-4.1,4 C19.4,24.6,21.2,26.5,23.4,26.5z",
                            size: "25 25",
                            item: "Controller",
                            color: blue
                        },
                        {
                            key: devicePrefix,
                            id: "",
                            //geo: "F1 M4 4h24v24h-24z",
                            //<rect x="10.8" y="6.7" fill="none" stroke="#000000" stroke-width="0.1" stroke-miterlimit="10" width="10.3" height="3.6"/>
                            geo: "F1 M25.9,29.2c0,0.5-4.4,0.9-9.9,0.9l0,0 C10.4,30,6,29.6,6,29.2V2.8c0-0.5,4.4-0.9,9.9-0.9l0,0c5.5,0,9.9,0.4,9.9,0.9V29.2z z F1 M10 6h12v5h-12v-5z x F1 M10.8 6.7h10.3v3.6h-10.3v-3.6z x F1 M9.9,15a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M15,15a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M19.9,15a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M9.9,19.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M15,19.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M19.9,19.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M9.9,24.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M15,24.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0 x F1 M19.9,24.9a1,1 0 1,0 2,0a1,1 0 1,0 -2,0",
                            size: "25 25",
                            item: "Reader",
                            color: blue
                        },
                        {
                            key: devicePrefix,
                            name: "",
                            id: "",                            
                            geo: "F1 M32,31.5c0,0.3-0.2,0.5-0.5,0.5h-22 C9.2,32,9,31.8,9,31.5v-31C9,0.3,9.2,0,9.5,0l22,0C31.8,0,32,0.3,32,0.5V31.5z x F1 M29.1,28.5c0,0.3-0.2,0.5-0.5,0.5h-16 c-0.3,0-0.5-0.2-0.5-0.5v-25c0-0.3,0.2-0.5,0.5-0.5h16c0.3,0,0.5,0.2,0.5,0.5V28.5z x F1 M17.5,14.4 17.5,10.4 23.5,16 x F1 M17.5,17.4 17.5,21.5 23.5,16 x F1 M0 14.4h17.5v3h-17.5v-3z",
                            size: "25 25",
                            item: "Input",
                            color: blue
                        },
                        {
                             key: devicePrefix,
                            name: "",
                            id: "",
                            geo: "F1 M0,31.5C0,31.8,0.2,32,0.5,32h22 c0.3,0,0.5-0.2,0.5-0.5v-31C23,0.2,22.8,0,22.5,0l-22,0C0.2,0,0,0.2,0,0.5V31.5z x F1 M2.9,28.5c0,0.3,0.2,0.5,0.5,0.5h16 c0.3,0,0.5-0.2,0.5-0.5v-25c0-0.3-0.2-0.5-0.5-0.5h-16C3.2,3,2.9,3.2,2.9,3.5V28.5z x F1 M8.5 14.4h17.5v3h-17.5v-3z x F1 M26,14.4 26,10.4 32,16 x F1 M26,17.4 26,21.5 32,16",
                            size: "25 25",
                            item: "Output",
                            color: blue
                        },
                        {
                            key: cameraPrefix,
                            name: "",
                            id: "",
                            geo: "F1 M395.928,187.794l-272.1-135.687c-5.358-2.669-11.866-0.494-14.538,4.864L51.24,173.379 c-1.283,2.573-1.491,5.55-0.579,8.276c0.912,2.727,2.869,4.979,5.443,6.262l81.242,40.511l-7.208,14.455c-2.671,5.358-0.494,11.866,4.864,14.538l2.561,1.278l-13.998,24.929H41.027C33.351,268.782,17.867,258.626,0,258.626v92.338c17.454,0,32.642-9.688,40.49-23.978h95.766c7.838,0,15.065-4.229,18.903-11.063l21.255-37.85l3.695,1.842c5.357,2.671,11.867,0.493,14.539-4.863l7.208-14.455l60.7,30.271c3.501,1.746,7.671,1.471,10.911-0.723l16.753-11.332l29.912,14.916c1.518,0.758,3.174,1.14,4.837,1.14c1.159,0,2.32-0.188,3.439-0.562c2.727-0.91,4.979-2.869,6.262-5.441l30.624-61.413l31.757-20.903c3.239-2.132,5.092-5.832,4.86-9.702C401.679,192.976,399.397,189.525,395.928,187.794z",
                            size: "25 25",
                            item: "Camera",
                            //color: metal
                            color: blue
                        },
                        {
                            key: btnPrefix,
                            name: "",
                            id: "",
                            geo: "F1 M0,0l0,20,l20,0l0,-20,l-20,0 X F1 M5,5l10,5l-10,5l0,-10",
                            size: "25 25",
                            item: "CommandButton",
                            //color: metal
                            color: blue
                        },
                        {
                            key: intercomPrefix,
                            name: "",
                            id: "",
                            geo: "F1 M0,0l0,20,l20,0l0,-20,l-20,0 X F1 M5,10l10,0l0,7l-10,0l0,-7 X F1 M7,10l0,7 X F1 M9,10l0,7 X F1 M11,10l0,7 X F1 M13,10l0,7 X F1 M4,4l12,0l0,4l-12,0l0,-4",
                            size: "25 25",
                            item: "Intercom",
                            //color: metal
                            color: blue
                        }
                    ] // end nodeDataArray
                }) // end model
            }); // end Palette

        // enable or disable a particular button
        function enable(name, ok) {
            var button = document.getElementById(name);
            if (button) button.disabled = !ok;
        }

        // enable or disable all command buttons
        function enableAll() {
            var cmdhnd = myDiagram.commandHandler;
            enable("AlignLeft", cmdhnd.canAlignSelection());
            enable("AlignRight", cmdhnd.canAlignSelection());
            enable("AlignTop", cmdhnd.canAlignSelection());
            enable("AlignBottom", cmdhnd.canAlignSelection());
            enable("AlignCenterX", cmdhnd.canAlignSelection());
            enable("AlignCenterY", cmdhnd.canAlignSelection());
            enable("AlignRow", cmdhnd.canAlignSelection());
            enable("AlignColumn", cmdhnd.canAlignSelection());
            enable("AlignGrid", cmdhnd.canAlignSelection());
        }


        $("#currentFileName").click(function () {
            if ($("#currentFileName").text() == newFileName) {
                return;
            }

            bootbox.dialog({
                message: '<div class="form-group">' +
                        '<div class="col-md-12">' +
                        '<input id="floorplan-name-textbox" type="text" value="' + $(this).text() + '" class="form-control">' +
                        '</div>' +
                        '</div>' +
                        '<br>',
                title: "Rename floorplan",
                buttons: {
                    success: {
                        label: "OK",
                        className: "btn-success",
                        callback: function () {
                            var name = $('#floorplan-name-textbox').val();                            
                            $("#currentFileName").text(name);
                            $("#floorplan-name").val(name);
                            
                        }
                    },
                    main: {
                        label: "Cancel",
                        className: "btn-default",
                        callback: function () {

                        }
                    }
                }
            });

        });

        // set these kinds of Diagram properties after initialization, not now
        myDiagram.addDiagramListener("InitialLayoutCompleted", loadDiagramProperties);

        // notice whenever the selection may have changed
        //myDiagram.addDiagramListener("ChangedSelection", function (e) {
        //    enableAll();
        //    //console.log(e.diagram.selection);
        //    //var deviceNode = e.diagram.selection.first();
        //    //console.log(deviceNode);
        //    for (var it = e.diagram.selection.iterator; it.next(); ) {
        //        var node = it.value;  // part is now a Node or a Group or a Link or maybe a simple Part
        //        console.log(node.data.size);
        //        console.log(node.desiredSize);
        //        //node.data.size = new go.Size(16, 16);
        //        node.desiredSize = new go.Size(16, 16);
        //        //Model.setDataProperty
        //    }          
        //});
        // notice when the Paste command may need to be reenabled
        myDiagram.addDiagramListener("ClipboardChanged", function (e) {
            enableAll();
        });

        myDiagram.addDiagramListener("ClipboardPasted", function (e) {
            document.getElementById("myDiagram").focus();
            myDiagram.toolManager.draggingTool.reset();  // remove any guidelines

            var deviceNode = e.diagram.selection.first();
            displayDeviceSelectionDialog(deviceNode);
        });

        // notice whenever a transaction or undo/redo has occurred
        myDiagram.model.addChangedListener(function (e) {
            if (e.isTransactionFinished) enableAll();
        });
        // notice when an object has been dropped from the palette
        myDiagram.addDiagramListener("ExternalObjectsDropped", function (e) {
            document.getElementById("myDiagram").focus();
            myDiagram.toolManager.draggingTool.reset();  // remove any guidelines

            var deviceNode = e.diagram.selection.first();
            displayDeviceSelectionDialog(deviceNode);
        });


    }


    var handlePostDiagram = function () {
        $("#paletteDraggable").hide();
        myDiagram.isModified = false;
        newDocument();
    }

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
            case "CommandButton":
                prefix = btnPrefix;
                break;
            case "Intercom":
                prefix = intercomPrefix;
                break;
            default:
                prefix = devicePrefix;
                break;
        }

        return prefix;
    }

    function displayDeviceSelectionDialog(deviceNode) {
        $.ajax({
            type: "GET",
            url: $("#device-selection-url").val(),
            data: { deviceType: deviceNode.data.item },
            success: function (data) {
                bootbox.dialog({
                    message: data,
                    title: "Device Selection",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () {
                                var textblock = deviceNode.findObject("LABEL");

                                var key = getDeviceTypePrefix(deviceNode.data.item) + $("#device_selection_id_placeholder").val();
                                if (myDiagram.findPartForKey(key)) {
                                    $("#device_selection_error_message").text("This item is already on this floorplan.");
                                    $('.alert-danger', $('#device_selection_form')).show();
                                    return false;
                                }

                                textblock.text = $("#device_selection_name_placeholder").val();
                                deviceNode.data.name = $("#device_selection_name_placeholder").val();
                                deviceNode.data.id = $("#device_selection_id_placeholder").val();                                
                                deviceNode.data.key = getDeviceTypePrefix(deviceNode.data.item) + $("#device_selection_id_placeholder").val();
                                return true;
                            }
                        },
                        main: {
                            label: "Cancel",
                            className: "btn-default",
                            callback: function () {
                                myDiagram.remove(deviceNode);
                            }
                        }
                    }
                });
            }
        });
    }

    function updateBackgroundImage(fullImageName) {
        var baseUrl = $("#application-base-url").val();
        fullImageName = baseUrl + fullImageName;
        myBackground.elt(0).source = fullImageName;
    }


    function newDocument() {        
        if (myDiagram.isModified) {
            bootbox.dialog({
                message: "Want to save changes to your floorplan?<br>If you click \"Don't Save\", all changes made will be discarded.",
                title: "Want to save changes to your floorplan?",
                buttons: {
                    success: {
                        label: "Save",
                        className: "btn-success",
                        callback: function () {
                            saveDocument();
                        }

                    },
                    danger: {
                        label: "Don't Save",
                        className: "btn-danger",
                        callback: function () {
                            resetFloorplan();
                        }
                    },
                    main: {
                        label: "Cancel",
                        className: "btn-default"
                    }
                }
            });
        } else {
            resetFloorplan();
        }
        
    }

    function resetFloorplan() {
        $("#currentFileName").text(newFileName);
        $("#floorplan-group-id").val(0);
        $("#floorplan-id").val(0);
        $("#floorplan-name").val("");
        $("#floorplan-imagepath").val("");
        $("#floorplan-coordinates").val("");
        myBackground.elt(0).source = '';
        myDiagram.model = new go.GraphLinksModel();
        //myDiagram.model.undoManager.isEnabled = true;
        myDiagram.isModified = false;
    }

    function deleteDocument() {
        bootbox.dialog({
            message: "Are you sure you want to delete this floorplan?",
            title: "Delete floorplan",
            buttons: {
                success: {
                    label: "OK",
                    className: "btn-success",
                    callback: function () {

                        var currentFloorplanId = $("#floorplan-id").val();
                        $.ajax({
                            type: "POST",
                            url: $("#file-delete-url").val(),
                            dataType: "json",
                            data: { id: currentFloorplanId },
                            success: function (data) {
                               resetFloorplan();
                            },
                            error: function (XMLHttpRequest, textStatus, errorThrown) {
                                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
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

    function saveAsDocument() {

        $.ajax({
            type: "GET",
            url: $("#file-save-url").val(),
            success: function (data) {
                var floorplanDialog = bootbox.dialog({
                    message: data,
                    title: "Save floorplan",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () {

                                var currentFloorplanId = $("#floorplan-id").val();
                                $("#floorplan-id").val(0);
                                $("#floorplan-name").val($("#dialog-floorplan-name").val());
                                $("#floorplan-group-id").val($("#dialog-floorplanGroupList").val());
                                $.when(asyncSaveAsFloorplan()).done(
                                    function (status) {
                                        if (status == true) {
                                            floorplanDialog.modal('hide');
                                            displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 1, "fa-check");                                            
                                        } else {
                                            $("#floorplan-id").val(currentFloorplanId);
                                        }
                                    }
                                );

                                return false;
                            }
                        },
                        main: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            }
        });

    }

    function saveDocument() {

        if ($("#currentFileName").text() == newFileName) {
            saveAsDocument();
        } else {
            $.when(asyncSaveAsFloorplan()).done(
                function (status) {
                    if (status == true) {
                        displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 1, "fa-check");

                    } else {
                        displayAlert("#alerts-placeholder", "Append", "danger", "Saved successfully.", true, true, false, 0, "fa-warning");
                    }
                }
            );
        }            
    }


    function displayAlert(container, place, type, message, close, reset, focus, closeInSeconds, icon) {
        Metronic.alert({
            container: container,
            place: place, // append or prepent in container 
            type: type, // alert's type
            message: message, // alert's message
            close: close, // make alert closable
            reset: reset, // close all previouse alerts first
            focus: focus, // auto scroll to the alert after shown
            closeInSeconds: closeInSeconds, // auto close after defined seconds
            icon: icon// put icon before the message
        });
    }

    function asyncSaveAsFloorplan() {
        var result = new jQuery.Deferred();
        var str = myDiagram.model.toJson();

        $("#floorplan-coordinates").val(str);
        $.ajax({
            type: "POST",
            url: $("#designer-url").val(),
            dataType: "json",
            data: $("#floorplan-designer-form").serialize(),
            success: function (data) {
                if (data.HasErrors == true) {
                    $("#floorplan-error-message").text(data.ErrorMessage);
                    $('.alert-danger', $('#floorplan-form')).show();
                    result.resolve(false);
                } else {
                    $("#currentFileName").text(data.FloorPlan.Name);
                    $("#floorplan-id").val(data.FloorPlan.Id);
                    var oldhref = $("#monitor-mode").attr('href');
                    oldhref=oldhref.replace("/0", "/" + data.FloorPlan.Id);
                    $("#monitor-mode").removeAttr("href");
                    $("#monitor-mode").prop("href", oldhref);
                    result.resolve(true);
                }
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
                $("#floorplan-error-message").text("A javascript error occured.");
                $('.alert-danger', $('#floorplan-form')).show();
                result.resolve(false);
            }
        });
                
        myDiagram.isModified = false;

        return result.promise();
    }



    function loadFloorplan(floorplanId) {
        if (floorplanId == 0) return;
        $.ajax({
            type: "GET",
            url: $("#open-floorplan-url").val(),
            dataType: "json",
            data: { id: floorplanId },
            success: function (data) {
                var floorplan = data.Floorplan;
                var settings = data.Settings;
                if (floorplan.Id == 0) {

                } else {
                    $("#currentFileName").text(floorplan.Name);
                    $("#floorplan-group-id").val(floorplan.GroupId);
                    $("#floorplan-id").val(floorplan.Id);
                    $("#floorplan-name").val(floorplan.Name);
                    $("#floorplan-imagepath").val(floorplan.ImagePath);
                    $("#floorplan-coordinates").val(floorplan.Coordinates);

                    if (floorplan.ImagePath) {
                        updateBackgroundImage(settings.ImageDirectory + floorplan.ImagePath);
                    }
                    if (floorplan.Coordinates !== null) {
                        myDiagram.model = go.Model.fromJson(floorplan.Coordinates);
                        myDiagram.undoManager.isEnabled = true;
                    }
                }
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            }
        });
    }


    // changes the item of the object
    function rename(obj) {
        myDiagram.startTransaction("rename");
        var newName = prompt("Rename " + obj.part.data.item + " to:");
        myDiagram.model.setDataProperty(obj.part.data, "item", newName);
        myDiagram.commitTransaction("rename");
    }
    // shows/hides gridlines
    // to be implemented onclick of a button
    var updateGridOption = function () {
        myDiagram.startTransaction("grid");
        var grid = document.getElementById("gridlines");
        myDiagram.grid.visible = (grid.checked === true);
        myDiagram.commitTransaction("grid");
    }

    // enables/disables guidelines when dragging

    function updateGuidelinesOption() {
        // no transaction needed, because we are modifying a tool for future use
        var guide = document.getElementById("guidelines");
        if (guide.checked === true) {
            myDiagram.toolManager.draggingTool.isGuidelineEnabled = true;
        } else {
            myDiagram.toolManager.draggingTool.isGuidelineEnabled = false;
        }
    }

    // enables/disables snapping tools, to be implemented by buttons
    function updateSnapOption() {
        // no transaction needed, because we are modifying tools for future use
        var snap = document.getElementById("gridsnap");
        if (snap.checked === true) {
            myDiagram.toolManager.draggingTool.isGridSnapEnabled = true;
            myDiagram.toolManager.resizingTool.isGridSnapEnabled = true;
        } else {
            myDiagram.toolManager.draggingTool.isGridSnapEnabled = false;
            myDiagram.toolManager.resizingTool.isGridSnapEnabled = false;
        }
    }

    // Called by myDiagram.addDiagramListener("InitialLayoutCompleted" ...
    function loadDiagramProperties(e) {
        var pos = myDiagram.model.modelData.position;
        if (pos) myDiagram.position = go.Point.parse(pos);
    }



    $(function () {
        $("#paletteDraggable").draggable({ handle: "#paletteDraggableHandle" }).resizable({
            // After resizing, perform another layout to fit everything in the palette's viewport
            stop: function () { myPalette.layoutDiagram(true); }
        });
    });

    $('input[type="checkbox"][id="gridlines"]').change(function () {
        FloorplanDesigner.toggleGridOption();
    });

    $('input[type="checkbox"][id="guidelines"]').change(function () {
        FloorplanDesigner.toggleGuidelinesOption();
    });

    $('input[type="checkbox"][id="gridsnap"]').change(function () {
        FloorplanDesigner.toggleSnapOption();
    });

    $('#file-open').click(function () {

        $.ajax({
            type: "GET",
            url: $("#flooplan-selection-url").val(),
            success: function (data) {
                bootbox.dialog({
                    message: data,
                    title: "Select a floorplan",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () {
                                loadFloorplan($("#floorplan-selection-list").val());
                            }
                        },
                        main: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            }
        });
    });

    var initSliders = function () {
        
        $("#slider").kendoSlider();
        var slider = $("#slider").getKendoSlider();
        slider.wrapper.css("width", "600px");
        slider.resize();
     
    }

    $("#upload-background").click(function () {
        $.ajax({
            type: "GET",
            url: $("#background-selection-url").val(),
            data: { floorplanId: $("#floorplan-id").val() },
            success: function (data) {
                bootbox.dialog({
                    message: data,
                    title: "Select a file",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success"
                        },
                        main: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            }
        });
    });

    $('#file-new').click(function () {
        newDocument();
    });

    $('#file-save').click(function () {
        saveDocument();
    });

    $('#file-save-as').click(function () {
        saveAsDocument();
    });

    $('#file-delete').click(function () {        
        deleteDocument();
    });

    $('#edit-undo').click(function () {
        myDiagram.commandHandler.undo();
    });


    $('#edit-redo').click(function () {
        myDiagram.commandHandler.redo();
    });

    $('#edit-select-all').click(function () {
        myDiagram.commandHandler.selectAll();
    });
    $('#edit-cut').click(function () {
        myDiagram.commandHandler.cutSelection();
    });

    $('#edit-copy').click(function () {
        myDiagram.commandHandler.copySelection();
    });

    $('#edit-paste').click(function () {
        myDiagram.commandHandler.pasteSelection();
    });

    $('#edit-delete').click(function () {
        myDiagram.commandHandler.deleteSelection();
    });

    $('#add-devices').click(function () {
        if ($("#paletteDraggable").is(':visible')) {
            $("#paletteDraggable").hide();
        } else {
            $("#paletteDraggable").show();
        }
    });

    return {
        init: function () {
            handleDiagram();
            handlePostDiagram();
            initSliders();            
        },
        toggleGridOption: function () {
            updateGridOption();
        },
        toggleGuidelinesOption: function () {
            updateGuidelinesOption();
        },
        toggleSnapOption: function () {
            updateSnapOption();
        },
        setBackgroundImage: function (fullImageName) {
            updateBackgroundImage(fullImageName);
        },
        setFloorplan: function (id) {
            loadFloorplan(id);
        }
    };
}();
