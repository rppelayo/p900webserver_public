//Used in Design.cshtml
var CardDesigner = function () {

    var newFileName = "new file";
    var myDiagram;
    var myPalette;
    var frontBg;
    var backBg;
    var diagramBg;
    var bgPanel;
    var bgPanelImage;
    var $$ = go.GraphObject.make;
    var canvasWidth = 993;
    var canvasHeight = 633;

    var initCanvas = function () {

            //-------------------------------------- front case ----------------------------------------------
            myDiagram =
                  $$(go.Diagram, "canvas",  // must name or refer to the DIV HTML element
                    {
                        allowDrop: true,
                        initialScale: 1.0,
                        minScale: 1,
                        maxScale: 3,
                        initialContentAlignment: go.Spot.Center                     
                    }
                    );

             diagramBg = $$(go.Part,  // this Part is not bound to any model data
                 {
                     layerName: "Background", position: new go.Point(0, 0),
                     selectable: false, pickable: false, canMove: false,
                     defaultAlignment: go.Spot.Center
                 },

                  $$(go.Shape,
                        {
                            name: "bgcolor",  // named so that the above properties can refer to this particular GraphObject
                            figure: "None",  // the name of the Shape figure, which automatically gives the Shape a Geometry
                            width: canvasWidth, height: canvasHeight,
                            fill: "white",
                            //stroke: "white"
                            visible:false
                        }),

                $$(go.Picture,
                {
                    name: "bgimg",
                    width: canvasWidth, height: canvasHeight,
                    imageStretch: go.GraphObject.Fill,
                    background: "white"
                   
                })
            );            
            
             myDiagram.add(diagramBg);
             initCommandHandler();
    }


    var initCommandHandler = function(){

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
    }

   


    var handleDiagram = function () {

        initCanvas();          
        
        //----------------- templates -----------------------------------------------------

        myDiagram.nodeTemplateMap.add("SHAPE",
         $$(go.Node, "Spot",
            {
                locationSpot: go.Spot.Center, locationObjectName: "SHAPE",
                selectionAdorned: false,  // no selection handle when selected
                resizable: true, resizeObjectName: "SHAPE",  // user can resize the Shape
                rotatable: true, rotateObjectName: "SHAPE",  // user can rotate the Shape without rotating the label
                layoutConditions: go.Part.LayoutStandard & ~go.Part.LayoutNodeSized  // don't re-layout when node changes size
            },
           new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
           new go.Binding("desiredSize", "fsize").makeTwoWay(go.Point.stringify),
             $$(go.Shape, "Circle",
               {
                   fill: "white",
                   stroke: "black",
                   name: "SHAPE",
                   strokeWidth: 3,
                   width: 30,
                   height: 30
               },
               new go.Binding("figure", "figure").makeTwoWay(go.Shape.figure),
               new go.Binding("fill", "fillColor").makeTwoWay(go.Shape.fill),
               new go.Binding("stroke", "borderColor").makeTwoWay(go.Shape.stroke),
               new go.Binding("strokeWidth", "borderWidth").makeTwoWay(go.Shape.strokeWidth),
               new go.Binding("desiredSize", "size").makeTwoWay(go.GraphObject.desiredSize)
           ))
         );

        myDiagram.nodeTemplateMap.add("FREETEXT",
            $$(go.Part, "Auto",
            {

            },
            new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
           
            $$(go.TextBlock,
                {
                    name: "TEXT",
                    wrap: go.TextBlock.WrapFit,                    
                    textAlign: "center",
                    editable: true,
                    font: "normal 400 24px Verdana",                    
                    stroke: "black",
                   // desiredSize: new go.Size(32, 32),
                    margin: 8,
                    isUnderline: false
                },
               // new go.Binding("desiredSize", "size"),
                new go.Binding("text", "txt").makeTwoWay(go.TextBlock.text),
                new go.Binding("stroke", "stroke").makeTwoWay(go.TextBlock.stroke),
                new go.Binding("font", "font").makeTwoWay(go.TextBlock.font),
                new go.Binding("textAlign", "textAlign").makeTwoWay(go.TextBlock.textAlign),
                new go.Binding("isUnderline", "isUnderline").makeTwoWay(go.TextBlock.isUnderline),
                new go.Binding("margin", "margin").makeTwoWay()
            )            
            ));

        myDiagram.nodeTemplateMap.add("DBFIELD",
            $$(go.Part, "Auto",
            {
                resizable: true, resizeObjectName: "TEXT",  // user can resize the Shape
                rotatable: true, rotateObjectName: "TEXT"  // user can rotate the Shape without rotating the label
            },
            new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
            new go.Binding("desiredSize", "fsize").makeTwoWay(go.Point.stringify),
            $$(go.TextBlock,
                {
                    name: "TEXT",
                    textAlign: "center",
                    wrap: go.TextBlock.WrapFit,
                    editable: false,
                    font: "normal 400 10px Arial",
                    visible: false,
                    isUnderline: false
                },
                new go.Binding("desiredSize", "size").makeTwoWay(go.GraphObject.desiredSize),
                new go.Binding("text", "txt").makeTwoWay(),
                new go.Binding("stroke", "stroke").makeTwoWay(go.TextBlock.stroke),
                new go.Binding("font", "font").makeTwoWay(go.TextBlock.font),
                new go.Binding("visible", "showText").makeTwoWay(),
                new go.Binding("textAlign", "textAlign").makeTwoWay(go.TextBlock.textAlign),
                new go.Binding("isUnderline", "isUnderline").makeTwoWay(go.TextBlock.isUnderline)
            ),
            $$(go.Picture,
            {
                name: "IMG",
                desiredSize: new go.Size(32, 32),
                source: $('#hidImg').val() +"/database.png",
                visible: true,
                margin: 8
            },
            new go.Binding("visible", "showIcon").makeTwoWay(),
            new go.Binding("margin", "margin").makeTwoWay()
            )
            ));


        myDiagram.nodeTemplateMap.add("USERPHOTO",
            $$(go.Part, "Auto",
            {
                //locationSpot: go.Spot.Center,
                locationObjectName: "USERPHOTO",
                //  selectionAdorned: false,  // no selection handle when selected
                resizable: true, resizeObjectName: "IMG",  // user can resize the Shape
                rotatable: true, rotateObjectName: "IMG",  // user can rotate the Shape without rotating the label
                layoutConditions: go.Part.LayoutStandard & ~go.Part.LayoutNodeSized  // don't re-layout when node changes size
            },
            new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
            new go.Binding("desiredSize", "fsize").makeTwoWay(go.Point.stringify),
                $$(go.Picture,
                {
                    name: "IMG",
                    source: $('#hidImg').val()+ "/user_thumbnail.png",
                    desiredSize: new go.Size(32, 32),
                    margin: 8
                },
            new go.Binding("source", "source").makeTwoWay(),
            new go.Binding("desiredSize", "size").makeTwoWay(go.GraphObject.desiredSize),
            new go.Binding("margin", "margin").makeTwoWay()
            )
        ));

        myDiagram.nodeTemplateMap.add("IMAGE",
            $$(go.Part, "Auto",
            {
                //locationSpot: go.Spot.Center,
                locationObjectName: "USERPHOTO",
                //  selectionAdorned: false,  // no selection handle when selected
                resizable: true, resizeObjectName: "IMG",  // user can resize the Shape
                rotatable: true, rotateObjectName: "IMG",  // user can rotate the Shape without rotating the label
                layoutConditions: go.Part.LayoutStandard & ~go.Part.LayoutNodeSized  // don't re-layout when node changes size
            },
            new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
                $$(go.Picture,
                {
                    name: "IMG",
                    desiredSize: new go.Size(32, 32),
                    source: $('#hidImg').val()+ "/photo.png",
                    visible: true,
                    imageStretch: go.GraphObject.Fill,
                    margin: 8
                },
            new go.Binding("source", "source").makeTwoWay(),
            new go.Binding("desiredSize", "size").makeTwoWay(go.GraphObject.desiredSize),
            new go.Binding("margin", "margin").makeTwoWay()
            )));

        myDiagram.nodeTemplateMap.add("BARCODE",
            $$(go.Part, "Auto",
            {
                resizable: true, resizeObjectName: "IMG",  // user can resize the Shape
                rotatable: true, rotateObjectName: "IMG",  // user can rotate the Shape without rotating the label
                text: "cardholderid"
            },
            new go.Binding("location", "loc", go.Point.parse).makeTwoWay(go.Point.stringify),
            new go.Binding("desiredSize", "outersize").makeTwoWay(go.GraphObject.desiredSize),
            new go.Binding("text", "title").makeTwoWay(go.Point.stringify),
            $$(go.Shape, "Rectangle",
               {
                   name: "BGBOX",
                   fill: "white",
                   stroke: "white",
                   strokeWidth: 1,
                   visible: false
               },
               new go.Binding("visible", "boxvisible").makeTwoWay(),
               new go.Binding("desiredSize", "innersize").makeTwoWay(go.GraphObject.desiredSize)
               ),
            $$(go.Panel, "Vertical",
                $$(go.Picture,
                {
                    name: "IMG",
                    desiredSize: new go.Size(32, 32),
                    source: $('#hidImg').val()+ "/barcode.png",
                    visible: true,
                    margin: 8
                },

            new go.Binding("source", "source").makeTwoWay(),
            new go.Binding("margin", "margin").makeTwoWay(go.GraphObject.margin),
            new go.Binding("desiredSize", "codesize").makeTwoWay(go.GraphObject.desiredSize)
            )
            ,
            $$(go.TextBlock,
            {
                name: "TEXT",
                wrap: go.TextBlock.None,
                editable: false,
                font: "normal 400 5pt Arial",
                visible: false,
                background: 'white',
                isMultiline: true,
                textAlign: "center",
                margin: 4,
                text:""
            },
            new go.Binding("text", "txt").makeTwoWay(),           
            new go.Binding("visible", "txtvisible").makeTwoWay(),           
            new go.Binding("stroke", "stroke").makeTwoWay(go.TextBlock.stroke),
            new go.Binding("font", "font").makeTwoWay(go.TextBlock.font),
            new go.Binding("visible", "showText").makeTwoWay(),
            new go.Binding("textAlign", "textAlign").makeTwoWay(go.TextBlock.textAlign),
            new go.Binding("isUnderline", "isUnderline").makeTwoWay(go.TextBlock.isUnderline))
            )));

        //);

        //----------------- end templates -----------------------------------------------------
       
        
        // brushes for furniture structures
        var wood = $$(go.Brush, go.Brush.Linear, { 0: "#964514", 1: "#5E2605" });
        var wall = $$(go.Brush, go.Brush.Linear, { 0: "#A8A8A8", 1: "#545454" });
        var blue = $$(go.Brush, go.Brush.Linear, { 0: "#42C0FB", 1: "#009ACD" });
        var metal = $$(go.Brush, go.Brush.Linear, { 0: "#A8A8A8", 1: "#474747" });
        var green = $$(go.Brush, go.Brush.Linear, { 0: "#9CCB19", 1: "#698B22" });


        //------------------- pallete ------------------------------------------

        ////// initialize the Palette that is on the left side of the page
        myPalette =
          $$(go.Palette, "myPalette",  // must name or refer to the DIV HTML element
            {                
                nodeTemplateMap: myDiagram.nodeTemplateMap,  // share the templates used by myDiagram
                model: new go.GraphLinksModel([  // specify the contents of the Palette
                  //{ category: "SHAPE", figure: "Rectangle" },
                  //{ category: "SHAPE", figure: "Circle" },
                //  { category: "SHAPE", figure: "LineH" },
                 // { category: "SHAPE", figure: "LineV" },
                  //{ category: "SHAPE", figure: "Line1", size: new go.Size(15, 15) },
                  //{ category: "SHAPE", figure: "Line2", size: new go.Size(18, 18) },
                  { category: "FREETEXT", txt: "Tt", margin:8}, //size: new go.Size(32,32) },
                  { category: "IMAGE", fsize: new go.Size(30, 30), margin:8 },
                  { category: "DBFIELD", showIcon: true, showText: false, margin: 8 },
                  { category: "USERPHOTO", size: new go.Size(30, 30), margin: 8 },
                  { category: "BARCODE" }//, txtvisible: false, margin: 8, boxvisible: false, }
                ])
            });

        //------------------- end pallete ----------------------------------------

        function setControlGeneralProperties(width,height)
        {            
            $('#spnControlWidth').spinner("value",width);
            $('#spnControlHeight').spinner("value",height);
        }

        function bgSelectListener(e)
        {
            myDiagram.clearSelection();

            $('#secCardProp').css("display", "block");
            $('#secControlProp').css("display", "none");                      
        
            bgPanelImage = diagramBg.findObject('bgimg');                                                       

            if (bgPanelImage != null)
            {
                $('#spnCardWidth').spinner('value', bgPanelImage.width);
                $('#spnCardHeight').spinner('value', bgPanelImage.height);
                $('#clrBg').colorpicker('setValue', bgPanelImage.background);
            }
                      
        }

        function toogleBootstrapSwitch()
        {

        }

        //get properties when an object selected
        function selectionListener(e) {
                        
            $('#secCardProp').css("display", "none");
            $('#secControlProp').css("display", "block");
            $('#secGenProperties').css("display", "block");

            var newNode = e.diagram.selection.first();
            if (newNode != null) {
                
                switch (newNode.data.category) {

                    case "SHAPE":
                        {
                            var obj = newNode.findObject("SHAPE");                           
                        }
                        break;                   
                    case "FREETEXT":
                    case "DBFIELD":
                    case "BARCODE":
                        {
                            $('#secTextProperties').css("display", "block");
                            
                            var obj = newNode.findObject("TEXT");                            
                            setControlGeneralProperties(obj.width, obj.height);
                            console.log(obj.font);
                            setSampleTextFont(obj.font);
                           
                           var ftSz = $('#sampleText').css("font-size").replace("px", "");                           
                            $('#spnFontSz').spinner("value", ftSz);
                           
                            $('#selFontFace').select2("val", $('#sampleText').css("font-family"));

                           if ($('#sampleText').css("font-weight") == "bold" || $('#sampleText').css("font-weight") == "700") {
                                if (!$('#chkBold').is(":checked"))
                                    $("#chkBold").bootstrapSwitch('toggleState');
                            }
                            else {
                                if ($('#chkBold').is(":checked"))
                                    $("#chkBold").bootstrapSwitch('toggleState');
                            }

                            if ($('#sampleText').css("font-style") == "italic") {
                                if (!$('#chkItalic').is(":checked"))
                                    $("#chkItalic").bootstrapSwitch('toggleState');
                            }
                            else {
                                if ($('#chkItalic').is(":checked"))
                                    $("#chkItalic").bootstrapSwitch('toggleState');
                            }
                           
                           // //undeline                          
                            if (obj.isUnderline) {
                                if (!$('#chkUnderline').is(":checked"))
                                    $("#chkUnderline").bootstrapSwitch('toggleState');
                            }
                            else {
                                if ($('#chkUnderline').is(":checked"))
                                    $("#chkUnderline").bootstrapSwitch('toggleState');
                            }                                

                            //text align                         
                            $('#selAlignment').val(obj.textAlign);
                            $('#selAlignment').change();

                            if (newNode.data.category != "FREETEXT")
                                $('#secDbProperties').css("display", "block");
                            else                           
                                $('#secDbProperties').css("display", "none");                                
                            

                            if (newNode.data.category == "FREETEXT")
                                $('#secGenProperties').css("display", "none");
                                                                            
                        }
                        break
                    case "USERPHOTO":
                    case "IMAGE":                    
                        {
                            $('#secTextProperties').css("display", "none");
                            $('#secDbProperties').css("display", "none");

                            var obj = newNode.findObject("IMG");                                                   
                            setControlGeneralProperties(obj.width, obj.height);
                        }
                        break;                    
                }
            }
        }

        //reset object when dropped to canvas
        function droppedListener(e) {

            var newNode = e.diagram.selection.first();

            switch (newNode.data.category) {

                case "FREETEXT":
                    {
                        
                        var obj = newNode.findObject("TEXT");
                        obj.margin = 0;
                        obj.font = "normal 400 12px Verdana";
                        obj.text = "Insert text here";
                        obj.width = "100px";
                        obj.height = "20px";
                        obj.wrap = go.TextBlock.WrapFit;
                        setSampleTextFont(obj.font);                    
                        $('#spnFontSz').spinner("value", 12);
                        setControlGeneralProperties(obj.width, obj.height);
                    }
                    break;
                case "DBFIELD":                
                    {                        
                        var obj = newNode.findObject("TEXT");
                        obj.text = "$CardholderId$";
                        obj.visible = true;
                        obj.width = 100;
                        obj.height = 20;
                        obj.wrap = go.TextBlock.WrapFit;
                        obj.margin = 0;
                        setControlGeneralProperties(obj.width, obj.height);

                        var obj1 = newNode.findObject("IMG");
                        obj1.visible = false;
                    }
                    break
                case "IMAGE":
                    {
                        var obj = newNode.findObject("IMG");
                        obj.desiredSize = new go.Size(100, 100);
                        obj.margin = 0;
                        obj.source = $('#hidImg').val() + '/photo.png';
                        openGalleryModal();
                        setControlGeneralProperties(obj.desiredSize.width, obj.desiredSize.height);
                    }
                    break;
                case "USERPHOTO":
                    {
                        var obj = newNode.findObject("IMG");
                        obj.source = "data:image/png;base64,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";
                        obj.desiredSize = new go.Size(100, 100);
                        obj.margin = 0;
                        setControlGeneralProperties(obj.desiredSize.width, obj.desiredSize.height);
                    }
                    break;
                case "BARCODE":
                    {
                        $('#barcode').text('H0069434Y');
                        $('.barcode39').barcode({ code: 'code39' });
                        var src = $('#barcode').find("img").attr('src');                        
                        var obj = newNode.findObject("IMG");
                        obj.width = 200;
                        obj.height = 25;
                        obj.source = src;
                        obj.margin.top = 4;
                        obj.margin.bottom = 2;
                        obj.margin.left = 15;
                        obj.margin.right = 15;
                        var txt = newNode.findObject("TEXT");
                        txt.text = "$CardholderId$";
                        txt.visible = true;
                        var box = newNode.findObject("BGBOX");
                        box.visible = true;
                        setControlGeneralProperties(obj.width, obj.height);
                    }
            }
        }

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

        
        // set these kinds of Diagram properties after initialization, not now
        myDiagram.addDiagramListener("InitialLayoutCompleted", loadDiagramProperties);

        myDiagram.addDiagramListener("BackgroundSingleClicked", function (e) {            
            bgSelectListener(e);
        });

        //myDiagram.addDiagramListener("ExternalObjectsDropped", function (e) {
        //    myPalette.clearSelection();
        //});

        // notice whenever the selection may have changed
        myDiagram.addDiagramListener("ChangedSelection", function (e) {
            enableAll();
            selectionListener(e);
        });

        // notice whenever the selection may have changed
        myPalette.addDiagramListener("ObjectSingleClicked", function (e) {
            myDiagram.clearSelection();
        });        

        // notice when the Paste command may need to be reenabled
        myDiagram.addDiagramListener("ClipboardChanged", function (e) {
            enableAll();
        });

        function getFocus()
        {
            document.getElementById("canvas").focus();           
        }

        myDiagram.addDiagramListener("ClipboardPasted", function (e) {
            getFocus();
            myDiagram.toolManager.draggingTool.reset();  // remove any guidelines

            var deviceNode = e.diagram.selection.first();
            
        });

        // notice whenever a transaction or undo/redo has occurred
        myDiagram.model.addChangedListener(function (e) {
            if (e.isTransactionFinished) enableAll();
        });
        // notice when an object has been dropped from the palette
        myDiagram.addDiagramListener("ExternalObjectsDropped", function (e) {

            getFocus();
            myDiagram.toolManager.draggingTool.reset();  // remove any guidelines
            droppedListener(e);            
        });


        //set backFace       
        //initBackFace();
    }

    var handlePostDiagram = function () {
      //  $("#paletteDraggable").hide();
        myDiagram.isModified = false;
        newDocument();
    }
          
    function newDocument() {
       
        if (myDiagram.isModified) {
            bootbox.dialog({
                message: "Want to save changes to your template?<br>If you click \"Don't Save\", all changes made will be discarded.",
                title: "Want to save changes to your floorplan?",
                buttons: {
                    success: {
                        label: "Save",
                        className: "btn-success",
                        callback: function () {
                            saveDocument();
                            resetNewTemplate();
                        }
                    },
                    danger: {
                        label: "Don't Save",
                        className: "btn-danger",
                        callback: function () {
                            // loads a blank diagram
                            resetNewTemplate();                          
                        }
                    },
                    main: {
                        label: "Cancel",
                        className: "btn-default"
                    }
                }
            });
        } else {
            resetNewTemplate();
        }

    }

    function resetNewTemplate()
    {
        $("#FrontFace_Id").val("");
        $("#FrontFace_Coordinates").val("");
        $("#FrontFace_DesignId").val("");
        $("#FrontFace_BackColor").val("#ffffff");
        $("#FrontFace_BackgroundImage").val("");
        $("#FrontFace_Face").val("1");
        $("#BackFace_Id").val("");
        $("#BackFace_DesignId").val("");
        $("#BackFace_Coordinates").val("");
        $("#BackFace_BackColor").val("#ffffff");
        $("#BackFace_BackgroundImage").val("");
        $("#BackFace_Face").val("0");
        $("#Template_Screenshot").val("");                      
        $("#Template_Id").val("0");
        $("#Template_Name").val("");                                       
        $("#Template_Width").val(canvasWidth);                    
        $("#Template_Height").val(canvasHeight);
        $("#curr_template_name").val("New Template");
        if (!$('#switchFace').is(":checked"))
            $("#switchFace").bootstrapSwitch('toggleState');

        diagramBg.elt(1).source = '';        
        myDiagram.model = new go.GraphLinksModel();        
        myDiagram.model.undoManager.isEnabled = true;
        diagramBg.findObject('bgimg').width = canvasWidth;
        diagramBg.findObject('bgimg').height = canvasHeight;
        diagramBg.findObject('bgimg').source = "";
        diagramBg.findObject('bgimg').background = "#ffffff";
        myDiagram.isModified = false;       
        $('#FrontFace_Coordinates').val(myDiagram.model.toJson());
        $('#BackFace_Coordinates').val(myDiagram.model.toJson());

        $('#secCardProp').css("display", "normal");
        $('#secControlProp').css("display", "none");
        $('#secGenProperties').css("display", "none");
        $('#spnCardWidth').spinner('value', canvasWidth);
        $('#spnCardHeight').spinner('value', canvasHeight);
    }

    function saveDocument() {
        
        if ($('#Template_Id').val() == '0') {
            saveAsDocument();
        } else {
            $.when(asyncSaveAsTemplate()).done(
                function (status) {
                    alert(status);
                    if (status == true) {
                        displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 1, "fa-check");
                        myDiagram.isModified = false;
                    } else {
                        displayAlert("#alerts-placeholder", "Append", "danger", "Saved successfully.", true, true, false, 0, "fa-warning");
                    }
                }
            );
        }
    }

    function asyncSaveAsTemplate() {

        var result = new jQuery.Deferred();       
               
        if ($('#switchFace').is(":checked"))
        {
            $('#Template_Screenshot').val(myDiagram.makeImageData({ scale: 1 }));
            $('#FrontFace_Coordinates').val(myDiagram.model.toJson());
        }            
        else
        {            
            $('#BackFace_Coordinates').val(myDiagram.model.toJson());

            $("#switchFace").bootstrapSwitch('toggleState');
            $('#Template_Screenshot').val(myDiagram.makeImageData({ scale: 1 }));
        }            

        $('#Template_Name').val($('#curr_template_name').val()); 
        var dataArray = $("#face_form").serialize();

        $.ajax({
            type: "POST",
            url: $("#hidControllerUrl").val() + "/SaveTemplate",
            data: dataArray,
            dataType: 'JSON',
            traditional: true,
            success: function (obj) {               
                $('#Template_Id').val(obj.Id);
                $('#FrontFace_DesignId').val(obj.Id);
                $('#BackFace_DesignId').val(obj.Id);
                $('#Template_Name').val(obj.Name);

                displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 3, "fa-check");
            },
            error: function () {
                alert('error');
            }
        });

        myDiagram.isModified = false;

        return result.promise();
    }   


    function saveAsDocument() {

        $.ajax({
            type: "GET",
            url: $("#hidControllerUrl").val() + "/SaveAs",
            success: function (data) {
                var floorplanDialog = bootbox.dialog({
                    message: data,
                    title: "Save template",
                    buttons: {
                        success: {
                            label: "OK",
                            className: "btn-success",
                            callback: function () {
                                $('#curr_template_name').val($('#t_Name').val());                                   
                                $.when(asyncSaveAsTemplate()).done(
                                    function (status) {
                                        if (status == true) {
                                            displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 1, "fa-check");
                                        } else {
                                            displayAlert("#alerts-placeholder", "Append", "danger", "Saved successfully.", true, true, false, 0, "fa-warning");
                                        }
                                    }
                                );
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

    function deleteDocument(templateId) {

        if (templateId == 0)
            templateId = $('#FrontFace_DesignId').val();

        if (templateId != 0) {
            bootbox.dialog({
                message: "Are you sure to delete this template?",
                title: "Delete Template",
                buttons: {
                    success: {
                        label: "Delete",
                        className: "btn-success",
                        callback:
                            function () {
                            $.ajax({
                                type: "GET",
                                url: $("#hidControllerUrl").val() + "/DeleteTemplate",
                                data: { id: $('#FrontFace_DesignId').val() },
                                success: function (data) {                                    
                                    myDiagram.isModified = false;
                                    newDocument();
                                },
                                error: function (err) { alert(err);}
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
        
    }

   // displayAlert("#alerts-placeholder", "Append", "success", "Saved successfully.", true, true, false, 1, "fa-check");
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

    function loadTemplateFaces(templateId, face) {

        if (templateId == 0) return;

        $.ajax({
            type: "GET",
            url: $("#hidControllerUrl").val() + "/GetTemplate",
            dataType: "json",
            data: { id: templateId },
            success: function (data) {
                var templateData = data.Template;
                var frontFaceData = data.FrontFace;
                var backFaceData = data.BackFace;
                if (templateData.Id == 0) {

                } else {
                    $("#FrontFace_Id").val(frontFaceData.Id);
                    $("#FrontFace_Coordinates").val(frontFaceData.Coordinates);
                    $("#FrontFace_DesignId").val(frontFaceData.DesignId);
                    $("#FrontFace_BackColor").val(frontFaceData.BackColor);
                    $("#FrontFace_BackgroundImage").val(frontFaceData.BackgroundImage);
                    $("#FrontFace_Face").val(frontFaceData.Face);
                    $("#BackFace_Id").val(backFaceData.Id);
                    $("#BackFace_DesignId").val(backFaceData.DesignId);
                    $("#BackFace_Coordinates").val(backFaceData.Coordinates);
                    $("#BackFace_BackColor").val(backFaceData.BackColor);
                    $("#BackFace_BackgroundImage").val(backFaceData.BackgroundImage);
                    $("#BackFace_Face").val(backFaceData.Face);
                    $("#Template_Screenshot").val(templateData.Screenshot);                    
                    $("#Template_Id").val(templateData.Id);                   
                    $("#Template_Name").val(templateData.Name);
                    $("#Template_Width").val(templateData.Width);
                    $("#Template_Height").val(templateData.Height);
                    $("#curr_template_name").val(templateData.Name);

                                      
                    if (myDiagram.Coordinates !== null) {
                      
                        diagramBg.findObject('bgimg').width = templateData.Width;
                        diagramBg.findObject('bgimg').height = templateData.Height;
                        $('#spnCardWidth').spinner('value', templateData.Width);
                        $('#spnCardHeight').spinner('value', templateData.Height);
                        
                        //if toogle show back, set to front
                        if (!$('#switchFace').is(":checked"))
                            $("#switchFace").bootstrapSwitch('toggleState');

                        diagramBg.findObject('bgimg').background = frontFaceData.BackColor;
                        diagramBg.findObject('bgimg').source = frontFaceData.BackgroundImage;                            
                        myDiagram.model = go.Model.fromJson(frontFaceData.Coordinates);                       
                                                 
                        myDiagram.undoManager.isEnabled = true;
                        myDiagram.clearSelection();
                        $('#secCardProp').css("display", "normal");
                        $('#secControlProp').css("display", "none");
                        $('#secGenProperties').css("display", "none");
                    }                   
                }
            },
            error: function (XMLHttpRequest, textStatus, errorThrown) {
                console.error(XMLHttpRequest.responseText + ' ' + textStatus + ' ' + errorThrown);
            }
        });

        return true;
       // var my_dialog = $('.bootbox .modal .fade .in').dialog({});//options, etc
       // alert(my_dialog.html());
       // my_dialog.close();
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

    function openGalleryModal() {

        var controllerUrl = $('#hidControllerUrl').val() + "/ImageBrowser";
    
        $.ajax({
            type: "GET",
            url: controllerUrl ,           
            success: function (data) {
         
                bootbox.dialog({
                    message: data,
                   title: "Select a file",
                    buttons: {
                        success: {
                            label: "Set as background",
                            className: "btn-success",
                            callback: function () { setBackground($('#selImg').html()); }
                        },
                        main: {
                            label: "Insert image",
                            className: "btn-success",
                            callback: function () { insertPicture($('#selImg').html()); }
                        },
                        danger: {
                            label: "Cancel",
                            className: "btn-default"
                        }
                    }
                });
            }
        });

    }

  

    $('input[type="checkbox"][id="gridlines"]').change(function () {
        myDiagram.toggleGridOption();
    });

    $('input[type="checkbox"][id="guidelines"]').change(function () {
        myDiagram.toggleGuidelinesOption();
    });

    $('input[type="checkbox"][id="gridsnap"]').change(function () {
        myDiagram.toggleSnapOption();
    });

    $('#file-open').click(function () {

        controllerUrl = $('#hidControllerUrl').val();
        
        $.ajax({            
            type: "GET",
            url: controllerUrl + "/Templates",
            success: function (data) {
                bootbox.dialog({
                    message: data,
                    title: "Select a template",
                    buttons: {                       
                        success: {
                            label: "Select",
                            className: "btn-success",
                            callback: function () { loadTemplateFaces($('#selTemplates').val(), 'front'); }
                        },                        
                        danger: {
                            label: "Cancel",
                            className: "btn-default"
                        }                        
                    }
                });
            }
        });
    });



    $("#designer-gallery").click(function () {
        openGalleryModal();    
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

   

    //-------------------------------- text editor ----------------------------------------   

    function getSampleTextFont()
    {
        return $('.sampleText').css('font-style') + " " + $('.sampleText').css('font-weight') + " " + $('.sampleText').css('font-size') + " " + $('.sampleText').css('font-family')
    }

    function setSampleTextFont(fontStyle) {
        var parts = fontStyle.split(' ');
        $('.sampleText').css('font-style', parts[0]);
        $('.sampleText').css('font-weight', parts[1]);
        $('.sampleText').css('font-size', parts[2]);
        $('.sampleText').css('font-family', parts[3]);
    }

    $('#chkBold').on('switchChange.bootstrapSwitch', function (event, state) {

        if (state)
            $('.sampleText').css("font-weight", "bold");
        else
            $('.sampleText').css("font-weight", "normal");

        var sel = myDiagram.selection;

        var obj = sel.first();
        if (obj != null) {
            var txt = obj.findObject("TEXT");
            if (txt != null) {
                txt.font = getSampleTextFont();
            }
        }

    });

    $('#chkItalic').on('switchChange.bootstrapSwitch', function (event, state) {

        if (state)
            $('.sampleText').css("font-style", "italic");
        else
            $('.sampleText').css("font-style", "normal");


        var sel = myDiagram.selection;

        var obj = sel.first();
        if (obj != null) {
            var txt = obj.findObject("TEXT");
           // console.log($('.sampleText').css('font'));
            if (txt != null) {
                txt.font = getSampleTextFont();
            }
        }

    });


     $('#chkUnderline').on('switchChange.bootstrapSwitch', function (event, state) {

        var obj = myDiagram.selection.first();
        if (obj != null)
            var txt = obj.findObject("TEXT");

        if (state) {
            $('.sampleText').css("text-decoration", "underline");
            if (txt != null)
                txt.isUnderline = true;
        }
        else {
            $('.sampleText').css("text-decoration", "none");
            if (txt != null)
                txt.isUnderline = false;
        }

    });

    $('#selAlignment').change(function (e) {

        $('.sampleText').css("text-align", $(this).val());

        var sel = myDiagram.selection;

        var obj = sel.first();
        if (obj != null) {
            var txt = obj.findObject("TEXT");
            if (txt != null)
                txt.textAlign = $(this).val();
        }

    });


    $('#selFontFace').change(function() {

        var font = $(this).val();
        $('.sampleText').css("font-family", font);

        var obj = myDiagram.selection.first();
        if (obj != null) {
            var txt = obj.findObject("TEXT");
            if (txt != null) {
                console.log(font);
                txt.font = getSampleTextFont();
            }
        }
    });

    $('.fontSize').click(function () {
        
        var sz = $('#txtFontSize').val() + 'px';
        $('div #sampleText').css("font-size", sz);      

        var obj = myDiagram.selection.first();
        if (obj != null) {            
            var txt = obj.findObject("TEXT");
            if (txt != null) {                
                txt.font = getSampleTextFont();
            }
        }
    });

    $('#clrFont').colorpicker().on('changeColor', function (ev) {

        var color = ev.color.toHex();

        $('.sampleText').css("text-decoration-color", color)       

        var obj = myDiagram.selection.first();
        if (obj != null) {
            var txt = obj.findObject("TEXT");
            if (txt != null) {
                txt.stroke = color;
            }
        }
    });

    function textStyleOnSelect() {
        var style = $('#textStyle').val();

        $('.sampleText').css("text-transform", style)

        var sel = myDiagram.selection;
    }


    //-------------------------------------------------------------- end text editor -----------------------------------------------
    //---------------------------------- db editor ---------------------------------------------------------------------

    $('#selDBField').change(function () {        
      
        var field = $(this).val();
        var txt;    
        var sel = myDiagram.selection;       
        var obj = sel.first();
        if (obj != null && obj.category == "DBFIELD") {
            txt = obj.findObject("TEXT");
            if (txt != null) {
                txt.text = field;
            }
        }

        if (field.indexOf('Date') > -1) {
            $('#secDBFieldFormat').css("display", "normal");                   
            if (txt != null)
                txt.text = '$' + field.replace('$','') + '^dddd/mm/yyyy$';        
        }
    });

    $('#selDBFieldFormat').change(function () {

        var sel = myDiagram.selection;
        var txt;

        var obj = sel.first();
        if (obj != null && obj.category == "DBFIELD") {
            txt = obj.findObject("TEXT");
            if (txt != null) {
                var temp = txt.text.split('^')[0];               
                txt.text = '$' + temp.replace('$', '') + '^' + $(this).val() + '$';
            }
        }
    });

    //----------------------------------- end db editor -------------------------------------------
    //------------------------------------size control----------------------------------------

    $('.spnCardSize').click(function () {       
       
        var bgPanelImage = diagramBg.findObject('bgimg');

        if (bgPanelImage != null) {
            bgPanelImage.width = $('#txtCardWidth').val();
            bgPanelImage.height = $('#txtCardHeight').val();
            $("#Template_Width").val(bgPanelImage.width);
            $("#Template_Height").val(bgPanelImage.height);
        }

    });

    $('.spnControlSize').click(function () {

        var obj = myDiagram.selection.first();
        obj.width = $('#txtControlWidth').val();
        obj.height = $('#txtControlHeight').val();

    });

    //-----------------------------------------Image browser-----------------------------------------------

    function insertPicture(src) {

        var src = $('#selImg').val();
        var controllerUrl = $('#hidControllerUrl').val();
        
        $.ajax({
            type: "POST",
            url: controllerUrl + "/GetImageBase64StringData",
            data: { source: src },
            success: function (dataStr) {

                var newNode = myDiagram.selection.first().findObject("IMG");

                if (newNode != null) {
                    newNode.source = dataStr;
                    myDiagram.clearSelection();
                }
            },
            error: function () {
                alert('error');
            }
        });
    }

    function setBackground(src) {

        var src = $('#selImg').val();
        var controllerUrl = $('#hidControllerUrl').val();
        
        $.ajax({
            type: "POST",
            url: controllerUrl +"/GetImageBase64StringData",
            data: {source: src },
            success: function (dataStr) {
                if ($('#switchFace').is(":checked")) {
                    
                    $('#FrontFace_BackgroundImage').val(dataStr);
                }
                else {
                    $('#BackFace_BackgroundImage').val(dataStr);
                }
               
                diagramBg.findObject('bgimg').source = dataStr;
            },
            error: function () {
                alert('error');
            }
        });
    }

    $('#clrBg').colorpicker().on('changeColor', function (ev) {      

        diagramBg.findObject('bgimg').background = ev.color.toHex();

        if ($('#switchFace').is(":checked"))             
            $('#FrontFace_BackColor').val(ev.color.toHex());       
        else
            $('#BackFace_BackColor').val(ev.color.toHex());
    });

    $('#btnClearBg').click(function (e) {

        if ($('#switchFace').is(":checked")) {
            $('#FrontFace_BackgroundImage').val("");
        }
        else {
            $('#BackFace_BackgroundImage').val("");
        }

        diagramBg.findObject('bgimg').source = "";    

    });

    $('#switchFace').on('switchChange.bootstrapSwitch', function (event, state) {
               
        if (state)
        {
            $('#BackFace_Coordinates').val(myDiagram.model.toJson());
            myDiagram.model = go.Model.fromJson($('#FrontFace_Coordinates').val());
            diagramBg.findObject('bgimg').background = $('#FrontFace_BackColor').val();
            diagramBg.findObject('bgimg').source = $('#FrontFace_BackgroundImage').val();
        }
        else
        {
            $('#FrontFace_Coordinates').val(myDiagram.model.toJson());
            myDiagram.model = go.Model.fromJson($('#BackFace_Coordinates').val());
            diagramBg.findObject('bgimg').background = $('#BackFace_BackColor').val();
            diagramBg.findObject('bgimg').source = $('#BackFace_BackgroundImage').val();
        }        
    });
      

    var handleSlider = function () {

        $("#range_magnifier").ionRangeSlider({
            type: "single",
            step: 10,
            postfix: " %",
            min: 100,
            max: 300,
            from: 150,
            hideText: true,
            onChange: function (obj) {
                var t = obj["fromNumber"] / 100;
                myDiagram.scale = t;
            }
        });
    }
  

    return {
        init: function () {          
            handleDiagram();
            handlePostDiagram();
            handleSlider();           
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
        editTemplate: function (templateId) {
            loadTemplateFaces(templateId, 'front');          
        },
        deleteTemplate: function (templateId) {
            deleteDocument(templateId);     
        }
       
    };
}();

