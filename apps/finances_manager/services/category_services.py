from ..models import FinanceCategory
from django.contrib.auth.models import User
from ..translations import categories_translations
import logging

logger = logging.getLogger('lifie_backend')

class FinanceCategoryService:
    def __init__(self, user: User = None) -> None:
        self.user = user

    def get_category_by_id(self, category_id: str) -> FinanceCategory:
        logger.info(f'Get category by id')
        return FinanceCategory.objects.get(id=category_id, user=self.user)
    
    def create_categories_for_new_user(self, lang: str) -> list[FinanceCategory]:
        logger.info(f'Create categories for new user {self.user}')
        categories_names = categories_translations.get(lang, categories_translations['pl'])
        return FinanceCategory.objects.bulk_create([
            FinanceCategory(user=self.user, name=categories_names['bills'], color='rgb(255, 255, 0)'),
            FinanceCategory(user=self.user, name=categories_names['car'], color='rgb(0, 0, 128)'),
            FinanceCategory(user=self.user, name=categories_names['clothes'], color='rgb(191, 64, 191)'),
            FinanceCategory(user=self.user, name=categories_names['communications'], color='rgb(192, 192, 192)'),
            FinanceCategory(user=self.user, name=categories_names['eating_out'], color='rgb(0, 255, 255)'),
            FinanceCategory(user=self.user, name=categories_names['entertainment'], color='rgb(255, 165, 0)'),
            FinanceCategory(user=self.user, name=categories_names['food'], color='rgb(255, 105, 180)'),
            FinanceCategory(user=self.user, name=categories_names['gifts'], color='rgb(0, 255, 255)'),
            FinanceCategory(user=self.user, name=categories_names['health'], color='rgb(255, 0, 0)'),
            FinanceCategory(user=self.user, name=categories_names['house'], color='rgb(198, 226, 255)'),
            FinanceCategory(user=self.user, name=categories_names['pets'], color='rgb(0, 255, 0)'),
            FinanceCategory(user=self.user, name=categories_names['sports'], color='rgb(0, 255, 0)'),
            FinanceCategory(user=self.user, name=categories_names['taxi'], color='rgb(255, 255, 0)'),
            FinanceCategory(user=self.user, name=categories_names['toiletry'], color='rgb(0, 0, 128)'),
            FinanceCategory(user=self.user, name=categories_names['transport'], color='rgb(192, 192, 192)'),
            FinanceCategory(user=self.user, name=categories_names['deposits'], color='rgb(150, 249, 123)'),
            FinanceCategory(user=self.user, name=categories_names['salary'], color='rgb(0, 255, 0)'),
            FinanceCategory(user=self.user, name=categories_names['savings'], color='rgb(3, 87, 0)')
        ])
    
    def get_categories_for_user(self, order_fields: list[str] | None = None,) -> list[FinanceCategory]:
        logger.info(f'Get categories for user {self.user}')
        query = FinanceCategory.objects.filter(user=self.user)

        if order_fields is not None:
            return query.order_by(*order_fields)
        return query
    
    def get_category_by_name(self, category_name: str) -> FinanceCategory:
        logger.info(f'Get category by name')
        return FinanceCategory.objects.get(user=self.user, name=category_name)

    def create_category_for_user(self, name: str, color: str) -> FinanceCategory:
        logger.info(f'Create category for user {self.user}')
        return FinanceCategory.objects.create(user=self.user, name=name, color=color)

    @staticmethod
    def update_category_for_user(category: FinanceCategory, name: str, color: str) -> FinanceCategory:
        logger.info(f'Update category for user {category.user}')
        category.name = name
        category.color = color
        category.save()
        return category

    @staticmethod
    def delete_category_by_id(category_id: str) -> bool:
        logger.info(f'Delete category by id')
        try:
            category = FinanceCategory.objects.get(id=category_id)
            category.delete()
            return True
        except FinanceCategory.DoesNotExist:
            return False
