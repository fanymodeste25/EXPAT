from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CommissionViewSet, SubscriptionViewSet, InvoiceViewSet,
    PaymentMethodViewSet, StripeWebhookView
)

router = DefaultRouter()
router.register(r'commissions', CommissionViewSet, basename='commission')
router.register(r'subscriptions', SubscriptionViewSet, basename='subscription')
router.register(r'invoices', InvoiceViewSet, basename='invoice')
router.register(r'payment-methods', PaymentMethodViewSet, basename='payment-method')

urlpatterns = [
    path('', include(router.urls)),
    path('stripe/webhook/', StripeWebhookView.as_view(), name='stripe-webhook'),
]
