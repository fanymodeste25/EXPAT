from django.contrib import admin
from .models import Commission, Subscription, Invoice, PaymentMethod


@admin.register(Commission)
class CommissionAdmin(admin.ModelAdmin):
    list_display = ['recruiter', 'application', 'amount', 'currency', 'status', 'paid_at']
    list_filter = ['status', 'payment_method', 'created_at', 'paid_at']
    search_fields = ['recruiter__company_name', 'application__candidate__user__email',
                    'stripe_payment_intent_id']
    readonly_fields = ['stripe_payment_intent_id', 'stripe_charge_id']
    ordering = ['-created_at']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['recruiter', 'plan', 'status', 'amount', 'billing_period', 'start_date', 'end_date']
    list_filter = ['plan', 'status', 'billing_period', 'start_date']
    search_fields = ['recruiter__company_name', 'stripe_subscription_id']
    readonly_fields = ['stripe_subscription_id', 'stripe_customer_id']
    ordering = ['-created_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'recruiter', 'amount', 'status', 'issued_at', 'paid_at']
    list_filter = ['status', 'issued_at']
    search_fields = ['invoice_number', 'recruiter__company_name', 'stripe_invoice_id']
    readonly_fields = ['stripe_invoice_id', 'pdf_url']
    ordering = ['-issued_at']


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['recruiter', 'payment_type', 'card_brand', 'card_last4', 'is_default', 'is_active']
    list_filter = ['payment_type', 'is_default', 'is_active']
    search_fields = ['recruiter__company_name', 'stripe_payment_method_id']
    ordering = ['-is_default', '-created_at']
