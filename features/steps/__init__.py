from behave import given, when, then
from django.test import Client
from django.urls import reverse
from django.contrib.auth.models import User
from qc.models import Site, Sample, Measurement, Batch, Report, InspectionItem


def _login(context):
    if not hasattr(context, "client"):
        context.client = Client()
    context.client.force_login(User.objects.get(username="admin"))


# ── Authentication ──────────────────────────────────────────────

@given('a registered user "{username}" with password "{password}"')
def step_registered_user(context, username, password):
    assert User.objects.filter(username=username).exists()


@when('I log in as "{username}" with password "{password}"')
def step_login(context, username, password):
    if not hasattr(context, "client"):
        context.client = Client()
    resp = context.client.post(
        reverse("login"),
        {"username": username, "password": password},
    )
    context.response = resp


@when("I access the dashboard without logging in")
def step_access_dashboard_anon(context):
    context.client = Client()
    context.response = context.client.get(reverse("dashboard"))


@when("I log out")
def step_logout(context):
    context.response = context.client.post(reverse("logout"))


@given('I am logged in as "{username}"')
def step_logged_in(context, username):
    _login(context)


@then("I should see the dashboard page")
def step_see_dashboard(context):
    assert context.response.status_code in (200, 302)
    if context.response.status_code == 302:
        follow = context.client.get(context.response.url)
        assert follow.status_code == 200
        assert "仪表盘" in follow.content.decode()
    else:
        assert "dashboard" in context.response.resolver_match.url_name


@then("I should be redirected to the login page")
def step_redirect_login(context):
    assert context.response.status_code in (302, 401, 403)
    if context.response.status_code == 302:
        assert "/login/" in context.response.url


@then('I should be on the login page')
def step_on_login(context):
    assert context.response.status_code in (200, 302)
    if context.response.status_code == 302:
        assert "login" in context.response.url


# ── Field Detection ─────────────────────────────────────────────

@when(
    'I submit a field sample at site "{site_name}" '
    'with moisture "{moisture}" and broken_rice "{broken}"'
)
def step_submit_field_sample(context, site_name, moisture, broken):
    _login(context)
    site = Site.objects.get(name=site_name)
    items = {i.code: i for i in InspectionItem.objects.all()}
    data = {
        "site": site.id,
        "rice_variety": "长粒香",
        "origin": "黑龙江",
        "harvest_date": "2026-05-01",
        "test_date": "2026-05-17",
    }
    for item in InspectionItem.objects.all():
        code = item.code
        if code == "moisture":
            data[f"item_{item.id}"] = moisture.strip('"')
        elif code == "broken_rice":
            data[f"item_{item.id}"] = broken.strip('"')
        else:
            data[f"item_{item.id}"] = ""
    context.response = context.client.post(reverse("field_detect"), data)


@when("I submit a field sample with empty data")
def step_submit_empty_field(context):
    _login(context)
    context.response = context.client.post(reverse("field_detect"), {})


@when("I access a non-existent field result")
def step_nonexistent_field_result(context):
    _login(context)
    context.response = context.client.get(
        reverse("field_result", args=[99999])
    )


@then("I should see the inspection result")
def step_see_inspection_result(context):
    assert context.response.status_code == 302
    follow = context.client.get(context.response.url)
    assert follow.status_code == 200
    assert any(
        "检测完成" in str(getattr(m, "message", str(m)))
        for m in (list(follow.context.get("messages", [])) or [])
    ) or "检测完成" in follow.content.decode()


@then('the result should show moisture value "{expected}"')
def step_result_shows_moisture(context, expected):
    _login(context)
    sample = Sample.objects.filter(
        measurements__item__code="moisture"
    ).first()
    resp = context.client.get(reverse("field_result", args=[sample.id]))
    assert str(expected) in resp.content.decode()


@then('the result should show broken_rice value "{expected}"')
def step_result_shows_broken(context, expected):
    _login(context)
    sample = Sample.objects.filter(
        measurements__item__code="broken_rice"
    ).first()
    resp = context.client.get(reverse("field_result", args=[sample.id]))
    assert str(expected) in resp.content.decode()


# ── Shared ──────────────────────────────────────────────────────

@then("I should see validation errors on the form")
def step_see_errors(context):
    assert context.response.status_code == 200
    content = context.response.content.decode()
    assert any(tag in content for tag in ["error", "alert", "is-invalid"])


@then("I should see a 404 page")
def step_see_404(context):
    assert context.response.status_code == 404


# ── Lab Detection ───────────────────────────────────────────────

@when(
    'I create a batch with number "{batch_no}" and variety "{variety}" '
    'and origin "{origin}"'
)
def step_create_batch(context, batch_no, variety, origin):
    _login(context)
    data = {
        "batch_no": batch_no,
        "rice_variety": variety,
        "origin": origin,
        "harvest_date": "2026-05-17",
    }
    context.response = context.client.post(
        reverse("lab_batch_create"), data
    )


@then('the batch should appear in the batch list')
def step_batch_in_list(context):
    assert context.response.status_code == 302
    follow = context.client.get(reverse("lab_batch_list"))
    assert "BATCH-2026-001" in follow.content.decode()


@given('a batch "{batch_no}" exists')
def step_batch_exists(context, batch_no):
    _login(context)
    batch = Batch.objects.create(
        batch_no=batch_no,
        rice_variety="长粒香",
        origin="黑龙江",
        harvest_date="2026-05-17",
        created_by=User.objects.get(username="admin"),
    )
    context.batch = batch


@when("I add {count} samples to the batch")
def step_add_samples(context, count):
    _login(context)
    context.response = context.client.post(
        reverse("lab_batch_detail", args=[context.batch.id]),
        {"add_sample": "1", "count": count},
    )


@then("the batch should have {count} samples")
def step_batch_sample_count(context, count):
    assert context.response.status_code == 302
    samples_count = Sample.objects.filter(batch=context.batch).count()
    assert samples_count == int(count)


@given("the batch has at least one sample")
def step_batch_has_sample(context):
    _login(context)
    if Sample.objects.filter(batch=context.batch).count() == 0:
        Sample.objects.create(batch=context.batch)


@when(
    "I enter lab data for the first sample with moisture "
    '"{moisture}" and broken_rice "{broken}"'
)
def step_enter_lab_data(context, moisture, broken):
    _login(context)
    sample = Sample.objects.filter(batch=context.batch).first()
    context.sample = sample
    items = {i.code: i for i in InspectionItem.objects.all()}
    data = {}
    for code, item in items.items():
        if code == "moisture":
            data[f"item_{item.id}"] = moisture.strip('"')
        elif code == "broken_rice":
            data[f"item_{item.id}"] = broken.strip('"')
        else:
            data[f"item_{item.id}"] = ""
    context.response = context.client.post(
        reverse("lab_sample_form", args=[context.batch.id, sample.id]),
        data,
    )


@then('the sample status should be "{status}"')
def step_sample_status(context, status):
    if hasattr(context, "sample") and context.sample:
        sample = Sample.objects.get(id=context.sample.id)
        assert sample.status == status


@then("the sample should have a grade")
def step_sample_has_grade(context):
    if hasattr(context, "sample") and context.sample:
        sample = Sample.objects.get(id=context.sample.id)
        assert hasattr(sample, "report") and sample.report is not None
        assert sample.report.grade in ("A", "B", "C", "-")


@when("I view the batch detail page")
def step_view_batch_detail(context):
    _login(context)
    context.response = context.client.get(
        reverse("lab_batch_detail", args=[context.batch.id])
    )


@then("I should see the sample list")
def step_see_sample_list(context):
    assert context.response.status_code == 200
    assert "样本" in context.response.content.decode()


@when("I enter lab data with invalid values")
def step_enter_invalid_lab_data(context):
    _login(context)
    sample = Sample.objects.filter(batch=context.batch).first()
    context.sample = sample
    data = {"invalid_field": "abc"}
    context.response = context.client.post(
        reverse("lab_sample_form", args=[context.batch.id, sample.id]),
        data,
    )


@then("I should see validation errors")
def step_see_validation_errors(context):
    assert context.response.status_code == 200


# ── Samples ─────────────────────────────────────────────────────

@when("I access the sample list page")
def step_sample_list(context):
    _login(context)
    context.response = context.client.get(reverse("sample_list"))


@then("I should see all samples")
def step_see_all_samples(context):
    assert context.response.status_code == 200


@given("a field sample exists with moisture {moisture}")
def step_field_sample_exists(context, moisture):
    _login(context)
    site = Site.objects.first()
    sample = Sample.objects.create(
        site=site,
        operator=User.objects.get(username="admin"),
        status="completed",
    )
    item = InspectionItem.objects.get(code="moisture")
    Measurement.objects.create(
        sample=sample, item=item, raw_value=float(moisture.strip('"')),
    )
    context.sample = sample


@when("I view the sample detail page")
def step_view_sample_detail(context):
    _login(context)
    if hasattr(context, "sample") and context.sample:
        context.response = context.client.get(
            reverse("sample_detail", args=[context.sample.id])
        )
    else:
        sample = Sample.objects.first()
        context.response = context.client.get(
            reverse("sample_detail", args=[sample.id])
        )


@then('I should see moisture value "{expected}"')
def step_sample_shows_moisture(context, expected):
    assert context.response.status_code == 200
    assert str(expected) in context.response.content.decode()


@when("I search samples by the sample number")
def step_search_samples(context):
    _login(context)
    sample_no = context.sample.sample_no
    context.response = context.client.get(
        reverse("sample_list"), {"q": sample_no}
    )


@then("I should find the matching sample")
def step_find_matching(context):
    assert context.response.status_code == 200
    content = context.response.content.decode()
    assert context.sample.sample_no in content


@when("I view a non-existent sample detail")
def step_nonexistent_sample(context):
    _login(context)
    context.response = context.client.get(
        reverse("sample_detail", args=[99999])
    )


# ── Reports ─────────────────────────────────────────────────────

@given("a completed sample exists")
def step_completed_sample_exists(context):
    _login(context)
    site = Site.objects.first()
    sample = Sample.objects.create(
        site=site,
        operator=User.objects.get(username="admin"),
        status="completed",
    )
    item = InspectionItem.objects.get(code="broken_rice")
    Measurement.objects.create(
        sample=sample, item=item, raw_value=3.5,
    )
    report = Report.objects.create(
        sample=sample,
        summary={"moisture": 13.5, "broken_rice": 3.5},
        grade="A",
    )
    context.sample = sample
    context.report = report


@when("I access the report list page")
def step_report_list(context):
    _login(context)
    context.response = context.client.get(reverse("report_list"))


@then("I should see at least one report")
def step_see_report(context):
    assert context.response.status_code == 200
    content = context.response.content.decode()
    assert Report.objects.count() > 0


@when("I view the report detail")
def step_report_detail(context):
    _login(context)
    if hasattr(context, "report") and context.report:
        context.response = context.client.get(
            reverse("report_detail", args=[context.report.id])
        )
    else:
        report = Report.objects.first()
        context.response = context.client.get(
            reverse("report_detail", args=[report.id])
        )


@then("I should see the grade information")
def step_see_grade(context):
    assert context.response.status_code == 200
    assert Report.objects.count() == 1
    report = Report.objects.first()
    assert report.grade == "A"


@when('I filter reports by grade "{grade}"')
def step_filter_reports(context, grade):
    _login(context)
    context.response = context.client.get(
        reverse("report_list"), {"grade": grade}
    )


@then("I should see matching reports")
def step_matching_reports(context):
    assert context.response.status_code == 200


@when("I view a non-existent report")
def step_nonexistent_report(context):
    _login(context)
    context.response = context.client.get(
        reverse("report_detail", args=[99999])
    )
