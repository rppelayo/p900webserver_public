var FloorplanEdit = function () {

	var stage, layer, labelLayer, commandBtn, old_command, currSector;
	var devices;
	var delButton;
	
	var loadFloorplan = function () {
        for (var i = 0; i < $(".pagination li").length; i++) {
            $(".pagination").find("li a").eq(i).text(i + 1)
        }
        var current_id = window.location.href.substring(window.location.href.lastIndexOf('/') + 1);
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

        //**** 1. create stage based on coordinates ****
        var floorplan_img_path = $("#floorplan_img_path").val();
        var pageHeight = $(document).height();
        var pageWidth = $(document).width();
        $("#floorplan_img_div").css("height", pageHeight);
        
        var json = $("#floorplan_coordinates").val();
	    stage = new Konva.Stage({container: 'floorplan_img_div', width: $("#floorplan_img_div").width(), height: pageHeight, draggable: true});
	    layer = Konva.Node.create(json, 'floorplan_img_div');
	    stage.add(layer);
        
        //**** 2. LOAD IMAGES ****
        // 2.1 Floorplan:
        var imageObj = new Image();
	    imageObj.onload = function() {
	    	floorplanImg = layer.get('#floorplanImage').image(imageObj);
        	floorplanImg.on('mouseover', function() {document.body.style.cursor = 'move'; });
	        floorplanImg.on('mouseout', function() {document.body.style.cursor = 'default';});
	        floorplanImg.setAttrs({listening: true});
	        stage.draw();
	    };
	    imageObj.src = floorplan_img_path;  
        
        // 2.2 Devices:
        devices = layer.find('.device');
		if (devices.length > 0) {
			$.each(devices, function(i, dev) {
			  	var imageDevice = new Image();
			    imageDevice.onload = function(){
			    	dev.image(imageDevice);
			    	layer.draw();
			    	dev.on('dragmove', function(evt) {
				        update_title(true);
				        stage.find('.tooltipLayer').destroy();
				    });
			    }
			    imageDevice.src = deviceTypeImage(dev.getAttrs()); // + '?cache_invalid=' + Math.random();
			    
			});
		}
		
		// 2.3 Command Button:
		commandBtn = layer.find('.commandBtn');
		if (commandBtn.length > 0) {
			$.each(commandBtn, function(i, cmd) {
			  	var imageCommand = new Image();
			    imageCommand.onload = function(){
			    	cmd.image(imageCommand);
			    	layer.draw();
			    	cmd.on('dragmove', function(evt) {
				        update_title(true);
				        //stage.find('.tooltipLayer').destroy();
				        var cmd_group = cmd.getParent();
				        cmd_group.draw();
				    });
			    }
			    imageCommand.src = "/media/icons/command/" + cmd.getAttr('icon') + ".svg";
			});
		}
			
		drawTooltip();
	
	    devices.on("dragend", function(e){
	        var pos = stage.getPointerPosition();
	        var shape = layer.getIntersection(pos);
	    });
	 	
		// ****3. create delete button and resize icon ****
	   	stage.on('contentContextmenu', (e) => {
			e.evt.preventDefault();
		});
	
		stage.on('click tap', function (e) {
			stage.find('Transformer').destroy();
			stage.find('.contextMenuButton').destroy();
			stage.draw();
			var node = e.target;
			if (node.hasName('device') || node.hasName('textLabel') || node.hasName('sector') || node.hasName('commandBtn')) {
				if (e.evt.button === 2) { //right click
					//var deleteButton = new Konva.Group({name: 'contextMenuButton', id: 'deleteButton', visible: true, x: node.x() + 16, y: node.y() + 16, deviceid: node.getId(), node: node});
					var mousePos = node.getStage().getPointerPosition();
					var deleteButton = new Konva.Group({name: 'contextMenuButton', id: 'deleteButton', visible: true, x: mousePos.x, y: mousePos.y, deviceid: node.getId(), node: node});
				    var offset = 5;
				    var delText = new Konva.Text({x: offset, y: offset, text: 'Delete', listening: false, fontSize: 11});
				    var delRect = new Konva.Rect({width: delText.width() + offset * 2, height: delText.height() + offset * 2, fill: '#e6e6e6'});
				    deleteButton.add(delRect, delText);
				    deleteButton.on('click tap', deleteNode);
				    
				    deleteButton.on('mouseover', function() {
				    	document.body.style.cursor = 'pointer'; 
				    	delRect.setAttrs({fill: '#578ebe'});
				    	delText.setAttrs({fill: 'white'});
				    });
				    deleteButton.on('mouseout', function() {
				    	delRect.setAttrs({fill: '#e6e6e6'});
				    	delText.setAttrs({fill: 'black'});
				    });
				    layer.add(deleteButton);
				    
				    
				    // ***** Extra button *****
				    if (node.hasName('device') || node.hasName('sector') || node.hasName('commandBtn')){
					    var button_text = 'Edit    ';
					    if (node.hasName('device')) button_text = 'Stroke';
					    var extraButton = new Konva.Group({name: 'contextMenuButton', id: 'extraButton', visible: true, x: deleteButton.x(), y: deleteButton.y() + delRect.height(), deviceid: node.getId(), node: node});
					    var extraText = new Konva.Text({x: offset, y: offset, text: button_text, listening: false, fontSize: 11});
					    var extraRect = new Konva.Rect({width: extraText.width() + offset * 2, height: extraText.height() + offset * 2, fill: '#e6e6e6'});
					    extraButton.add(extraRect, extraText);
					    if (node.hasName('device')) {
					    	extraButton.on('click tap', strokeDevice);
					    } else if (node.hasName('sector')) {
					    	extraButton.on('click tap', editSector);
					    } else if (node.hasName('commandBtn')) {
					    	extraButton.on('click tap', editCommand);
					    }
					    extraButton.on('mouseover', function() {
					    	document.body.style.cursor = 'pointer';
					    	//extraRect.setAttrs({fill: '#262626'});
					    	extraRect.setAttrs({fill: '#578ebe'});
					    	extraText.setAttrs({fill: 'white'}); 
					    });
					    
					    extraButton.on('mouseout', function() {
					    	extraRect.setAttrs({fill: '#e6e6e6'});
					    	extraText.setAttrs({fill: 'black'}); 
					    });
						layer.add(extraButton);
					}
				} else {
					if (node.hasName('device')){
						var tr = new Konva.Transformer({anchorSize: 7, keepRatio: true, enabledAnchors: ['top-left', 'top-right', 'bottom-left', 'bottom-right'], rotateEnabled: false});
						layer.add(tr);
						tr.attachTo(node);
					} else if (node.hasName('textLabel')) {
						var tr = new Konva.Transformer({anchorSize: 7, node: node, keepRatio: true, enabledAnchors: ['top-left', 'top-center', 'top-right', 'bottom-left', 'bottom-center', 'bottom-right']});
				   		labelLayer.add(tr);
				   		labelLayer.draw();
					} else if (node.hasName('commandBtn')) {
						var parent = node.getParent();
						var tr = new Konva.Transformer({anchorSize: 7, keepRatio: true});
						layer.add(tr);
						tr.attachTo(parent);
					} else {
						var tr = new Konva.Transformer({anchorSize: 7, keepRatio: true});
						layer.add(tr);
						tr.attachTo(node);
					}
				}
				
				layer.draw();
				update_title(true);
			} else {
				return;
			}
		});
		
		// ****4. Draw Label ****
		var labelJson = $("#floorplan_label").val();
		labelLayer = Konva.Node.create(labelJson, 'floorplan_img_div');
		stage.add(labelLayer);
		labelLayer.draw();
		stage.draw();
		drawLabel();
		
		
        function deviceTypeImage(node) {
            return "/media/icons/" + node["type"] + "/" + node["type"] + "-" + node["status"] + ".svg";
        }
        
	    function updateDeviceStatus() {
	    	var device_list = [];
			$.ajax({
                url: $("#device_prop_url").val(),
                data:{floorplan_id: $('#floorplan_id').val()},
                success: function (data) {
                    device_list = data;
                    for (var i = 0; i < device_list.length; i++) {
						dev = device_list[i];	
						var imageDevice = new Image();
					    imageDevice.src = deviceTypeImage(dev);
					    try {
						    var d = stage.get('#' + dev["id"] + '')[0].image(imageDevice);
						    d.setAttrs({status: dev['status']});
						    d.setAttrs({active_alarm: dev['active_alarm']});
						    
						    layer.draw();
						} catch(e) {
							
						}
					}
                },
                error: function() {console.log("error");},
                //async: false
            });
	    }
	    
	    function deleteDevice(e) {
	    	var node = e.currentTarget;
	        bootbox.dialog({
	            message: "Are you sure you want to delete this?",
	            buttons: {
	                confirm: {
	                    label: "Yes",
	                    className: "red",
	                    callback: function () {
	                        var device = stage.get('#' + node.getAttr('deviceid') + '');
	                        device.destroy();
	                        stage.draw();
	                        update_title(true);
	                    }
	                },
	                cancel: {label: "No", className: "btn-default"}
	            }
	        });
	        stage.find('.contextMenuButton').destroy();
	    }
	    
	    function deleteNode(e) {
	    	var target = e.currentTarget;
	    	var node = target.getAttr('node');
	    	if (node.hasName('commandBtn')) node = node.getParent();
	        
	        bootbox.dialog({
	            message: "Are you sure you want to delete this?",
	            buttons: {
	                confirm: {
	                    label: "Yes",
	                    className: "red",
	                    callback: function () {
	                        node.destroy();
	                        stage.draw();
	                        update_title(true);
	                    }
	                },
	                cancel: {label: "No", className: "btn-default"}
	            }
	        });
	        stage.find('.contextMenuButton').destroy();
	    }
	    
	    function strokeDevice(e) {
	    	var node = e.currentTarget;
	    	var device = stage.get('#' + node.getAttr('deviceid') + '');
	        bootbox.dialog({
	        	title: "<b>Stroke's Setting<b>",
	            message: "Please click on an option below:",
	            buttons: {
	                delete: {
	                    label: "<i class='fa fa-trash-o'></i>  Remove stroke",
	                    className: "red",
	                    callback: function () {
	                        //device.setAttrs({stroke: '', strokeWidth: 1, strokeEnabled: true});
	                        device.setAttrs({stroke: '', strokeWidth: 1, strokeEnabled: false, isStroke: ''});
	                        stage.draw();
	                        update_title(true);
	                    }
	                },
	                white: {
	                	label: "<i class='fa fa-plus'></i>  Add white stroke", 
	                	className: "btn-default",
	                	callback: function () {
	                		device.setAttrs({stroke: 'white', strokeWidth: 1, strokeEnabled: true, isStroke: 'white'});
	                        stage.draw();
	                        update_title(true);
	                	}
	                },
	                black: {
	                	label: "<i class='fa fa-plus'></i>  Add black stroke", 
	                	className: "black",
	                	callback: function () {
	                		device.setAttrs({stroke: 'black', strokeWidth: 1, strokeEnabled: true, isStroke: 'black'});
	                        stage.draw();
	                        update_title(true);
	                	}
	                },
	            }
	        });
	       
	        stage.find('.contextMenuButton').destroy();
	    }
        
        //var t1 = setInterval(alertUpdate, 3000);
        //for each 2 secs, check device status
        var t2 = setInterval(updateDeviceStatus, 3000);
    }
    
    function drawTooltip() {
	    stage.on('mouseover mousemove', function(e){
	    	stage.find('.tooltipLayer').destroy();
	    	stage.draw();
	    	/*if(!e.target.hasName('device')){
	    		return;
	    	}
	    	var tooltipLayer = new Konva.Layer({name: 'tooltipLayer'});
		    var tooltip = new Konva.Label({opacity: 0.75, listening: true, draggable: true});
	        tooltip.add(new Konva.Tag({fill: 'black', pointerDirection: 'down', pointerWidth: 10, pointerHeight: 10,
		        lineJoin: 'round', shadowColor: 'black', shadowBlur: 10, shadowOffset: 10, shadowOpacity: 0.2
		    }));
			tooltipLayer.add(tooltip);
		    tooltip.add(new Konva.Text({text: '', fontFamily: 'Open Sans', fontSize: 11, padding: 5, fill: 'white'}));
			stage.add(tooltipLayer);
			var node = e.target;
			var mousePos = node.getStage().getPointerPosition();
            var i = node.getAttrs();
            tooltip.position({x : mousePos.x, y : mousePos.y - 5});
            tooltip.getText().setText("ID: " +i['deviceid'] + "\nName: " + i['devicename'] + "\nStatus: " + i['status']);
            tooltipLayer.batchDraw();
            */
            
            if(e.target.hasName('device') || e.target.hasName('sector')) {
            	var tooltipLayer = new Konva.Layer({name: 'tooltipLayer'});
			    var tooltip = new Konva.Label({opacity: 0.75, listening: true, draggable: true});
		        tooltip.add(new Konva.Tag({fill: 'black', pointerDirection: 'down', pointerWidth: 10, pointerHeight: 10,
			        lineJoin: 'round', shadowColor: 'black', shadowBlur: 10, shadowOffset: 10, shadowOpacity: 0.2
			    }));
				tooltipLayer.add(tooltip);
			    tooltip.add(new Konva.Text({text: '', fontFamily: 'Open Sans', fontSize: 11, padding: 5, fill: 'white'}));
				stage.add(tooltipLayer);
				var node = e.target;
				var mousePos = node.getStage().getPointerPosition();
	            var i = node.getAttrs();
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
    
     function drawLabel() {
		var labelText = labelLayer.getChildren(function(node){
			if (node.getClassName() === 'Text') {
		   		node.on('dblclick', function(e) {
					node.hide();
					stage.find('Transformer').destroy();
					stage.draw();		
					
					var textPosition = node.getAbsolutePosition();
			        var stageBox = stage.container().getBoundingClientRect();
			        var areaPosition = {x: stageBox.left + textPosition.x, y: stageBox.top + textPosition.y};
			       	
			       	var textarea = document.createElement('textarea');
        			document.body.appendChild(textarea);
			       	textarea.id = 'textName';
			       	textarea.value = node.text();
			        textarea.style.position = 'absolute';
			        textarea.style.top = areaPosition.y + 'px';
			        textarea.style.left = areaPosition.x + 'px';
			        textarea.style.width = node.width() - node.padding() * 2 + 'px';
			        textarea.style.height = node.height() - node.padding() * 2 + 5 + 'px';
			        textarea.style.fontSize = node.fontSize() + 'px';
			        textarea.style.overflow = 'hidden';
			        textarea.style.backgroundColor = 'white';
			        textarea.style.resize = 'none';
			        textarea.style.lineHeight = node.lineHeight();
			        textarea.style.fontFamily = node.fontFamily();
			        textarea.style.transformOrigin = 'left top';
			        textarea.style.textAlign = node.align();
			        textarea.style.color = node.fill();
			        textarea.class = 'color colorpicker-default';
			        textarea.setAttribute("data-color", node.fill());
			        textarea.setAttribute("data-color-format", "rgba");
			        rotation = node.rotation();
			        var transform = '';
			        if (rotation) {
			          transform += 'rotateZ(' + rotation + 'deg)';
			        }
			        var px = 0;
			        // also we need to slightly move textarea on firefox
			        // because it jumps a bit
			        var isFirefox =
			          navigator.userAgent.toLowerCase().indexOf('firefox') > -1;
			        if (isFirefox) {
			          px += 2 + Math.round(node.fontSize() / 20);
			        }
			        transform += 'translateY(-' + px + 'px)';
			        textarea.style.transform = transform;
			        textarea.style.height = 'auto';
			        textarea.style.height = textarea.scrollHeight + 3 + 'px';
			        textarea.focus();		
			        
			        function removeTextarea() {
			        	textarea.parentNode.removeChild(textarea);
			          	$('.colorpicker').css("display", "none");
			          	window.removeEventListener('click', handleOutsideClick);
			          	node.show();
			          	labelLayer.draw();
			        }
			        
			        function setTextareaWidth(newWidth) {
			        	if (!newWidth) {
			            	newWidth = node.placeholder.length * node.fontSize();
			          	}
			          	var isSafari = /^((?!chrome|android).)*safari/i.test(
			            	navigator.userAgent
			          	);
			          	var isFirefox = navigator.userAgent.toLowerCase().indexOf('firefox') > -1;
			          	if (isSafari || isFirefox) {
			           	 	newWidth = Math.ceil(newWidth);
			          	}
			          	var isEdge =
			            	document.documentMode || /Edge/.test(navigator.userAgent);
			          	if (isEdge) {
			            	newWidth += 1;
			          	}
			          	textarea.style.width = newWidth + 'px';
			        }
			        
			        textarea.addEventListener('keydown', function(e) {
			        	if (e.keyCode === 13 && !e.shiftKey) {
			            	node.text(textarea.value);
			            	removeTextarea();
			          	}
			          	if (e.keyCode === 27) {
			            	removeTextarea();
			          	}
			        });
			        textarea.addEventListener('keydown', function(e) {
			        	scale = node.getAbsoluteScale().x;
			          	setTextareaWidth(node.width() * scale);
			          	textarea.style.height = 'auto';
			          	textarea.style.height = textarea.scrollHeight + node.fontSize() + 'px';
			        });
			        function handleOutsideClick(e) {
			        	if (e.target !== textarea) {
			            	if ($.inArray(e.target, $('.colorpicker-saturation, .colorpicker-hue, .colorpicker-alpha, .colorpicker-color')) == -1) {
			            		removeTextarea();
			            	}
			          	}
			        }
			        setTimeout(() => {
			        	window.addEventListener('click', handleOutsideClick);
			        });
			        
			        $('#textName').colorpicker({
			            format: 'hex',
			        }).on('changeColor', function (event) {
			            node.setAttrs({fill: event.color.toHex()});
			            textarea.style.color = event.color.toHex();
			            labelLayer.draw();
			        });
			        update_title(true);
		   		});
		   		
		   	}
		});
    }
    
    function update_title(isModified){
		var button = document.getElementById("SaveButton");
        if (button) button.disabled = !isModified;
        var idx = document.title.indexOf("*");
        if (isModified) {
            if (idx < 0) document.title += "*";
        } else {
            if (idx >= 0) document.title = document.title.substr(0, idx);
        }
  	}

    $("#SaveButton").on("click", function () {
        /*var idx = document.title.indexOf("*");
        if (idx <= 0) {
        	return false;
        }*/
        stage.find('Transformer').destroy();
        stage.find('.contextMenuButton').destroy();
        stage.find('.tooltipLayer').destroy();
        
        layer.x(0);
        layer.y(0);
        labelLayer.x(0);
        labelLayer.y(0);
        var new_coordinates = layer.toJSON();
        var new_label_coordinates = labelLayer.toJSON();
		document.getElementById("floorplan_coordinates").value = new_coordinates;
		document.getElementById("floorplan_label").value = new_label_coordinates;
        update_title(false);
        var url = $(this).data("url")
        $.ajax({
            data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), coordinates: new_coordinates, label_coordinates: new_label_coordinates},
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
        //var dataURL = stage.toDataURL({ pixelRatio: 3 });
        //downloadURI(dataURL, 'stage.png');
    })
    
    function downloadURI(uri, name) {
	    var link = document.createElement('a');
	    link.download = name;
	    link.href = uri;
	    document.body.appendChild(link);
	    link.click();
	    document.body.removeChild(link);
	    delete link;
	}

    $('.new-floorplan').on('click', function (e) {
        e.preventDefault();
        var url = $(this).data("url");
        var total_floorplan = $("#total_floorplan").val();
        var idx = document.title.indexOf("*");
        if (total_floorplan >= 5) {
            Metronic.alert({ 
                type: "danger",  // alert's type
                message: " You have reached the limit of floorplan that can be saved!",  // alert's message
                reset: ":checked", // close all previouse alerts first
                closeInSeconds: 10, // auto close after defined seconds
                icon: "warning" // put icon before the message
            });
        } else if (idx >= 0)  {
        	Metronic.alert({ 
                type: "danger",  // alert's type
                message: "Please save current floor plan before proceed",  // alert's message
                reset: ":checked", // close all previouse alerts first
                closeInSeconds: 10, // auto close after defined seconds
                icon: "warning" // put icon before the message
            });
        } else {
            $("#new-floorplan-form").load(url, function () {
                $(this).modal('show');
                $(".form-content").prop("action", url);
                checkFileSize();
            });
        }
    });

    $(".edit-floorplan").on("click", function (e) {
        e.preventDefault();
        var url = $(this).data("url");
        $("#new-floorplan-form").load(url, function () {
            $(this).modal('show');
            $(".form-content").prop("action", url);
            checkFileSize();
        });
    })
    
    function checkFileSize() {
    	$('input[type=file]').change(function () {
            if (this.files.length > 0) {
                $.each(this.files, function (index, value) {
                    img_size = Math.round((value.size / 1024 / 1024)); //size in MB
                    if (img_size > 8) { // if image size > 8MB
                    	 Metronic.alert({
		                    container: "#error_msg", // alerts parent container(by default placed after the page breadcrumbs)
		                    type: "danger",  // alert's type
		                    message: " The maximum file size that can be uploaded is 8MB",  // alert's message
		                    reset: ":checked", // close all previouse alerts first
		                    closeInSeconds: 10, // auto close after defined seconds
		                    icon: "warning" // put icon before the message
		                });
		                $('input[type=file]').val('');
		                return false;
                    } 
                });
                
            }
    	});
    }

    $("#delFloorplan").on("click", function () {
        update_title(false);
        var url = $(this).data("url");
        bootbox.dialog({
        	title: "Are you sure you want to delete this floorplan?",
            message: "All the configured device, icons, command buttons and text (if available) will be deleted from this floorplan too.",
            buttons: {
                confirm: {
                    label: "Yes",
                    className: "red",
                    callback: function () {
                        $.ajax({
                            data: { csrfmiddlewaretoken: $('input[name=csrfmiddlewaretoken]').val(), id: $('#floorplan_id').val() },
                            type: 'POST',
                            url: url,
                            success: function (response) {
                                window.location.href = $("#floorplan_design_url").val();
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
                    label: "No",
                    className: "btn-default",
                }
            }
        });
    });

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
                $("#id_deviceid").val($("#device-list option:selected").val())
                $("#id_devicename").val($("#device-list option:selected").text())
            });
        });
    });

    $(".dev-form-content").live("submit", function (e) {
        e.preventDefault();
        $.ajax({
            type: $(this).attr('method'),
            //url: this.action,
            url: '/monitoring/floorplan/import/new_konva_device', //for temp
            data: $(this).serialize(),
            context: this,
            success: function (data) {
                if (data.is_exists) {
                    Metronic.alert({
                        container: "#error_msgs", // alerts parent container(by default placed after the page breadcrumbs)
                        type: "danger",  // alert's type
                        message: data.error_message,  // alert's message
                        reset: ":checked", // close all previouse alerts first
                        closeInSeconds: 10, // auto close after defined seconds
                        icon: "warning" // put icon before the message
                    });
                } else {
			        var node_key = $("#id_type").val() + ":" + $("#id_deviceid").val()
	                var new_device = new Image();
				   	new_device.src = "/media/icons/" + $("#id_type").val() + "/" + $("#id_type").val() + "-Normal.svg";
				   	var new_device_img = new Konva.Image({
			        	image: new_device,
			            //x: stage.getWidth() / 2 - 200 / 2,
			            //y: stage.getHeight() / 2 - 137 / 2,
			            x: 0,
			            y: 0,
			            width: 32,
			            height: 32,
			            draggable: true,
			            deviceid: $("#id_deviceid").val(),
			            name: 'device',
			            type: $("#id_type").val(), 
			            status: 'Normal',
			            active_alarm: false,
			            id: node_key,
			            devicename: $("#id_devicename").val() 
			        });
			        
			        layer.add(new_device_img);
					layer.draw()
					stage.draw();	        
			       
                    $("#floorplan-device-form").modal("hide");
                    update_title(true);
                }
                
            },
            error: function () {
                console.log("error");
            }
        });
        return false;
    });
    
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
	
	$('.add-text').on('click', function (e) {
        e.preventDefault();
        var textNode = new Konva.Text({
	    	text: 'Your text here',
	        x: 0,
	        y: 0,
	        fontSize: 20,
	        draggable: true,
	        width: 200,
	        align: 'center',
	        name: 'textLabel'
		});
		
		labelLayer.add(textNode);
		labelLayer.draw();
		update_title(true);
		drawLabel();
    });
    
    $('.add-overlay').on('click', function (e) {
        e.preventDefault();
        var stop = false;
        layer.draggable(false);
	    stage.draggable(false);
        $('.add-overlay').hide();
        $('.stop-overlay').show();
        layer.position({x:0, y:0});
        labelLayer.position({x:0, y:0});
        
        var isPaint = false;
        var linePoint = [];
	    stage.on('contentMousedown', function() {
		    isPaint = true;
		    var pos = stage.getPointerPosition();
		    arrow = new Konva.Line({   
		      points: [pos.x, pos.y, pos.x, pos.y],
		      fill: '#00D2FF',
		      stroke: '#00D2FF',
		      strokeWidth: 2,
		      name: 'tempSector'
		    });
		    if (!stop) {
			    layer.add(arrow);
			    linePoint.push(pos.x);
			    linePoint.push(pos.y);
		    }
		    //console.log(linePoint);
		});
		
		stage.on('contentMouseup', function() {
		  isPaint = false;
		});
		
		// and core function - drawing
		stage.on('contentMousemove', function() {
		    if (!isPaint) {
		        return;
		    }
		
			if (!stop) {
			    var pos = stage.getPointerPosition();
			    var oldPoints = arrow.points();
			    arrow.points([oldPoints[0], oldPoints[1], pos.x, pos.y])
			    layer.draw();
		    }
		    
		});
		update_title(true);
		
		
		$('.stop-overlay').on('click', function (e) {
	        e.preventDefault();
	        layer.draggable(true);
		    stage.draggable(true);
	        $('.add-overlay').show();
	        $('.stop-overlay').hide();
	        stop = true;
	        
	        var poly = new Konva.Line({
		        points: linePoint,
		        fill: '#00D2FF',
		        opacity: 0.4,
		        closed: true,
		        name: 'sector',
		        draggable: true,
		        zIndex: 1
		 	});
	    	layer.add(poly);
	    	poly.setZIndex(1);
	    	stage.find('.tempSector').destroy();
	    	stage.draw();
	       
	    });
    });
    
    function editSector(e) {
    	var target = e.currentTarget;
	   	currSector = target.getAttr('node');
    	var floorplan_id = currSector.getAttr('floorplan_id');
    	if (!floorplan_id) floorplan_id = 0;
        var url = '/monitoring/floorplan/import/sector/' + $('#floorplan_id').val();
        
        $("#edit-sector-form").load(url, function () {
	        var floorplan_id = currSector.getAttr('floorplan_id');
	    	if (!floorplan_id) floorplan_id = 0;
	        
	        $(this).modal('show');
	        if (floorplan_id > 0) $("#id_floorplan_id").val(floorplan_id);
	        $("#id_floorplan_id option").each(function() {
			    //if ($(this).val() == 1) $(this).attr("hidden", true);
			});
	    });
    }
    
    $(".sector-form-content").live("submit", function (e) {
        e.preventDefault();
        var floorplanid = $("#id_floorplan_id").val() * 1;
        var floorplan_name = $('#id_floorplan_id :selected').text();
        currSector.setAttrs({floorplan_id: floorplanid, floorplan_name: floorplan_name});
        stage.draw();
        $("#edit-sector-form").modal("hide");
        update_title(true);
        return false;
    });
    
    
    
    $('.add-command').on('click', function (e) {
        e.preventDefault();
        var url = '/monitoring/floorplan/import/command';
        $("#add-command-form").load(url, function () {
            $(this).modal('show');
            $(".form-content").prop("action", url);
            old_command = '';
            command_onchange(); 
        });
    });
    
    $('.command-button-form').live('submit', function (e) {
        e.preventDefault();
        
        var icon_name = $('#id_icon_name').val();
        var cmd_status = $('#cmd_status').val();
        if (icon_name != '') {
        	var device_id = 0;
        	var device_type = '';
        	var online_ctrl = '';
        	var floorplan_id = 0;
        	var action_id = 0;
        	var action_type = '';
        	
        	if ($("#id_type").val() == 'Device') {
        		device_type = $("#id_device_type").val();
        		device_id = $("#id_" + device_type).val();
        		online_ctrl = $("#id_" + device_type + "_ctrl").val();
        	} else if ($("#id_type").val() == 'Floorplan') {
        		floorplan_id = $("#id_floorplan").val();
        	} else if ($("#id_type").val() == 'Action') {
        		action_type = $("input[name='action']:checked").val();
        		action_id = $("#id_" + action_type).val();
        	}
        	
        	if (old_command) old_command.destroy();
        	
	        var new_command = new Image();
		   	new_command.src = "/media/icons/command/" + icon_name + ".svg";
		   	var new_command_btn = new Konva.Image({
	        	image: new_command,
	            width: 32,
	            height: 32,
	            draggable: true,
	            name: 'commandBtn',
	            cmd_type: $("#id_type").val(), 
	            text: $("#id_tooltip").val(),
	            icon: icon_name,
	            floorplan_id: $("#id_floorplan").val(),
	            device_type: $("#id_device_type").val(),
	            device_id: device_id,
	            online_ctrl: online_ctrl,
	            action_type: action_type,
	            action_id: action_id,
	            x: $('#cmd_status').attr('btnx')*1,
	            y: $('#cmd_status').attr('btny')*1
	        });
	    
	        //var command_group = new Konva.Group({x: 0, y: 0, draggable: true, name: 'command_group'});
	        var command_group = new Konva.Group({x: $('#cmd_status').attr('cmdx')*1, y: $('#cmd_status').attr('cmdy')*1, draggable: true, name: 'command_group',
	        scaleX: $('#cmd_status').attr('scalex')*1, scaleY: $('#cmd_status').attr('scaley')*1});
	        if ($("#id_tooltip").val() != '') {
		        var command_label = new Konva.Label({x: 0, y: 32, opacity: 1});
		        command_label.add(
		        	new Konva.Text({text: $("#id_tooltip").val(), fill: 'black', fontFamily: 'Open Sans', fontSize: 12, padding: 5})
		        );
		        //command_label.add(new Konva.Tag({fill: 'yellow'}));
	        	command_group.add(command_label);
	        }
	        command_group.add(new_command_btn);
	        
	        layer.add(command_group);
			layer.draw()
			stage.draw();
			update_title(true);	
		}
		$("#add-command-form").modal('hide');
	})
	
	function editCommand(e) {
    	var target = e.currentTarget;
	   	var node = target.getAttr('node');
    	
        var url = '/monitoring/floorplan/import/command';
        $("#add-command-form").load(url, function () {
            $(this).modal('show');
            $(".form-content").prop("action", url);
            $(".modal-title").text("Edit Command Button");
            $("#cmd_status").val("edit");
            old_command = node.getParent();
            $("#cmd_status").attr("cmdx", old_command.getAttr("x"));
            $("#cmd_status").attr("cmdy", old_command.getAttr("y"));
            $("#cmd_status").attr("scalex", old_command.getAttr("scaleX"));
            $("#cmd_status").attr("scaley", old_command.getAttr("scaleY"));
            $("#cmd_status").attr("btnx", node.getAttr("x"));
            $("#cmd_status").attr("btny", node.getAttr("y"));
            $("#id_tooltip").val(node.getAttr('text'));
            $("#id_type").val(node.getAttr('cmd_type'));
            $('#id_icon_name').val(node.getAttr('icon'));
        	$('#currIcon').addClass('fa ' + node.getAttr('icon'));
        
            if ($("#id_type").val() == 'Floorplan') {
            	$("#floorplandiv").show();
            	$("#id_floorplan").val(node.getAttr('floorplan_id'));
            } else if ($("#id_type").val() == 'Device') {
            	var dev_type = node.getAttr('device_type');
            	$("#devicetypediv").show();
            	$("#id_device_type").val(node.getAttr('device_type'));
            	$("#id_device_type").attr("required", true);
            	$("#" + dev_type + "div").show();
            	$("#id_" + dev_type).val(node.getAttr('device_id'));
            	$("#" + dev_type + "ctrldiv").show();
            	$("#id_" + dev_type + "_ctrl").val(node.getAttr('online_ctrl'));
            } else if ($("#id_type").val() == 'Action') {
            	var action_type = node.getAttr('action_type');
            	$(".actiontypediv").show();
            	$("#" + action_type).prop("checked", true);
            	$("#" + action_type + "div").show();
            	$("#id_" + action_type).val(node.getAttr('action_id'));
            }
            
            command_onchange();
	    }); 
    }
    
    function command_onchange() {
    	$("#id_type").on('change', function () {
            var selection = $(this).val();
            switch (selection) {
                case "Floorplan":
                	$(".typediv").hide();
                    $("#floorplandiv").show();
                    $("#id_floorplan").attr("required", true);
                    break;
                case "Device":
                	$(".typediv").hide();
                    $("#devicetypediv").show();
                    $('#id_device_type').attr("required", true);
                    break;
                case "Action":
                	$(".typediv").hide();
                	$(".actiontypediv").show();               	
                    break;
                default:
                	$(".typediv").hide();
            }
        });
        
        $("#id_device_type").on('change', function () {
        	$(".devicediv").hide();
        	if ($(this).val() == "reader") {
        		$("#readerdiv").show();
        		$('#id_reader').attr("required", true);
        		$("#readerctrldiv").show();
        		$('#id_reader_ctrl').attr("required", true);
        		
        	} else if ($(this).val() == "input") {
        		$("#inputdiv").show();
        		$('#id_input').attr("required", true);
        		$("#inputctrldiv").show();
        		$('#id_input_ctrl').attr("required", true);
        		
        	} else if ($(this).val() == "output") {
        		$("#outputdiv").show();
        		$('#id_output').attr("required", true);
        		$("#outputctrldiv").show();
        		$('#id_output_ctrl').attr("required", true);
        	}
        });
        $("input[type='radio']").change(function () {
			$(".actiondiv").hide();
			if ($(this).val() == "eventaction") {
				$("#eventactiondiv").show();
			} else {
				$("#scriptdiv").show();
			}
		});
    }
    
    return {
        init: function () {
            loadFloorplan();
        },
    };
}();