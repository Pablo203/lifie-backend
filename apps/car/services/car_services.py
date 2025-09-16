from ..models import Car, CarBrand, CarFuelType, CarMileageUnit
from django.contrib.auth.models import User
import logging

logger = logging.getLogger('lifie_backend')

class CarService:
    def __init__(self, user: User) -> None:
        self.user = user

    def get_cars_for_user(self, order_fields: list[str]) -> list[Car]:
        logger.info(f'Get cars for user {self.user}')
        query = Car.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def update_car_mileage(self, car: Car, new_mileage: float):
        car.mileage = new_mileage
        car.save()
    
    def get_car_for_user_by_id(self, car_id: str) -> Car:
        logger.info(f'Get car for user {self.user} by id')
        return Car.objects.get(user=self.user, id=car_id)
    
    def get_car_by_name(self, car_name: str) -> Car:
        logger.info(f'Get account by name for user {self.user}')
        return Car.objects.get(user=self.user, name=car_name)
    
    def filter_car_for_user_by_id(self, car_id: str) -> Car:
        logger.info(f'Filter car for user {self.user} by id')
        return Car.objects.filter(user=self.user, id=car_id)

    def create_car_for_user(
        self,
        brand: CarBrand,
        model: str,
        year: int,
        name: str,
        vin: str,
        registration: str,
        fuel_type: CarFuelType,
        mileage: float,
        mileage_unit: CarMileageUnit
    ) -> Car:
        logger.info(f'Create car for user {self.user}')
        return Car.objects.create(
            user=self.user,
            brand=brand,
            model=model,
            year=year,
            name=name,
            vin=vin,
            registration=registration,
            fuel_type=fuel_type,
            mileage=mileage,
            mileage_unit=mileage_unit
        )
    
    @staticmethod
    def update_car(
        car: Car,
        brand: CarBrand,
        model: str,
        year: int,
        name: str,
        vin: str,
        registration: str,
        fuel_type: CarFuelType,
        mileage: float,
        mileage_unit: CarMileageUnit
    ) -> Car:
        logger.info(f'Update car {car}')
        car.brand=brand
        car.model=model
        car.year=year
        car.name=name
        car.vin=vin
        car.registration=registration
        car.fuel_type=fuel_type
        car.mileage=mileage
        car.mileage_unit=mileage_unit
        car.save()
        return car
    
    def delete_car_by_id(self, car_id: str) -> bool:
        logger.info(f'Delete car for user {self.user}')
        try:
            car = Car.objects.get(id=car_id, user=self.user)
            car.delete()
            return True
        except Car.DoesNotExist:
            return False
