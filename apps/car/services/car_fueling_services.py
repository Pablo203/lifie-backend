from ..models import CarFueling, Car
from datetime import datetime
from django.contrib.auth.models import User
from .car_services import CarService
from .car_expenses_services import CarFuelingExpensesService
from .user_preferences_services import CarUserPreferencesService
import logging

logger = logging.getLogger('lifie_backend')

class CarFuelingService:
    def __init__(self, user: User) -> None:
        self.user = user

    def filter_car_fuelings_for_details(self, car: Car) -> list[CarFueling]:
        return CarFueling.objects.filter(car=car).order_by('-date_of_fueling')[:5]

    def get_car_fuelings_for_user(self, order_fields: list[str]) -> list[CarFueling]:
        logger.info(f'Get cars fuelings for user {self.user}')
        query = CarFueling.objects.filter(user=self.user)
        if order_fields is not None:
            return query.order_by(*order_fields)

        return query
    
    def get_car_fueling_for_user_by_id(self, car_fueling_id: str) -> CarFueling:
        logger.info(f'Get car fueling for user {self.user} by id')
        return CarFueling.objects.get(user=self.user, id=car_fueling_id)
    
    def filter_car_fueling_for_user_by_id(self, car_fueling_id: str) -> CarFueling:
        logger.info(f'Filter car fueling for user {self.user} by id')
        return CarFueling.objects.filter(user=self.user, id=car_fueling_id)
    
    def create_car_fueling_for_user(
        self,
        car: Car,
        price_per_liter: float,
        liters: float,
        total_price: float,
        distance_travelled: float,
        old_mileage: float,
        new_mileage: float,
        date_of_fueling: datetime,
        time_of_fueling: datetime
    ) -> CarFueling:
        logger.info(f'Create car fueling for user {self.user}')

        if (distance_travelled != '' and new_mileage == ''):
            new_mileage = old_mileage + float(distance_travelled)
        elif (distance_travelled == '' and new_mileage != ''):
            distance_travelled = float(new_mileage) - old_mileage

        fueling = CarFueling.objects.create(
            user=self.user,
            car=car,
            price_per_liter=price_per_liter,
            liters=liters,
            total_price=total_price,
            distance_travelled=distance_travelled,
            old_mileage=old_mileage,
            new_mileage=new_mileage,
            date_of_fueling=date_of_fueling,
            time_of_fueling=time_of_fueling
        )

        car.mileage = new_mileage
        car.save()

        preferences = CarUserPreferencesService(self.user).get_user_preferences()

        if not preferences['add_fueling_to_expenses']:
            return fueling
        
        casted_price = float(price_per_liter)
        casted_liters = float(liters)
        casted_total_price = float(total_price)

        calculated_price = casted_price * casted_liters

        price_for_expense = 0

        if (calculated_price == casted_total_price):
            price_for_expense = casted_total_price
        elif (calculated_price > casted_total_price):
            price_for_expense = calculated_price
        else:
            price_for_expense = total_price

        CarFuelingExpensesService(self.user, fueling).create_expense_for_fueling(
            price_for_expense,
            date_of_fueling
        )

        return fueling
    
    @staticmethod
    def update_car_fueling(
        car_fueling: CarFueling,
        car: Car,
        price_per_liter: float,
        liters: float,
        total_price: float,
        distance_travelled: float,
        date_of_fueling: datetime,
        time_of_fueling: datetime
    ) -> CarFueling:
        logger.info(f'Update car fueling {car_fueling}')
        car_fueling.car=car
        car_fueling.price_per_liter=price_per_liter
        car_fueling.liters=liters
        car_fueling.total_price=total_price
        car_fueling.distance_travelled=distance_travelled
        car_fueling.date_of_fueling=date_of_fueling
        car_fueling.time_of_fueling=time_of_fueling
        car_fueling.save()

        preferences = CarUserPreferencesService(car_fueling.user).get_user_preferences()

        if not preferences['add_fueling_to_expenses']:
            return car_fueling
        
        casted_price = float(price_per_liter)
        caster_liters = float(liters)
        casted_total_price = float(total_price)

        calculated_price = casted_price * caster_liters

        price_for_expense = 0

        if (calculated_price == casted_total_price):
            price_for_expense = casted_total_price
        elif (calculated_price > casted_total_price):
            price_for_expense = calculated_price
        else:
            price_for_expense = total_price

        CarFuelingExpensesService(car_fueling.user, car_fueling).update_expense_for_fueling(
            price_for_expense,
            date_of_fueling
        )

        return car_fueling
    
    def delete_car_fueling_by_id(self, car_fueling_id: str) -> bool:
        logger.info(f'Delete car fueling for user {self.user}')
        try:
            preferences = CarUserPreferencesService(self.user).get_user_preferences()
            car_fueling = CarFueling.objects.get(id=car_fueling_id, user=self.user)

            if preferences['add_fueling_to_expenses']:
                CarFuelingExpensesService(self.user, car_fueling).delete_expense_for_fueling()

            travelled_distance = car_fueling.distance_travelled
            new_mileage = car_fueling.car.mileage - float(travelled_distance)
            CarService(self.user).update_car_mileage(car_fueling.car, new_mileage)

            car_fueling.delete()
            return True
        except CarFueling.DoesNotExist:
            return False