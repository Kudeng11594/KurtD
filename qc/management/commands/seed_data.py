import os

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from qc.models import Site, InspectionItem, Standard


class Command(BaseCommand):
    help = "Seed initial reference data"

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            password = os.environ.get("DJANGO_ADMIN_PASSWORD")
            if not password:
                self.stdout.write(self.style.WARNING(
                    "Set DJANGO_ADMIN_PASSWORD to create admin user; skipping."
                ))
            else:
                User.objects.create_superuser("admin", "", password)
                self.stdout.write("Created admin user")

        site_data = [
            ("主实验室", "lab", "总部"),
            ("收购站A", "station", "产区一"),
            ("收购站B", "station", "产区二"),
        ]
        for name, typ, loc in site_data:
            Site.objects.get_or_create(
                name=name,
                defaults={"type": typ, "location": loc},
            )
        self.stdout.write(f"Created {len(site_data)} sites")

        items_data = [
            ("moisture", "水分含量", "%", "moisture", 1),
            ("milling_yield", "出糙率", "%", "milling", 2),
            ("milling_degree", "碾米精度", "", "milling", 3),
            ("impurity_rate", "杂质率", "%", "impurity", 4),
            ("stone_count", "含石量", "粒/kg", "impurity", 5),
            ("broken_rice", "碎米率", "%", "broken", 6),
            ("head_rice", "整精米率", "%", "broken", 7),
            ("yellow_rice", "黄粒米率", "%", "broken", 8),
        ]
        created = 0
        for code, name, unit, cat, sort in items_data:
            _, is_new = InspectionItem.objects.get_or_create(
                code=code,
                defaults={
                    "name": name, "unit": unit,
                    "category": cat, "sort_order": sort,
                },
            )
            if is_new:
                created += 1
        self.stdout.write(f"Created {created} inspection items")

        try:
            item = InspectionItem.objects.get(code="broken_rice")
            stds = [
                ("A", 0, 5),
                ("B", 5, 10),
                ("C", 10, 15),
            ]
            for grade, min_v, max_v in stds:
                Standard.objects.get_or_create(
                    grade_name=grade, item=item,
                    defaults={"min_value": min_v, "max_value": max_v},
                )
            self.stdout.write("Created example standards for broken_rice")
        except InspectionItem.DoesNotExist:
            pass
