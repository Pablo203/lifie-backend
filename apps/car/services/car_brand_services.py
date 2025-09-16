from ..models import CarBrand
import logging

logger = logging.getLogger('lifie_backend')

class CarBrandService:
    def __init__(self) -> None:
        pass

    def get_car_brands(self) -> list[CarBrand]:
        logger.info('Get car brands')
        return CarBrand.objects.all().order_by('name')
    
    def get_car_brand_by_id(self, car_brand_id: str) -> CarBrand:
        logger.info('Get car brand by id')
        return CarBrand.objects.get(id=car_brand_id)