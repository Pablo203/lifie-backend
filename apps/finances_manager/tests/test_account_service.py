from django.test import TestCase
from ..models import FinanceAccount, FinanceCategory, FinanceExpense, FinanceIncome
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from ..services.account_services import FinanceAccountService
from django.utils.timezone import now

class FinanceAccountServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create(username='test_user')
        refresh = RefreshToken.for_user(self.user)
        
        self.access_token = refresh.access_token
        self.auth_headers = {'Authorization': f'Bearer {self.access_token}'}

        self.finance_account_service = FinanceAccountService(self.user)

        category = FinanceCategory.objects.create(user=self.user, name='Test category', color='#FFFFFF')

        self.account = FinanceAccount.objects.create(
            user=self.user,
            color='#000000',
            name='Test account',
            exclude_from_total_balance=False
        )
        
        self.excluded_account = FinanceAccount.objects.create(
            user=self.user,
            color='#000000',
            name='Test exclude account',
            exclude_from_total_balance=True
        )
        expenses = [
            FinanceExpense(
                user=self.user,
                category=category,
                account=self.account,
                date=now(),
                amount=50,
            ),
            FinanceExpense(
                user=self.user,
                category=category,
                account=self.account,
                date=now(),
                amount=30,
            ),
            FinanceExpense(
                user=self.user,
                category=category,
                account=self.account,
                date=now(),
                amount=120,
            ),
        ]
        FinanceExpense.objects.bulk_create(expenses)
        FinanceIncome.objects.create(
            user=self.user,
            category=category,
            account=self.account,
            date=now(),
            amount=1000,
        )

    def test_get_accounts_for_user(self):
        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 2)

    def test_filter_account_by_id(self):
        account = self.finance_account_service.filter_account_by_id(self.account.id)
        self.assertEqual(account.count(), 1)

    def test_get_accounts_state(self):
        state = self.finance_account_service.get_accounts_state()
        self.assertEqual(state, 800)

    def test_get_account_by_id(self):
        account = self.finance_account_service.get_account_by_id(self.account.id)
        self.assertEqual(account, self.account)
    
    def test_get_account_by_name(self):
        account = self.finance_account_service.get_account_by_name(self.account.name)
        self.assertEqual(account, self.account)

    def test_get_excluded_accounts(self):
        accounts = self.finance_account_service.get_excluded_accounts().count()
        self.assertEqual(accounts, 1)

    def test_change_exclude_from_total_balance_value(self):
        self.finance_account_service.change_exclude_from_total_balance_value([self.account.id])
        accounts = self.finance_account_service.get_excluded_accounts().count()
        self.assertEqual(accounts, 2)

    def test_get_account_state(self):
        state = self.finance_account_service.get_account_state(self.account)
        self.assertEqual(state, 800)

    def test_create_account_for_new_user(self):
        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 2)

        self.finance_account_service.create_account_for_new_user('pl')

        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 3)

    def test_create_account_for_user(self):
        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 2)

        self.finance_account_service.create_account_for_user(
            name='New account',
            exclude_from_total_balance=False,
            color='#FFFFFF'
        )

        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 3)

    def test_update_account_for_user(self):
        account = self.finance_account_service.get_account_by_name('Test account')
        self.assertNotEqual(account, None)

        FinanceAccountService.update_account_for_user(
            self.account,
            name='New Test Account',
            exclude_from_total_balance=False,
            color='#FF00FF'
        )

        with self.assertRaises(FinanceAccount.DoesNotExist):
            self.finance_account_service.get_account_by_name('Test account')
        
        account = self.finance_account_service.get_account_by_name('New Test account')
        self.assertNotEqual(account, None)

    def test_delete_account_by_id(self):
        self.finance_account_service.delete_account_by_id(self.account.id)
        accounts = self.finance_account_service.get_accounts_for_user()
        self.assertEqual(accounts.count(), 1)