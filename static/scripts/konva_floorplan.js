var Floorplan = function () {
	var floorplan_img, stage, layer, devices, devInterval, devTimeout, labelLayer, commandBtn;
	var backgroundtween = [];
	var isZoom = false;
	var loadFloorplan = function () {
        for (var i = 0; i < $(".pagination li").length; i++) {
            $(".pagination").find("li a").eq(i).text(i + 1)
        }
        var current_id = window.location.href.substring(window.location.href.lastIndexOf('/') + 1)
        var main_id = $('#floorplan_main').val();
        if (current_id) {
            $("#floorplan_" + current_id).find("a").addClass("active");
        } else {
            if (main_id) {
            	$("#floorplan_" + main_id).find("a").addClass("active");
            } else {
            	$(".pagination").find("li a").eq(0).addClass("active");
            }
        }

        var floorplan_img_path = $("#floorplan_img_path").val();
        var pageHeight = $(document).height();
        var pageWidth = $(document).width();
        $("#floorplan-img").css("height", pageHeight);
        
        var json = $("#floorplan_coordinates").val();
	    stage = new Konva.Stage({container: 'floorplan-img', width: $("#floorplan-img").width(), height: pageHeight, draggable: true});
        layer = Konva.Node.create(json, 'floorplan_img_div');
	    layer.setAttrs({draggable: false});
	    stage.add(layer);
	    
	    //***** 1. draw floorplan image *****//
        var imageObj = new Image();
	    imageObj.onload = function() {
	        floorplanImg = layer.get('#floorplanImage')[0].image(imageObj);
	        stage.draw();
	    };
        imageObj.src = floorplan_img_path;
        
        //***** 2. draw device image *****//
		devices = layer.find('.device');
		if (devices.length > 0)
			getDeviceStatus();
		
		//***** 2.1 draw command button image *****//
		commandBtn = layer.find('.commandBtn');
		if (commandBtn.length > 0) {
			$.each(commandBtn, function(i, cmd) {
			  	var imageCommand = new Image();
			    imageCommand.onload = function(){
			    	cmd.image(imageCommand);
			    	layer.draw();
			    	cmd.setAttrs({draggable: false});
				    cmd.on('mouseover mouseout', function(evt) {
			    		if (evt.type == 'mouseover') {
			    			document.body.style.cursor = 'pointer';
			    		} else {
			    			document.body.style.cursor = 'default';
			    		}
				    });
				    cmd.on('click', function () {
			        	var cmd_type = cmd.getAttr('cmd_type');
			        	if (cmd_type == 'Floorplan') {
			        		var fp_id = cmd.getAttr('floorplan_id');
			        		if (fp_id > 0) {
			        			var url = '/monitoring/floorplan/' + fp_id;
			        			window.location.href= url;
			        		}
			        	} else if (cmd_type == "Device") {
			        		var online_ctrl_url = ''
			        		var dev_type = cmd.getAttr('device_type');
			        		var online_ctrl = cmd.getAttr('online_ctrl');
			        		if (dev_type == 'reader') online_ctrl_url = 'rdrarm/';
			        		else if (dev_type == 'input') online_ctrl_url = 'inputarm/';
			        		else if (dev_type == 'output') online_ctrl_url = 'outputarm/';
				            var url = "/hardware/" + online_ctrl_url + cmd.getAttr('device_id');
				            
				            $.ajax({
				                data: {csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), online_ctrl: online_ctrl },
				                type: "POST",
				                url: url,
				                success: function (response) {
				                   Metronic.alert({
					                    type: "success",  // alert's type
					                    message: " Online control is executed successfully!",  // alert's message
					                    reset: ":checked", // close all previouse alerts first
					                    closeInSeconds: 5, // auto close after defined seconds
					                    icon: "check" // put icon before the message
					                });
				                },
				                error: function (response) {
				                }
				            }) 
			        	} else if (cmd_type = "Action") {
			       			var action_type = cmd.getAttr('action_type');
			       			var action_id = cmd.getAttr('action_id');
			       			
			       			if (action_type == 'script') {
			       				var url = "/api/floorplan_script/" + action_id;
			       				$.ajax({
					                data: {csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()},
					                type: "POST",
					                url: url,
					                success: function (response) {
					                   Metronic.alert({
						                    type: "success",  // alert's type
						                    message: " Script is executed successfully!",  // alert's message
						                    reset: ":checked", // close all previouse alerts first
						                    closeInSeconds: 5, // auto close after defined seconds
						                    icon: "check" // put icon before the message
						            	});
					                },
					                error: function (response) {
					                	Metronic.alert({
						                    type: "danger",  // alert's type
							                message: "Please ensure script coding/assignment is correct",  // alert's message
							                reset: ":checked", // close all previouse alerts first
							                closeInSeconds: 5, // auto close after defined seconds
							                icon: "warning" // put icon before the message
						            	});
					                }
					            });
			       			} else if (action_type == 'eventaction') {
			       				var url = "/hardware/floorplan_eventact/" + action_id;
			       				$.ajax({
					                data: {csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val()},
					                type: "POST",
					                url: url,
					                success: function (response) {
					                   Metronic.alert({
						                    type: "success",  // alert's type
						                    message: " Event action is executed successfully!",  // alert's message
						                    reset: ":checked", // close all previouse alerts first
						                    closeInSeconds: 5, // auto close after defined seconds
						                    icon: "check" // put icon before the message
						            	});
					                },
					                error: function (response) {
					                	Metronic.alert({
						                    type: "danger",  // alert's type
							                message: "Error on event action execution",  // alert's message
							                reset: ":checked", // close all previouse alerts first
							                closeInSeconds: 5, // auto close after defined seconds
							                icon: "warning" // put icon before the message
						            	});
					                }
					            });		
			       			}
			        	}		
			        });
			    }
			    imageCommand.src = "/media/icons/command/" + cmd.getAttr('icon') + ".svg"; 
			});
			
			var commandGroup = layer.find('.command_group');
			$.each(commandGroup, function(i, cmdg) {
				cmdg.setAttrs({draggable: false});
			});
		}
		
		//***** 3. draw tooltip layer *****//
		drawTooltip();
		   	
        //***** 4. device info: *****//
	    devices = layer.find('.device');	
	    devices.on("dblclick dbltap", function(evt) {
            var node = evt.target;
	        if (node) {
	        	if (node.getName() == 'device'){
            		var i = node.getAttrs();
            		getDeviceInfo(i);
            	}
            }
        });
        
        //***** 5. zoom in/out *****//
    	/*stage.on('click', function () {
		    var container = stage.container();
		   	container.tabIndex = 1;
		   	container.focus();
			console.log('START ZOOM');	      
			var scaleBy = 1.42; //ori: 1.01
		    container.addEventListener('wheel', (e) =>  {
		     	console.log('WHEEL');
		     	if (e.ctrlKey) { // ctrl + scroll
			     	var oldScale = stage.scaleX();
			     	//var newScale = e.deltaY > 0? oldScale * scaleBy : oldScale / scaleBy;
			     	var newScale = e.deltaY > 0? oldScale / scaleBy : oldScale * scaleBy;
					stage.scale({x: newScale, y: newScale});
			      	e.preventDefault();
			     	stage.batchDraw();
			     	console.log(newScale);
			     	//var zoompercent = Math.floor(newScale * 100 - 100) * 10 + 100;
			     	var zoompercent = Math.round(newScale * 10) * 10;
			     	$(".zoomdiv").text("Zoom: " + zoompercent + "%");
		     	}
	    	});
    	});*/
    	var container = stage.container();
    	container.addEventListener('wheel', (e) =>  {
	     	var scaleBy = 1.42; //ori: 1.01
	     	if (e.ctrlKey && isZoom) { // ctrl + scroll
		     	var oldScale = stage.scaleX();
		     	var newScale = e.deltaY > 0? oldScale / scaleBy : oldScale * scaleBy;
				stage.scale({x: newScale, y: newScale});
		      	e.preventDefault();
		     	stage.batchDraw();
		     	var zoompercent = Math.round(newScale * 10) * 10;
		     	$(".zoomdiv").text("Zoom: " + zoompercent + "%");
	     	}
    	});
    	stage.on('click', function () {
		   	container.tabIndex = 1;
		   	container.focus();
			isZoom = true;
    	});
		
		//***** 6. animate *****//
		devices = layer.find('.device');
		list_oldScale = [];
		list_oldPos = [];
		$.each(devices, function(i, dev) {
		  	list_oldScale[dev.id()] = dev.scaleX(); // get original scale of each devices for particular floorplan
		  	list_oldPos[dev.id()] = [dev.x(), dev.y()]; // get original scale of each devices for particular floorplan
		});
		
		var period = 500;      
		var anim = new Konva.Animation(function(frame) {
        	var scale = Math.sin((frame.time * 2 * Math.PI) / period) + 0.00005;
        	if (devices.length > 0) {
				$.each(devices, function(i, dev) {
				  	old_scale = list_oldScale[dev.id()];
				  	old_pos = list_oldPos[dev.id()];
				  	if (dev.getAttr('status') == 'Alarm' && dev.getAttr('active_alarm')) {
		        		dev.position({x: old_pos[0] + 16 , y: old_pos[1] + 16});
		        		dev.offset({x: 16, y: 16});
		        		dev.scale({ x: 0.5 + (scale/4) + old_scale, y: 0.5 + (scale/4) + old_scale});
	        		} else {
	        			dev.position({x: old_pos[0], y: old_pos[1]});
	        			dev.offset({x: 0, y: 0});
	        			dev.scale({x: old_scale, y: old_scale});
	        		}
				});
			}
      	}, layer);
        
        if (devices.length > 0){
      		anim.start();
      	} else {
      		anim.stop();
      	}
      	
      	//***** 7. Label *****//
      	var labelJson = $("#floorplan_label").val();
		labelLayer = Konva.Node.create(labelJson, 'floorplan_img_div');
		labelLayer.setAttrs({draggable: false});
		//labelLayer.draw();
		stage.add(labelLayer);
		stage.draw();
		var textLabel = labelLayer.find('.textLabel');
		$.each(textLabel, function(i, txt) {
		  	txt.setAttrs({draggable: false});
		});
	    
	    //***** 8. Sector *****//
	    var sector = layer.find('.sector');
	    if(sector.length > 0){
	    	$.each(sector, function(i, sec) {
			  	sec.setAttrs({opacity: 0, draggable: false});
			  	sec.on('click', function () {
		        	var fp_id = sec.getAttr('floorplan_id');
		        	if (fp_id > 0) {
		        		var url = '/monitoring/floorplan/' + fp_id;
		        		window.location.href= url;
		        	}		
		        });
		        sec.on('mouseover mouseout', function (e) {
		        	if(e.target.hasName('sector')){
			    		var node = e.target;
			    		if (e.type == 'mouseover') {
			    			document.body.style.cursor = 'pointer';
			    			node.setAttrs({opacity: 0.4});
			    		} else {
			    			document.body.style.cursor = 'default';
			    			node.setAttrs({opacity: 0});
			    		}
			    		stage.draw();
			    	}	
		        });
			});
	    }
	    
	    function getDeviceStatus() {
	    	var device_list = [];
			$.ajax({
                url: $("#device_url").val(),
                data:{floorplan_id: $('#floorplan_id').val()},
                success: function (data) {
                    device_list = data;
                    for (var i = 0; i < device_list.length; i++) {
						dev = device_list[i];	
						var imageDevice = new Image();
					    
					    imageDevice.src = deviceTypeImage(dev);
					    var d = stage.get('#' + dev["id"] + '')[0].image(imageDevice);
					    d.setAttrs({draggable: false, status: dev['status'], active_alarm: dev['active_alarm']});
					    layer.draw();
					}
                },
                error: function() {console.log("error");},
                //async: false
            });
	    }
	    
	    function deviceTypeImage(node) {
            return "/media/icons/" + node["type"] + "/" + node["type"] + "-" + node["status"] + ".svg";
        }
        
        function drawTooltip() {
		    stage.on('mouseover mousemove dragmove', function(e){
		    	stage.find('.tooltipLayer').destroy();
		    	stage.draw();
	            
	            if(e.target.hasName('device') || e.target.hasName('sector')) {
	            	var tooltipLayer = new Konva.Layer({name: 'tooltipLayer'});
				    var tooltip = new Konva.Label({opacity: 0.75, listening: true, draggable: false});
			        tooltip.add(new Konva.Tag({fill: 'black', pointerDirection: 'down', pointerWidth: 10, pointerHeight: 10,
				        lineJoin: 'round', shadowColor: 'black', shadowBlur: 10, shadowOffset: 10, shadowOpacity: 0.2
				    }));
					tooltipLayer.add(tooltip);
				    tooltip.add(new Konva.Text({text: '', fontFamily: 'Open Sans', fontSize: 11, padding: 5, fill: 'white'}));
					stage.add(tooltipLayer);
					var node = e.target;
					var mousePos = node.getStage().getPointerPosition();
		            var i = node.getAttrs();
		            var newx_position = mousePos.x + stage.x();
		            var newy_position = mousePos.y - 5 + stage.y();
		            tooltip.position({x : mousePos.x, y : mousePos.y - 5});
		            if(e.target.hasName('device')) {
		            	tooltip.getText().setText("ID: " +i['deviceid'] + "\nName: " + i['devicename'] + "\nStatus: " + i['status']);
		           	} else {
		           		tooltip.getText().setText(i['floorplan_name']);
		           	}
		            tooltipLayer.batchDraw();
	            } else {
	            	return;
	            }
		    });  
	    }
        
        function getDeviceInfo(node) {
            var url = $("#device_prop_url").val();
            $.ajax({
                url: url,
                data: {
                    devicetype: node["type"],
                    deviceid: node["deviceid"],
                    status: node["status"],
                    active_alarm: node["active_alarm"]
                },
                success: function (data) {
                    $("#device_prop_modal").html(data);
                    $("#device_prop_modal").modal("show");
                }
            })
        }
        
        function alertUpdate() {
		    $.ajax({
		        type: 'GET',
		        url: '/monitoring/alert/update',
		        dataType: 'json',
		        success: function (data, textStatus, xhr) {
		            //console.log('alert updated');
		        },
		        error: function (xhr) {
		        	console.log('UPDATE ALERT ERROR');
		            console.log(xhr.status)
		        }
		    });
		}
       
        //for each 10 secs, check the device status
        //setInterval(getDeviceStatus, 10000);
      	
        //var t1 = setInterval(alertUpdate, 1000);      
        var t2 = setInterval(getDeviceStatus, 3000);
        
        devices = layer.find('.device');
        var table_data = [];
        $.each(devices, function(i, dev) {
		  	context = {
		  	"devicename": dev.getAttr('devicename'),
		  	"deviceid": dev.getAttr('id'),
		  	}
		  	table_data.push(context);
		});
		var table = $('#deviceTable').dataTable({
            "sDom": "<'row'<'col-md-8'l>>rt<'row'<'col-md-9 col-sm-8'i><'col-md-3 col-sm-4'p>>>",
            "aoColumnDefs": [{ 'bSortable': false, "aTargets": ["_all"] }, ],
            "aaData": table_data,
            "aoColumns": [{
            	"mData": "devicename",
            	"sTitle": "Device:",
            	"mRender": function(devicename, type, full){
            		//return devicename + "<br>" + full.devicedesc;
            		return devicename;
            	}  
             }],
            "bPaginate": false,
            "bInfo": false,
            "bSort": false,
            "oLanguage": {  // language settings
                "sInfoEmpty": "No result found",
                "sAjaxRequestGeneralError": "Could not complete request. Please check your internet connection",
                "sEmptyTable": "No data available in table",
                "sZeroRecords": "No result found",  
            },
        });
        
        $('#btnSearch').on('click', function () {
        	devices = layer.find('.device');
        	$('#deviceTable').attr('hidden', false);
        	table.fnFilter($("#txtSearch").val(), 0);
        	$('#deviceTable thead').hide();
        	$.each(devices, function(i, dev) {
				dev.setAttrs({strokeEnabled: false});
				var isStroke = dev.getAttr('isStroke');
				if (isStroke) {
					if (isStroke != '') dev.setAttrs({strokeEnabled: true, stroke: $(this)})
				}
			});
						
			$('#deviceTable tbody tr td').each( function(){  
			   var dname = $(this).text();
			   var node = stage.findOne(node => {
			   	return node.getAttr('devicename') === dname
			   })
			   if (node) node.setAttrs({stroke: 'red', strokeWidth: 1, strokeEnabled: true});
			});			
        });
    }
    
    return {
        init: function () {
            loadFloorplan();
        }
    };
}();
