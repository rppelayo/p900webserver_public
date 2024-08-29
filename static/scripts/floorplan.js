var Floorplan = function () {

    var loadFloorplan = function () {
        for (var i = 0; i < $(".pagination li").length; i++) {
            $(".pagination").find("li a").eq(i).text(i + 1)
        }
        var current_id = window.location.href.substring(window.location.href.lastIndexOf('/') + 1)
        if (current_id) {
            $("#floorplan_" + current_id).find("a").addClass("active");
        } else {
            $(".pagination").find("li a").eq(0).addClass("active");
        }

        var floorplan_img_path = $("#floorplan_img_path").val();
        var $$ = go.GraphObject.make;
        var pageHeight = $(document).height();
        //alert(pageHeight)
        $("#floorplan-img").css("height", pageHeight);
        var floorplan_img = $$(go.Diagram, "floorplan-img",
            {
                initialAutoScale: go.Diagram.Uniform,
                isReadOnly: true,  // allow selection but not moving or copying or deleting
                "toolManager.hoverDelay": 100
            });

        floorplan_img.add(
            $$(go.Part,
                { layerName: "Background", position: new go.Point(0, 0), selectable: false, pickable: false },
                $$(go.Picture, floorplan_img_path)
            ));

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

        function nodeDoubleClick(e, obj) {
            //document.getElementById("diagramEventsMsg").textContent = e + "<br /> \n" + obj.data["status"];
            var data = obj.data
            var url = $("#device_prop_url").val()
            //alert(url)
            $.ajax({
                url: url,
                data: {
                    devicetype: data["type"],
                    deviceid: data["deviceid"],
                },
                success: function (data) {
                    $("#device_prop_modal").html(data);
                    $("#device_prop_modal").modal("show");
                }
            })
            //$("#device_prop_modal").load(url, function () {
            //    $(this).modal("show");
            //});
        }

        function tooltipTextConverter(data) {
            if (data.devicename && data.status) {
                return data.devicename + "\n" + data.status
            } else {
                return "(unnamed item)";
            }
        }

        var tooltiptemplate =
          $$(go.Adornment, go.Panel.Auto,
            $$(go.Shape, "RoundedRectangle",
              { fill: "whitesmoke", stroke: "gray" }),
            $$(go.TextBlock,
              { margin: 3, editable: true },
              new go.Binding("text", "", tooltipTextConverter)));

        floorplan_img.nodeTemplate =
            $$(go.Node, "Vertical",
                { background: "rgba(255,255,255,0.4)" },
                {
                    toolTip: tooltiptemplate,
                    doubleClick: nodeDoubleClick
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
                )
            );

        //var floorplan_model = JSON.stringify($("#floorplan_coordinates").val())
        //floorplan_img.model = go.Model.fromJson(floorplan_model);
        floorplan_img.model = go.Model.fromJson($("#floorplan_coordinates").val());
    }
    return {
        init: function () {
            loadFloorplan();
        }
    };
}();