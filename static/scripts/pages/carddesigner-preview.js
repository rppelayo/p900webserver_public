//Used in Design.cshtml
var CardDesigner = function () {
    
    var newFileName = "new file";
    var myDiagram;
    var myDiagramBack;
    var myDiagram;
    var myDiagramBack;
    var bgPanel;
    var bgPanelImage;
    var $$ = go.GraphObject.make;


    var initCanvas = function () {

        //-------------------------------------- front case ----------------------------------------------
        myDiagram =
              $$(go.Diagram, "frontFacePrev",  // must name or refer to the DIV HTML element
                {                    
                    initialScale: 1,                   
                    initialContentAlignment: go.Spot.Center
                }
                );

        diagramBg = $$(go.Part,  // this Part is not bound to any model data
            {
                layerName: "Background", position: new go.Point(0, 0)
                //selectable: false, pickable: false, canMove: false
            },
          
           $$(go.Picture,
           {
               name: "bgimg",
               background: $('#FrontFacePrev_BackColor').val(),
               source: $('#FrontFacePrev_BackgroundImage').val(),               
               width: parseInt($('#CardWidth').val()), height: parseInt($('#CardHeight').val()),
           })
       );

        myDiagram.add(diagramBg);
    }

    var initCanvasBack = function () {

        //-------------------------------------- front case ----------------------------------------------
        myDiagramBack =
              $$(go.Diagram, "backFacePrev",  // must name or refer to the DIV HTML element
                {
                    initialScale: 1,
                    initialContentAlignment: go.Spot.Center
                }
                );

        diagramBgBack = $$(go.Part,  // this Part is not bound to any model data
            {
                layerName: "Background", position: new go.Point(0, 0)
                //selectable: false, pickable: false, canMove: false
            },
            
           $$(go.Picture,
           {
               name: "bgimg",
               background: $('#BackFacePrev_BackColor').val(),
               source: $('#BackFacePrev_BackgroundImage').val(),
               width: parseInt($('#CardWidth').val()), height: parseInt($('#CardHeight').val()),
           })
       );

        myDiagramBack.add(diagramBgBack);
        myDiagramBack.nodeTemplateMap = myDiagram.nodeTemplateMap;
    }



    var handleDiagram = function () {       

        myDiagram.nodeTemplateMap.add("SHAPE",
         $$(go.Node, "Spot",
            {
                locationSpot: go.Spot.Center, locationObjectName: "SHAPE",
                selectionAdorned: false,  // no selection handle when selected
                resizable: true, resizeObjectName: "SHAPE",  // user can resize the Shape
                rotatable: true, rotateObjectName: "SHAPE",  // user can rotate the Shape without rotating the label
                layoutConditions: go.Part.LayoutStandard & ~go.Part.LayoutNodeSized  // don't re-layout when node changes size
            },
           new go.Binding("location", "loc", go.Point.parse),
           new go.Binding("desiredSize", "fsize"),
             $$(go.Shape, "Circle",
               {
                   fill: "white",
                   stroke: "black",
                   name: "SHAPE",
                   strokeWidth: 3,
                   width: 30,
                   height: 30
               },
               new go.Binding("figure", "figure"),
               new go.Binding("fill", "fillColor"),
               new go.Binding("stroke", "borderColor"),
               new go.Binding("strokeWidth", "borderWidth"),
               new go.Binding("desiredSize", "size")
           ))
         );

        myDiagram.nodeTemplateMap.add("FREETEXT",
            $$(go.Part, "Auto",
            new go.Binding("location", "loc", go.Point.parse),
            $$(go.TextBlock,
                {
                    name: "TEXT",
                    wrap: go.TextBlock.WrapFit,
                    textAlign: "center",
                    editable: false,
                    // font: "24px Verdana",
                    text: "Tt",
                    stroke: "black",
                    isUnderline : false
                },
                new go.Binding("text", "txt"),
                new go.Binding("font", "font"),
                new go.Binding("stroke", "stroke"),
                new go.Binding("textAlign", "textAlign"),
                new go.Binding("isUnderline", "isUnderline"),
                new go.Binding("isMultiline", "isMultiline"),
                new go.Binding("margin", "margin")
            )));

        myDiagram.nodeTemplateMap.add("DBFIELD",
            $$(go.Part, "Auto",
            new go.Binding("location", "loc", go.Point.parse),
            new go.Binding("desiredSize", "fsize"),
            $$(go.TextBlock,
                {
                    name: "TEXT",
                    textAlign: "center",
                    editable: false,
                    font: "10px Arial",
                    visible: true,
                    wrap: go.TextBlock.WrapFit,
                    margin: 0,
                    isUnderline : false
                },
                new go.Binding("text", "txt"),
                new go.Binding("font", "font"),
                new go.Binding("stroke", "stroke"),
                new go.Binding("visible", "showText"),
                new go.Binding("textAlign", "textAlign"),
                new go.Binding("isUnderline", "isUnderline"),
                new go.Binding("isMultiline", "isMultiline")
            )));

        myDiagram.nodeTemplateMap.add("USERPHOTO",
            $$(go.Part, "Auto",           
            new go.Binding("location", "loc", go.Point.parse),
            new go.Binding("desiredSize", "fsize"),
                $$(go.Picture,
                {
                    name: "IMG",
                    source: $('#hidImg').val() + "/user_thumbnail.png",
                    desiredSize: new go.Size(32, 32),
                    margin: 0
                },
            new go.Binding("source", "source"),
            new go.Binding("desiredSize", "size")
          //  new go.Binding("margin", "margin")
            )
        ));

        myDiagram.nodeTemplateMap.add("IMAGE",
            $$(go.Part, "Auto",           
            new go.Binding("location", "loc", go.Point.parse),
                $$(go.Picture,
                {
                    name: "IMG",
                    desiredSize: new go.Size(32, 32),
                    source: $('#hidImg').val() + "/photo.png",
                    visible: true,
                    imageStretch: go.GraphObject.Fill,
                    margin: 8
                },
            new go.Binding("source", "source"),
            new go.Binding("desiredSize", "size"),
            new go.Binding("margin", "margin")
            )));

        myDiagram.nodeTemplateMap.add("BARCODE",
            $$(go.Part, "Auto",
            new go.Binding("location", "loc", go.Point.parse),
            new go.Binding("desiredSize", "outersize"),
            new go.Binding("text", "title"),
            $$(go.Shape, "Rectangle",
               {
                   name: "BGBOX",
                   fill: "white",
                   stroke: "white",
                   strokeWidth: 1,
                   visible: true
               },
               new go.Binding("visible", "boxvisible"),
               new go.Binding("desiredSize", "innersize")
               ),
            $$(go.Panel, "Vertical",
                $$(go.Picture,
                {
                    name: "IMG",
                    desiredSize: new go.Size(35, 35),
                    source: $('#hidImg').val() + "/barcode.png",
                    visible: true,
                    margin: new go.Margin(2, 15, 2, 15)
                },

            new go.Binding("source", "source", GetBarcodeImg),          
            new go.Binding("desiredSize", "codesize"),
            new go.Binding("margin", "margin")           
            )
            ,
            $$(go.TextBlock,
            {
                name: "TEXT",
                wrap: go.TextBlock.None,
                editable: false,
                font: "5pt Arial",
                visible: true,
                background: 'white',
                isMultiline: true,
                textAlign: "center",               
                text: ""
            },
            new go.Binding("text", "txt"),
            new go.Binding("font", "font"),
            new go.Binding("textAlign", "textAlign"),
            new go.Binding("isUnderline", "isUnderline")
            )

            )));
       
    }

    function GetBarcodeImg(key) {
        $('#barcode').append('<div class="barcode39" id="barcode' + key + '" style="width:500px;height:100px;border:1px solid red">' + key + '</div>');
        $('#barcode' + key).barcode({ code: 'code39' });
        return src = $('#barcode' + key).find("img").attr('src');
    }

    var loadPreview = function () {

        myDiagram.model = go.Model.fromJson($('#FrontFacePrev_Coordinates').val());        
        myDiagramBack.model = go.Model.fromJson($('#BackFacePrev_Coordinates').val());
        getPicforPrint();

    }

    function getPicforPrint() {
        $('#frontFacePrev').css('background-color', 'none');
        $('#backFacePrev').css('background-color', 'none');

        fimg = myDiagram.makeImage({
            scale: 1
        });
        fimg.className = 'face';

        bimg = myDiagramBack.makeImage({
            scale: 1
        });
        bimg.className = 'face';

        $.ajax({
            type: "POST",
            url: $('#hidPreview').val(),
            data: {
                width: parseInt($('#CardWidth').val()),
                height: parseInt($('#CardHeight').val()),
                theImageFront: fimg.src,
                theImageBack: bimg.src
            },
            success: function (data) {
                
                var win = window.open('', 'Card', '_blank');
                win.document.write(data);
            },
            error: function (x, y, z) {
                alert(x + ' ' + y + ' ' + z);
            }
        });
    }

    function iniFrame()
    {
        var width = parseInt($('#CardWidth').val())+5;
        var height = parseInt($('#CardHeight').val())+5;
        $('#frontFacePrev').css("width", width);
        $('#frontFacePrev').css("height", height);
        $('#backFacePrev').css("width", width);
        $('#backFacePrev').css("height", height);

    }

    return {
        init: function () {
            iniFrame();
            initCanvas();
            handleDiagram();
            initCanvasBack();
            loadPreview();
        },
      
    };
}();

