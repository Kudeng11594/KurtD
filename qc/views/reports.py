from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from ..models import Report


@login_required
def report_list(request):
    reports = Report.objects.select_related(
        "sample__site", "sample__batch"
    ).order_by("-generated_at")

    grade = request.GET.get("grade")
    search = request.GET.get("q")

    if grade:
        reports = reports.filter(grade=grade)
    if search:
        reports = reports.filter(sample__sample_no__icontains=search)

    return render(request, "qc/reports/list.html", {"reports": reports})


@login_required
def report_detail(request, report_id):
    report = get_object_or_404(
        Report.objects.select_related("sample__site", "sample__operator"),
        id=report_id,
    )
    return render(request, "qc/reports/detail.html", {"report": report})
