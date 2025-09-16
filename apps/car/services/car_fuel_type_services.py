from ..models import CarFuelType

class CarFuelTypeService:
    def __init__(self) -> None:
        pass

    def get_car_fuel_types(self) -> list[CarFuelType]:
        return CarFuelType.objects.all()
    
    def get_car_fuel_type_by_id(self, car_fuel_type_id: str) -> CarFuelType:
        return CarFuelType.objects.get(id=car_fuel_type_id)