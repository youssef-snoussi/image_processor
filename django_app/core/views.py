from django.core.files.storage import FileSystemStorage
from django.shortcuts import render, redirect
from django.http import JsonResponse

from .forms import ImageUploadForm
from .models import Task
from .utils import publish_message


def upload_image(request):
    if request.method == "POST":
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.cleaned_data["image"]
            task_type = form.cleaned_data["task_type"]
            size = form.cleaned_data.get("size")
            filter_type = form.cleaned_data.get("filter")

            fs = FileSystemStorage()
            filename = fs.save(image.name, image)
            image_url = fs.url(filename)

            payload = {"image_id": filename, "image_path": image_url}
            if task_type == "resize" and size:
                payload["size"] = size
            if task_type == "filter" and filter_type:
                payload["filter"] = filter_type

            queue_name = f"{task_type}_queue"
            publish_message(queue_name, payload, task_type)

            return redirect("tasks")
    else:
        form = ImageUploadForm()

    return render(request, "core/upload.html", {"form": form})


def list_tasks(request):
    tasks = Task.objects.all().order_by("-created_at")
    return render(request, "core/tasks.html", {"tasks": tasks})
