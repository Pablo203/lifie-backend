from ..models import FinanceCurrency
import logging

logger = logging.getLogger('lifie_backend')

class FinanceCurrencyService:
    def __init__(self) -> None:
        pass

    def get_currencies(self) -> list[FinanceCurrency]:
        logger.info('Get currencies')
        return FinanceCurrency.objects.all().order_by('name')
    
    def get_currency_by_id(self, currency_id: str) -> FinanceCurrency:
        logger.info('Get currency by id')
        return FinanceCurrency.objects.get(id=currency_id)