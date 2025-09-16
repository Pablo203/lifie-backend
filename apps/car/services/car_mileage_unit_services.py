from ..models import CarMileageUnit
import logging

logger = logging.getLogger('lifie_backend')

class CarMileageUnitService:
    def __init__(self) -> None:
        pass

    def get_car_mileage_units(self) -> list[CarMileageUnit]:
        logger.info('Get car mileage units')
        return CarMileageUnit.objects.all()
    
    def get_car_mileage_unit_by_id(self, car_mileage_unit_id: str) -> CarMileageUnit:
        return CarMileageUnit.objects.get(id=car_mileage_unit_id)