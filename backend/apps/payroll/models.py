from django.db import models
from django.utils import timezone
import calendar

class Payslip(models.Model):
    STATUS_CHOICES = (
        ('GENERATED', 'Generated'),
        ('PAID', 'Paid'),
    )

    employee = models.ForeignKey(
        'employees.EmployeeProfile',
        on_delete=models.CASCADE,
        related_name='payslips'
    )
    month = models.PositiveIntegerField()
    year = models.PositiveIntegerField()

    basic_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    bonuses = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    tax_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PAID')
    payment_date = models.DateField(default=timezone.localdate)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payslips'
        unique_together = ('employee', 'month', 'year')
        ordering = ['-year', '-month', '-created_at']

    def __str__(self):
        return f"{self.employee.full_name} - {self.period_name} (${self.net_salary})"

    @property
    def period_name(self):
        return f"{calendar.month_name[self.month]} {self.year}"

    def calculate_net_salary(self):
        from decimal import Decimal
        basic = Decimal(str(self.basic_salary or '0'))
        allow = Decimal(str(self.allowances or '0'))
        bonus = Decimal(str(self.bonuses or '0'))
        deduct = Decimal(str(self.deductions or '0'))
        tax = Decimal(str(self.tax_deductions or '0'))
        return max(Decimal('0.00'), basic + allow + bonus - deduct - tax)

    def save(self, *args, **kwargs):
        self.net_salary = self.calculate_net_salary()
        super().save(*args, **kwargs)
