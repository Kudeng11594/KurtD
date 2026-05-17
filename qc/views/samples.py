from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from ..models import Sample, Measurement


@login_required
def sample_list(request):
    samples = Sample.objects.select_related(
        "site", "batch", "report"
    ).order_by("-created_at")

    site_id = request.GET.get("site")
    status = request.GET.get("status")
    search = request.GET.get("q")

    if site_id:
        samples = samples.filter(site_id=site_id)
    if status:
        samples = samples.filter(status=status)
    if search:
        samples = samples.filter(sample_no__icontains=search)

    page_obj = Paginator(samples, 25).get_page(request.GET.get("page"))
    return render(request, "qc/samples/list.html", {
        "page_obj": page_obj, "samples": page_obj.object_list,
    })


@login_required
def sample_detail(request, sample_id):
    sample = get_object_or_404(
        Sample.objects.select_related("site", "batch", "operator", "report"),
        id=sample_id,
    )
    measurements = Measurement.objects.filter(
        sample=sample
    ).select_related("item").order_by("item__category", "item__sort_order")
    return render(request, "qc/samples/detail.html", {
        "sample": sample,
        "measurements": measurements,
    })
