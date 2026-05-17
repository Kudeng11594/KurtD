from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count
from ..models import Batch, Sample, Measurement
from ..forms import BatchForm, MeasurementForm
from ..services.recording import record_measurements_and_report


@login_required
def lab_batch_list(request):
    batches = Batch.objects.annotate(
        sample_count=Count("sample")
    ).order_by("-created_at")
    page_obj = Paginator(batches, 25).get_page(request.GET.get("page"))
    return render(request, "qc/lab_detect/batch_list.html", {
        "page_obj": page_obj, "batches": page_obj.object_list,
    })


@login_required
def lab_batch_create(request):
    if request.method == "POST":
        form = BatchForm(request.POST)
        if form.is_valid():
            batch = form.save(commit=False)
            batch.created_by = request.user
            batch.save()
            messages.success(request, f"批次 {batch.batch_no} 创建成功")
            return redirect("lab_batch_detail", batch_id=batch.id)
    else:
        form = BatchForm()
    return render(request, "qc/lab_detect/batch_create.html", {"form": form})


@login_required
def lab_batch_detail(request, batch_id):
    batch = get_object_or_404(Batch, id=batch_id)

    if request.method == "POST" and "add_sample" in request.POST:
        try:
            count = int(request.POST.get("count", 1))
        except (ValueError, TypeError):
            count = 1
        for _ in range(count):
            Sample.objects.create(batch=batch)
        messages.success(request, f"已添加 {count} 个样本")
        return redirect("lab_batch_detail", batch_id=batch.id)

    samples = Sample.objects.filter(batch=batch).select_related(
        "report"
    ).order_by("sample_no")
    return render(request, "qc/lab_detect/batch_detail.html", {
        "batch": batch,
        "samples": samples,
    })


@login_required
def lab_sample_form(request, batch_id, sample_id):
    batch = get_object_or_404(Batch, id=batch_id)
    sample = get_object_or_404(Sample, id=sample_id, batch=batch)

    if request.method == "POST":
        measurement_form = MeasurementForm(request.POST)
        if measurement_form.is_valid():
            sample.status = "completed"
            sample.save()
            record_measurements_and_report(sample, measurement_form)

            messages.success(request, f"样本 {sample.sample_no} 检测完成")
            return redirect("lab_batch_detail", batch_id=batch.id)
    else:
        existing = {
            m.item_id: m.raw_value
            for m in Measurement.objects.filter(sample=sample)
        }
        initial = {f"item_{k}": v for k, v in existing.items()}
        measurement_form = MeasurementForm(initial=initial)

    return render(request, "qc/lab_detect/sample_form.html", {
        "batch": batch,
        "sample": sample,
        "measurement_form": measurement_form,
    })
