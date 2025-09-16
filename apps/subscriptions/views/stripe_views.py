from django.http import HttpResponse
from django.template import loader
from django.views.decorators.csrf import csrf_exempt

from django.http import HttpRequest

@csrf_exempt
def stripe_mobile_success(request: HttpRequest):
    session_id = request.GET.get('session_id', '')
    template = loader.get_template('stripe_redirect.html')
    context = {
        'redirect_url': f'Lifie://success'
    }
    return HttpResponse(template.render(context, request))


@csrf_exempt
def stripe_mobile_cancel(request: HttpRequest):
    template = loader.get_template('stripe_redirect.html')
    context = {
        'redirect_url': 'Lifie://cancel'
    }
    return HttpResponse(template.render(context, request))
