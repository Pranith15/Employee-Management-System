from django.db import models
from django.utils import timezone
from datetime import datetime, date

class Attendance(models.Model):
    STATUS_CHOICES = (
        ('ON_TIME', 'On Time'),
        ('LATE', 'Late'),
        ('ABSENT', 'Absent'),
        ('HALF_DAY', 'Half Day'),
        ('ON_LEAVE', 'On Leave'),
    )

    DAY_TYPE_CHOICES = (
        ('FULL_DAY', 'Full Day'),
        ('HALF_DAY', 'Half Day'),
        ('IN_PROGRESS', 'In Progress'),
        ('WEEKEND', 'Weekend'),
        ('HOLIDAY', 'Holiday'),
    )

    employee = models.ForeignKey(
        'employees.EmployeeProfile',
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    date = models.DateField(default=timezone.localdate)
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    working_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ON_TIME')
    day_type = models.CharField(max_length=20, choices=DAY_TYPE_CHOICES, default='IN_PROGRESS')
    notes = models.CharField(max_length=255, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'attendance'
        unique_together = ('employee', 'date')
        ordering = ['-date', '-check_in']

    def __str__(self):
        return f"{self.employee.full_name} - {self.date} [{self.status}]"

    def calculate_hours(self):
        """Calculates working hours between check_in and check_out."""
        if self.check_in and self.check_out:
            t1 = datetime.combine(date.min, self.check_in)
            t2 = datetime.combine(date.min, self.check_out)
            duration = (t2 - t1).total_seconds() / 3600.0
            return max(0.0, round(duration, 2))
        return 0.00
