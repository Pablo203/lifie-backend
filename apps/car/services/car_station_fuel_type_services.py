from ..models import CarStationFuelType
import logging

logger = logging.getLogger('lifie_backend')

class CarStationFuelTypeService:
    def __init__(self) -> None:
        pass

    def get_car_station_fuel_types(self) -> list[CarStationFuelType]:
        logger.info('Get car station fuel types')
        return CarStationFuelType.objects.all().order_by('name')
    
    def get_car_station_fuel_type_by_id(self, car_station_fuel_type_id: str) -> CarStationFuelType:
        return CarStationFuelType.objects.get(id=car_station_fuel_type_id)