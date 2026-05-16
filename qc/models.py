from django.db import models, transaction
from django.conf import settings


class Site(models.Model):
    TYPE_CHOICES = [("lab", "实验室"), ("station", "收购站")]
    name = models.CharField("名称", max_length=100)
    type = models.CharField("类型", max_length=10, choices=TYPE_CHOICES)
    location = models.CharField("位置", max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "站点"
        verbose_name_plural = "站点"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class Batch(models.Model):
    batch_no = models.CharField("批次号", max_length=50, unique=True)
    rice_variety = models.CharField("品种", max_length=100)
    origin = models.CharField("产地", max_length=200, blank=True)
    harvest_date = models.DateField("收获日期", null=True, blank=True)
    notes = models.TextField("备注", blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, verbose_name="创建人",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "检测批次"
        verbose_name_plural = "检测批次"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.batch_no} - {self.rice_variety}"


class Sample(models.Model):
    STATUS_CHOICES = [("pending", "待检测"), ("completed", "已完成")]
    sample_no = models.CharField("样本编号", max_length=50, unique=True)
    batch = models.ForeignKey(
        Batch, on_delete=models.CASCADE, null=True, blank=True,
        verbose_name="所属批次",
    )
    site = models.ForeignKey(
        Site, on_delete=models.SET_NULL, null=True, verbose_name="检测站点",
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, verbose_name="检测员",
    )
    rice_variety = models.CharField("品种", max_length=100, blank=True)
    origin = models.CharField("产地", max_length=200, blank=True)
    test_date = models.DateField("检测日期", auto_now_add=True)
    status = models.CharField("状态", max_length=10, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField("备注", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "样本"
        verbose_name_plural = "样本"
        ordering = ["-created_at"]

    def __str__(self):
        return self.sample_no

    def save(self, *args, **kwargs):
        if not self.sample_no:
            with transaction.atomic():
                prefix = "F" if self.batch is None else "L"
                last = Sample.objects.select_for_update().filter(
                    sample_no__startswith=prefix
                ).order_by("-id").first()
                next_num = (int(last.sample_no[1:]) + 1) if last else 1
                self.sample_no = f"{prefix}{next_num:05d}"
        super().save(*args, **kwargs)


class InspectionItem(models.Model):
    CATEGORY_CHOICES = [
        ("moisture", "水分类"),
        ("milling", "碾米类"),
        ("impurity", "杂质类"),
        ("broken", "碎米类"),
        ("other", "其他"),
    ]
    code = models.CharField("编码", max_length=20, unique=True)
    name = models.CharField("名称", max_length=100)
    unit = models.CharField("单位", max_length=20, blank=True)
    category = models.CharField("类别", max_length=10, choices=CATEGORY_CHOICES)
    sort_order = models.IntegerField("排序", default=0)

    class Meta:
        verbose_name = "检测项目"
        verbose_name_plural = "检测项目"
        ordering = ["category", "sort_order"]

    def __str__(self):
        return f"{self.name} ({self.unit})" if self.unit else self.name


class Measurement(models.Model):
    sample = models.ForeignKey(
        Sample, on_delete=models.CASCADE, related_name="measurements",
        verbose_name="样本",
    )
    item = models.ForeignKey(
        InspectionItem, on_delete=models.CASCADE, verbose_name="检测项目",
    )
    raw_value = models.FloatField("检测值")
    is_abnormal = models.BooleanField("异常标记", default=False)
    notes = models.TextField("备注", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "检测读数"
        verbose_name_plural = "检测读数"
        unique_together = [("sample", "item")]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.sample.sample_no} - {self.item.name}: {self.raw_value}"


class Standard(models.Model):
    GRADE_CHOICES = [("A", "一级"), ("B", "二级"), ("C", "三级")]
    grade_name = models.CharField("等级", max_length=5, choices=GRADE_CHOICES)
    item = models.ForeignKey(
        InspectionItem, on_delete=models.CASCADE, verbose_name="检测项目",
    )
    min_value = models.FloatField("最小值", null=True, blank=True)
    max_value = models.FloatField("最大值", null=True, blank=True)

    class Meta:
        verbose_name = "等级标准"
        verbose_name_plural = "等级标准"
        unique_together = [("grade_name", "item")]
        ordering = ["item", "grade_name"]

    def __str__(self):
        return f"{self.item.name} - {self.get_grade_name_display()}"


class Report(models.Model):
    sample = models.OneToOneField(
        Sample, on_delete=models.CASCADE, related_name="report",
        verbose_name="样本",
    )
    summary = models.JSONField("检测摘要", default=dict)
    grade = models.CharField("等级", max_length=5, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "检测报告"
        verbose_name_plural = "检测报告"

    def __str__(self):
        return f"报告 - {self.sample.sample_no}"
