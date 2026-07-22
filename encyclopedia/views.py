from django.shortcuts import render , redirect
from django.http import HttpResponseRedirect
import markdown2
from . import util
from django import forms
import random

class NewEntryForm(forms.Form):
    title = forms.CharField()
    content = forms.CharField(widget=forms.Textarea)

class EditEntryForm(forms.Form):
    content = forms.CharField(widget=forms.Textarea)



def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request,title):
    content = util.get_entry(title)
    if content is None :
        return render(request,"encyclopedia/error.html",{
            "message":"page not found"
        })
    html_content = markdown2.markdown(content)
    return render(request , "encyclopedia/entry.html", {
        "title":title ,
        "content":html_content
    })

def search(request):
    query = request.GET.get('q', '')
    entries = util.list_entries()
    
    if query:
        search_terms = query.lower().split()
        results = []
        
        for entry in entries:
            entry_lower = entry.lower()
            if any(term in entry_lower for term in search_terms):
                results.append(entry)
    else:
        results = entries
    
    return render(request, "encyclopedia/search.html", {
        "results": results,
        "query": query
    })

def addentry(request):
    if request.method == "POST":
        form = NewEntryForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"].strip()
            content = form.cleaned_data["content"].strip()
            if util.get_entry(title) is not None:
                return render(request, "encyclopedia/add.html", {
                    "form": form,
                    "error": f"Entry '{title}' already exists!"
                })
            form = util.save_entry(title,content)
            return redirect('encyclopedia:entry', title=title)
        else:
            return render(request, "encyclopedia/add.html", {
                "form": form,
                "error": "Please correct the errors below."
            })
    if request.method == "GET":
        form = NewEntryForm()
        return render(request, "encyclopedia/add.html", {
        "form": form
            })

def randomentry(request):
    entries = util.list_entries()
    title = random.choice(entries)
    return redirect('encyclopedia:entry', title=title)


def edit(request,title):
    entry= util.get_entry(title)
    if request.method == "POST":
        form = EditEntryForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"].strip()
            form = util.save_entry(title,content)
            return redirect('encyclopedia:entry', title=title)
        else:
            return render(request, "encyclopedia/edit.html", {
                "form": form,
                "title":title,
                "error": "Please correct the errors below."
            })        
    elif request.method == "GET":
        form = EditEntryForm(initial={"content" : entry})
        return render(request, "encyclopedia/edit.html", {
        "form": form,
        "title":title
            })        






   
