from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import Batch, Sample, Measurement, Report
from ..forms import BatchForm, MeasurementForm
from ..services.calculator import calculate_report
from ..services.grading import determine_grade


@login_required
def lab_batch_list(request):
    batches = Batch.objects.all().order_by("-created_at")
    return render(request, "qc/lab_detect/batch_list.html", {"batches": batches})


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
        count = int(request.POST.get("count", 1))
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
            for item in measurement_form.items:
                value = measurement_form.cleaned_data.get(f"item_{item.id}")
                if value is not None:
                    Measurement.objects.update_or_create(
                        sample=sample, item=item,
                        defaults={"raw_value": value},
                    )
            sample.status = "completed"
            sample.save()

            report_data = calculate_report(sample)
            grade = determine_grade(sample, report_data)
            Report.objects.update_or_create(
                sample=sample,
                defaults={"summary": report_data, "grade": grade},
            )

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
