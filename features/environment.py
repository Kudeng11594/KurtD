from behave import fixture, use_fixture
from django.test.runner import DiscoverRunner
from django.contrib.auth.models import User
from qc.models import Site, InspectionItem, Standard


def before_all(context):
    context.test_runner = DiscoverRunner(verbosity=0)
    context.old_db_config = context.test_runner.setup_databases()


def after_all(context):
    context.test_runner.teardown_databases(context.old_db_config)


def before_scenario(context, scenario):
    User.objects.create_superuser("admin", "", "admin123")
    for name, typ, loc in [
        ("主实验室", "lab", "总部"),
        ("收购站A", "station", "产区一"),
    ]:
        Site.objects.create(name=name, type=typ, location=loc)
    InspectionItem.objects.create(
        code="moisture", name="水分含量", unit="%",
        category="moisture", sort_order=1,
    )
    InspectionItem.objects.create(
        code="broken_rice", name="碎米率", unit="%",
        category="broken", sort_order=6,
    )
    item = InspectionItem.objects.get(code="broken_rice")
    for grade, min_v, max_v in [("A", 0, 5), ("B", 5, 10), ("C", 10, 15)]:
        Standard.objects.create(
            grade_name=grade, item=item,
            min_value=min_v, max_value=max_v,
        )


def after_scenario(context, scenario):
    from django.db import connection
    tables = [
        "qc_report", "qc_measurement", "qc_standard",
        "qc_sample", "qc_batch", "qc_inspectionitem",
        "qc_site", "auth_user",
    ]
    with connection.cursor() as cursor:
        for table in tables:
            cursor.execute(f"DELETE FROM {table}")
