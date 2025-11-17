"""
Serializers for payments app
"""
from rest_framework import serializers
from .models import Commission, Subscription, Invoice, PaymentMethod


class CommissionSerializer(serializers.ModelSerializer):
    """Serializer for Commission"""
    recruiter_company = serializers.CharField(source='recruiter.company_name', read_only=True)
    job_title = serializers.CharField(source='application.job.title', read_only=True)
    candidate_name = serializers.CharField(source='application.candidate.user.full_name', read_only=True)

    class Meta:
        model = Commission
        fields = [
            'id', 'application', 'recruiter', 'recruiter_company', 'job_title', 'candidate_name',
            'amount', 'currency', 'calculation_type', 'percentage', 'base_salary', 'status',
            'payment_method', 'due_date', 'paid_at', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'stripe_payment_intent_id', 'stripe_charge_id',
                           'paid_at', 'created_at', 'updated_at']


class SubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for Subscription"""
    recruiter_company = serializers.CharField(source='recruiter.company_name', read_only=True)

    class Meta:
        model = Subscription
        fields = [
            'id', 'recruiter', 'recruiter_company', 'plan', 'status', 'amount', 'currency',
            'billing_period', 'start_date', 'end_date', 'trial_end', 'canceled_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'stripe_subscription_id', 'stripe_customer_id',
                           'created_at', 'updated_at']


class InvoiceSerializer(serializers.ModelSerializer):
    """Serializer for Invoice"""
    recruiter_company = serializers.CharField(source='recruiter.company_name', read_only=True)

    class Meta:
        model = Invoice
        fields = [
            'id', 'recruiter', 'recruiter_company', 'subscription', 'commission',
            'invoice_number', 'amount', 'currency', 'status', 'issued_at', 'due_date',
            'paid_at', 'pdf_url', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'invoice_number', 'stripe_invoice_id', 'pdf_url',
                           'issued_at', 'created_at', 'updated_at']


class PaymentMethodSerializer(serializers.ModelSerializer):
    """Serializer for PaymentMethod"""

    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'payment_type', 'card_brand', 'card_last4', 'card_exp_month',
            'card_exp_year', 'bank_name', 'bank_last4', 'is_default', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'stripe_payment_method_id', 'created_at', 'updated_at']


class CreatePaymentIntentSerializer(serializers.Serializer):
    """Serializer for creating Stripe payment intent"""
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField(max_length=3, default='USD')
    description = serializers.CharField(max_length=500, required=False)


class CreateSubscriptionSerializer(serializers.Serializer):
    """Serializer for creating subscription"""
    plan = serializers.ChoiceField(choices=['basic', 'professional', 'enterprise'])
    billing_period = serializers.ChoiceField(choices=['monthly', 'yearly'])
    payment_method_id = serializers.CharField(max_length=255)
