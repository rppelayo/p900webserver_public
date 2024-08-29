# Create your views here.
from django.contrib.auth.decorators import permission_required
from django.core.validators import ValidationError
from django.db import IntegrityError
from django.db.models import Q
from django.forms.forms import BoundField
from django.forms.models import inlineformset_factory, BaseInlineFormSet, modelformset_factory
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
#from django.forms.formsets import formset_factory
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from .forms import ScriptForm, SafelistForm
from .models import Script, Safelist
from report.audit_log import log_addition, log_change, log_deletion, schedule_log

import json
import subprocess
import sys
from pathlib import Path


@permission_required('script.view_script', raise_exception = True)
def script_index(request):
    title = "Script"
    script = Script.objects.all().order_by('id')   
    context = {
        "title": title, 
        "script": script
    }
    return render(request, "script/index.html", context)


# Add new script
@permission_required('script.add_script', raise_exception = True)
def new_script(request):
    title = "Add New Script"
    index_temp = "script/index.html"
    if request.method == 'POST':
        form = ScriptForm(request.POST, request.FILES)
        if form.is_valid():
            new_obj = form.save()
            log_addition(request, form, new_obj)
            return redirect('script:script_index')
        
    else:
        form = ScriptForm()
    
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "script/script_form.html", context)

# Edit script
@permission_required('script.change_script', raise_exception = True)
def edit_script(request, pk):
    script = get_object_or_404(Script, pk = pk)
    title = "Edit Script"
    instance = Script.objects.get(pk = pk)

    form = ScriptForm(request.POST or None, request.FILES or None, instance = instance)
 
    #test purposes
    with open('/root/p900webserver/script/import/' + instance.script_path.name, 'r') as f:
        script_content = f.read()

    #try:
        # jsonData = json.loads(open('media/' + instance.script_path.name).read())
        # print('jsonData:')
        # print(jsonData)
        #for p in jsonData:
            #print('Online control: ' + p['online_ctrl'])
            #print('Reader ID: ' + p['reader_id'])
    #except:
        #return HttpResponse(status = 204)
    #end test
    
    index_temp = "script/index.html"
    if form.is_valid():
        old_obj = Script.objects.get(pk=script.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect('script:script_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
        "script_content": script_content,
    }
    return render(request, "script/script_form.html", context)


# Delete script                             
@permission_required('script.delete_script', raise_exception = True)
def delete_script(request, pk):
    script = get_object_or_404(Script, pk = pk)
    script.delete()
    log_deletion(request, script)
    return redirect('script:script_index')   
    
    
@permission_required('script.view_safelist', raise_exception = True)
def safelist_index(request):
    title = "IP Safe List"
    safelist = Safelist.objects.all().order_by('id')
    context = {
        "title": title, 
        "safelist": safelist
    }
    return render(request, "safelist/index.html", context)

@permission_required('script.add_safelist', raise_exception = True)
def new_safelist(request):
    title = "Add New IP Address"
    index_temp = "safelist/index.html"
    form = SafelistForm(request.POST or None)
 
    if form.is_valid():
        new_obj = form.save()
        log_addition(request, form, new_obj)
        return redirect('script:safelist_index')

    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "safelist/safelist_form.html", context)
    
@permission_required('script.change_safelist', raise_exception = True)
def edit_safelist(request, pk):
    safelist = get_object_or_404(Safelist, pk = pk)
    title = "Edit IP Safe List"
    instance = Safelist.objects.get(pk = pk)

    form = SafelistForm(request.POST or None, request.FILES or None, instance = instance)
    
    index_temp = "safelist/index.html"
    if form.is_valid():
        old_obj = Safelist.objects.get(pk=safelist.pk)
        new_obj = form.save()
        log_change(request, form, old_obj, new_obj)
        return redirect('script:safelist_index')
    context = {
        "title": title,
        "form": form,
        "index_temp": index_temp,
    }
    return render(request, "safelist/safelist_form.html", context)
    
@permission_required('script.delete_safelist', raise_exception = True)
def delete_safelist(request, pk):
    safelist = get_object_or_404(Safelist, pk = pk)
    safelist.delete()
    log_deletion(request, safelist)
    return redirect('script:safelist_index')

@csrf_exempt
def execute(request):
    code = request.body.decode() + "\n"
    print("code", code)

    path = Path(__file__).parent / "./tmp/code.py"
    # path = Path(__file__).parent # / "./api/code.py"
    # path = path.parent / "./api/code.py"
    print("code path", path)
    with open(path, "w") as f:
        f.write(code)

    with open("/root/p900webserver/script/tmp/code.out", "w+") as output:
       subprocess.call(["python", "/root/p900webserver/script/tmp/executeCode.py"], stdout=output, timeout=40);

    # sys.path.append("/root/p900webserver/script/tmp/")
    # process = subprocess.run("/root/p900webserver/script/tmp/run_code.sh", shell=True, stderr=subprocess.STDOUT, timeout=5, check=False)

    result_file = Path(__file__).parent / "./tmp/code.out"
    print("result path", result_file)
    with open(result_file, 'r') as f:
        output1 = f.read()

    result = output1
    result = result.replace('\n', "<br>")

    return JsonResponse({'result': result})