from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from ..models import Sample, Site


@login_required
def dashboard(request):
    total = Sample.objects.count()
    pending = Sample.objects.filter(status="pending").count()
    completed = Sample.objects.filter(status="completed").count()
    site_count = Site.objects.count()
    recent = Sample.objects.select_related("site").order_by("-created_at")[:10]

    return render(request, "qc/dashboard.html", {
        "total_samples": total,
        "pending_count": pending,
        "completed_count": completed,
        "site_count": site_count,
        "recent_samples": recent,
    })
