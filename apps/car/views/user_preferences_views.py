import json

from rest_framework.views import APIView
from rest_framework.response import Response

from django.http import HttpRequest

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from ...utils.services import get_user_by_id, ResponseService
from ...finances_manager.services.category_services import FinanceCategoryService
from ...finances_manager.services.account_services import FinanceAccountService
from ..services.user_preferences_services import CarUserPreferencesService
from ..models import FinanceAccount, FinanceCategory
import logging

logger = logging.getLogger('lifie_backend')

@method_decorator(csrf_exempt, name='dispatch')
class CarUserPreferencesView(APIView):
    def get(self, request: HttpRequest) -> Response:
        logger.info(f"User {request.user} accessed {request.path}")
        user = get_user_by_id(request.user.id)
        user_preferences = CarUserPreferencesService(user).get_user_preferences()

        return ResponseService().get_success_response('__RESPONSES__.FETCHED.USER_PREFERENCES', [user_preferences])
    
    def put(self, request: HttpRequest):
        logger.info(f"User {request.user} accessed {request.path}")
        try:   
            data = json.loads(request.body)

            add_fueling_to_expenses = data.get('add_fueling_to_expenses')
            add_insurance_to_expenses = data.get('add_insurance_to_expenses')
            add_invoice_to_expenses = data.get('add_invoice_to_expenses')
            add_ticket_to_expenses = data.get('add_ticket_to_expenses')

            fueling_expense_description = data.get('fueling_expense_description')
            fueling_account_id = data.get('fueling_finances_account')
            fueling_category_id = data.get('fueling_finances_category')

            insurance_expense_description = data.get('insurance_expense_description')
            insurance_account_id = data.get('insurance_finances_account')
            insurance_category_id = data.get('insurance_finances_category')

            invoice_expense_description = data.get('invoice_expense_description')
            invoice_account_id = data.get('invoice_finances_account')
            invoice_category_id = data.get('invoice_finances_category')

            ticket_expense_description = data.get('ticket_expense_description')
            ticket_account_id = data.get('ticket_finances_account')
            ticket_category_id = data.get('ticket_finances_category')

            user = get_user_by_id(request.user.id)
            try:
                if (add_fueling_to_expenses and (fueling_account_id is None or fueling_category_id is None)):
                    raise Exception('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_CATEGROY_FUELING')

                if (add_insurance_to_expenses and (insurance_account_id is None or insurance_category_id is None)):
                    raise Exception('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_CATEGORY_INSURANCE')
                
                if (add_invoice_to_expenses and (invoice_account_id is None or invoice_category_id is None)):
                    raise Exception('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_CATEGORY_INVOICE')

                if (add_ticket_to_expenses and (ticket_account_id is None or ticket_category_id is None)):
                    raise Exception('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT_CATEGORY_INVOICE')
                
                fueling_account = FinanceAccountService(user).get_account_by_id(fueling_account_id) if fueling_account_id is not None else None
                fueling_category = FinanceCategoryService(user).get_category_by_id(fueling_category_id) if fueling_category_id is not None else None

                insurance_account = FinanceAccountService(user).get_account_by_id(insurance_account_id) if insurance_account_id is not None else None
                insurance_category = FinanceCategoryService(user).get_category_by_id(insurance_category_id) if insurance_category_id is not None else None

                invoice_account = FinanceAccountService(user).get_account_by_id(invoice_account_id) if invoice_account_id is not None else None
                invoice_category = FinanceCategoryService(user).get_category_by_id(invoice_category_id) if invoice_category_id is not None else None

                ticket_account = FinanceAccountService(user).get_account_by_id(ticket_account_id) if ticket_account_id is not None else None
                ticket_category = FinanceCategoryService(user).get_category_by_id(ticket_category_id) if ticket_category_id is not None else None
            except FinanceCategory.DoesNotExist as ex:
                logger.error(f"Error in CarUserPreferencesView put: {str(ex)}")
                return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.CATEGORY')
            except FinanceAccount.DoesNotExist as ex:
                logger.error(f"Error in CarUserPreferencesView put: {str(ex)}")
                return ResponseService().get_error_response('__RESPONSES__.ERRORS.NOT_FOUND.ACCOUNT')
            except Exception as ex:
                logger.error(f"Error in CarUserPreferencesView put: {str(ex)}")
                return ResponseService().get_error_response(ex)
            
            fueling_expense_description = fueling_expense_description if fueling_expense_description is not None else ''
            insurance_expense_description = insurance_expense_description if insurance_expense_description is not None else ''
            invoice_expense_description = invoice_expense_description if invoice_expense_description is not None else ''
            ticket_expense_description = ticket_expense_description if ticket_expense_description is not None else ''


            
            CarUserPreferencesService(user).update_user_car_preferences(
                add_fueling_to_expenses,
                fueling_expense_description,
                fueling_account,
                fueling_category,
                add_insurance_to_expenses,
                insurance_expense_description,
                insurance_account,
                insurance_category,
                add_invoice_to_expenses,
                invoice_expense_description,
                invoice_account,
                invoice_category,
                add_ticket_to_expenses,
                ticket_expense_description,
                ticket_account,
                ticket_category
            )

            return Response({'detail': '__RESPONSES__.SUCCESS.UPDATED.USER_PREFERENCES',}, status=200)

        except json.JSONDecodeError as ex:
            logger.error(f"Error in CarUserPreferencesView put: {str(ex)}")
            return Response({'detail': '__RESPONSES__.ERRORS.INVALID_JSON'}, status=400)
        except Exception as ex:
            logger.error(f"Error in CarUserPreferencesView put: {str(ex)}")
            return Response({'detail': str(ex)}, status=400)