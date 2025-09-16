from datetime import datetime
from dateutil.relativedelta import relativedelta
import stripe

import json

from django.views import View

from django.http import HttpRequest

from django.conf import settings
from ...user_profile.services.notification_services import UserNotificationService
from ...authorization.services.user_service import GetUserService
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from django.http import JsonResponse
from lifie_backend.settings import STRIPE_FRONTEND_REDIRECT_URL

from rest_framework.views import APIView
from rest_framework.response import Response
from ..models import UserSubscriptions
from ..services.subscriptions_services import UserSubscriptionsService, SubscriptionService

stripe.api_key = settings.STRIPE_SECRET_KEY

import logging

logger = logging.getLogger('lifie_backend')

@method_decorator(csrf_exempt, name='dispatch')
class CheckoutSessionView(APIView):
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        YOUR_DOMAIN = STRIPE_FRONTEND_REDIRECT_URL

        data = json.loads(request.body)
        subscription_type_name = data['subscription_type']
        platform = data.get('platform', 'web')

        subscription = SubscriptionService().get_subscription_by_type(subscription_type_name)

        if platform == 'mobile':
            # success_url = 'Lifie://success'
            # cancel_url = 'Lifie://cancel'
            success_url = f'{YOUR_DOMAIN}api/subscriptions/stripe/mobile-success'
            cancel_url = f'{YOUR_DOMAIN}api/subscriptions/stripe/mobile-cancel'
        else:
            success_url = YOUR_DOMAIN + '/subscriptions'
            cancel_url = YOUR_DOMAIN + '/subscriptions'

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            mode='subscription',
            line_items=[
                {
                    'price': subscription.stripe_module_price_id,
                    'quantity': 1,
                },
            ],
            success_url=success_url,
            cancel_url=cancel_url,
        )

        return Response({'id': checkout_session.id, 'url': checkout_session.url})
    
@method_decorator(csrf_exempt, name='dispatch')
class CancelSubscriptionView(APIView):
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:
            data = json.loads(request.body)
            subscription_id = data.get('subscription_id')
            if not subscription_id:
                return Response({'error': '__RESPONSES__.ERRORS.REQUIRED.SUBSCRIPTION_ID'}, status=400)
            
            canceled_subscription = stripe.Subscription.delete(subscription_id)
            
            return Response({
                'message': '__RESPONSES__.SUCCESS.DELETED.SUBSCRIPTION',
                'canceled_subscription': canceled_subscription
            }, status=200)
        except stripe.error.StripeError as ex:
            logger.error(f"Error in CancelSubscriptionView post: {str(ex)}")
            # Handle error from Stripe
            return Response({'error': str(ex)}, status=400)
        except Exception as ex:
            logger.error(f"Error in CancelSubscriptionView post: {str(ex)}")
            return Response({'error': '__RESPONSES__.ERRORS.SOMETHING_WENT_WRONG'}, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(View):
    def post(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_KEY
            )
        except ValueError as ex:
            logger.error(f"Error in StripeWebhookView post: {str(ex)}")
            return JsonResponse({'error': '__RESPONSES__.ERRORS.INVALID_PAYLOAD'}, status=400)
        except stripe.error.SignatureVerificationError as ex:
            logger.error(f"Error in StripeWebhookView post: {str(ex)}")
            return JsonResponse({'error': '__RESPONSES__.ERRORS.INVALID_SIGNATURE'}, status=400)


        if event['type'] == 'invoice.payment_succeeded':
            session = event['data']['object']
            user = GetUserService().get_user_by_email(session['customer_email'])

            price_id = session['lines']['data'][0]['plan']['id']

            subscription = SubscriptionService().get_subscription_by_stripe_price_id(price_id)
            subscription_status = SubscriptionService().get_subscription_status_by_name('active')

            try:
                user_subscription = UserSubscriptionsService(user).get_user_active_subscription(subscription)
                UserSubscriptionsService(user).update_subscription_expiration(
                    user_subscription,
                    datetime.fromtimestamp(int(session['created'])) + relativedelta(months=1, days=8),
                    session['subscription']
                )
            except UserSubscriptions.DoesNotExist:
                UserSubscriptionsService(user).create_user_subscription(
                    subscription,
                    datetime.fromtimestamp(int(session['created'])) + relativedelta(months=1, days=8),
                    datetime.now(),
                    subscription_status,
                    session['subscription']
                )

                UserNotificationService(user).create_notification('subscription_started')
            
        if event['type'] == 'customer.subscription.deleted':
            session = event['data']['object']

            UserSubscriptionsService.cancel_user_subscription(session['items']['data'][0]['subscription'])

        return JsonResponse({'status': 'success'})
    