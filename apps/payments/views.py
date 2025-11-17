"""
Views for payments app
"""
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import stripe

from .models import Commission, Subscription, Invoice, PaymentMethod
from .serializers import (
    CommissionSerializer, SubscriptionSerializer, InvoiceSerializer,
    PaymentMethodSerializer, CreatePaymentIntentSerializer, CreateSubscriptionSerializer
)

stripe.api_key = settings.STRIPE_SECRET_KEY


class CommissionViewSet(viewsets.ModelViewSet):
    """ViewSet for Commission model"""
    serializer_class = CommissionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return Commission.objects.filter(recruiter=recruiter)
        return Commission.objects.none()

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        """Process commission payment"""
        commission = self.get_object()

        if commission.status == 'paid':
            return Response({'error': 'Commission already paid'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create Stripe payment intent
            payment_intent = stripe.PaymentIntent.create(
                amount=int(commission.amount * 100),  # Convert to cents
                currency=commission.currency.lower(),
                description=f"Commission for job {commission.application.job.title}",
                metadata={'commission_id': commission.id}
            )

            commission.stripe_payment_intent_id = payment_intent.id
            commission.status = 'processing'
            commission.save()

            return Response({
                'client_secret': payment_intent.client_secret,
                'payment_intent_id': payment_intent.id
            })

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SubscriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for Subscription model"""
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return Subscription.objects.filter(recruiter=recruiter)
        return Subscription.objects.none()

    @action(detail=False, methods=['post'])
    def create_subscription(self, request):
        """Create a new subscription"""
        from apps.recruiters.models import Recruiter
        recruiter = Recruiter.objects.get(user=request.user)

        serializer = CreateSubscriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Create or get Stripe customer
            if recruiter.stripe_customer_id:
                customer = stripe.Customer.retrieve(recruiter.stripe_customer_id)
            else:
                customer = stripe.Customer.create(
                    email=request.user.email,
                    metadata={'recruiter_id': recruiter.id}
                )
                recruiter.stripe_customer_id = customer.id
                recruiter.save()

            # Attach payment method
            stripe.PaymentMethod.attach(
                serializer.validated_data['payment_method_id'],
                customer=customer.id
            )

            # Set as default payment method
            stripe.Customer.modify(
                customer.id,
                invoice_settings={'default_payment_method': serializer.validated_data['payment_method_id']}
            )

            # Plan pricing (example)
            plan_prices = {
                'basic': {'monthly': 99, 'yearly': 990},
                'professional': {'monthly': 299, 'yearly': 2990},
                'enterprise': {'monthly': 999, 'yearly': 9990},
            }

            plan = serializer.validated_data['plan']
            billing_period = serializer.validated_data['billing_period']
            amount = plan_prices[plan][billing_period]

            # Create subscription
            stripe_subscription = stripe.Subscription.create(
                customer=customer.id,
                items=[{'price_data': {
                    'currency': 'usd',
                    'product_data': {'name': f'{plan.capitalize()} Plan'},
                    'recurring': {'interval': 'month' if billing_period == 'monthly' else 'year'},
                    'unit_amount': amount * 100,
                }}],
                metadata={'recruiter_id': recruiter.id}
            )

            # Create subscription record
            from django.utils import timezone
            subscription = Subscription.objects.create(
                recruiter=recruiter,
                plan=plan,
                status='active',
                amount=amount,
                currency='USD',
                billing_period=billing_period,
                stripe_subscription_id=stripe_subscription.id,
                stripe_customer_id=customer.id,
                start_date=timezone.now()
            )

            return Response(SubscriptionSerializer(subscription).data)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a subscription"""
        subscription = self.get_object()

        try:
            stripe.Subscription.delete(subscription.stripe_subscription_id)
            from django.utils import timezone
            subscription.status = 'canceled'
            subscription.canceled_at = timezone.now()
            subscription.save()

            return Response({'status': 'Subscription canceled'})

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for Invoice model (read-only)"""
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return Invoice.objects.filter(recruiter=recruiter)
        return Invoice.objects.none()


class PaymentMethodViewSet(viewsets.ModelViewSet):
    """ViewSet for PaymentMethod model"""
    serializer_class = PaymentMethodSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.user_type == 'recruiter':
            from apps.recruiters.models import Recruiter
            recruiter = Recruiter.objects.get(user=self.request.user)
            return PaymentMethod.objects.filter(recruiter=recruiter)
        return PaymentMethod.objects.none()

    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """Set payment method as default"""
        payment_method = self.get_object()

        # Unset other default payment methods
        PaymentMethod.objects.filter(
            recruiter=payment_method.recruiter,
            is_default=True
        ).update(is_default=False)

        payment_method.is_default = True
        payment_method.save()

        return Response({'status': 'Payment method set as default'})


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    """Handle Stripe webhooks"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except ValueError:
            return Response(status=400)
        except stripe.error.SignatureVerificationError:
            return Response(status=400)

        # Handle different event types
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            # Update commission status
            commission_id = payment_intent.get('metadata', {}).get('commission_id')
            if commission_id:
                from django.utils import timezone
                commission = Commission.objects.get(id=commission_id)
                commission.status = 'paid'
                commission.paid_at = timezone.now()
                commission.stripe_charge_id = payment_intent.get('charges', {}).get('data', [{}])[0].get('id')
                commission.save()

        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            commission_id = payment_intent.get('metadata', {}).get('commission_id')
            if commission_id:
                commission = Commission.objects.get(id=commission_id)
                commission.status = 'failed'
                commission.failure_reason = payment_intent.get('last_payment_error', {}).get('message')
                commission.save()

        return Response(status=200)
