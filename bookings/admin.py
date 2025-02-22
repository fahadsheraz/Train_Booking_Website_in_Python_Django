from django.contrib import admin

# Register your models here.
from .models import PaymentReceipt

@admin.register(PaymentReceipt)
class PaymentReceiptAdmin(admin.ModelAdmin):
    list_display = ("booking", "receipt", "uploaded_at")