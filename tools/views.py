from django.shortcuts import render

def index(request):
    """Homepage view for AI Data Tools"""
    return render(request, 'tools/index.html')
