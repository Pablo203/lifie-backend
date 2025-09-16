from rest_framework.test import APITestCase
from ..models import FinanceAccount, FinanceCategory, FinanceExpense, FinanceIncome
from ...user_profile.models import UserPreferences
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

class FinanceAccountUnauthorizedAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='test_user')
        self.account = FinanceAccount.objects.create(
            user=self.user,
            color='#000000',
            name='Test account',
            exclude_from_total_balance=False
        )

    def test_get_accounts_states_unauthorized(self):
        response = self.client.get('/api/finances/accounts/get_total_state/')
        self.assertEqual(response.status_code, 401)

    def test_get_account_from_user_by_id_unauthorized(self):
        response = self.client.get(f'/api/finances/accounts/by-id/{self.account.id}/')
        self.assertEqual(response.status_code, 401)

    def test_get_account_from_user_by_name_unauthorized(self):
        response = self.client.get(f'/api/finances/accounts/by-name/{self.account.name}/')
        self.assertEqual(response.status_code, 401)

    def test_get_user_account_details_unauthorized(self):
        response = self.client.get(f'/api/finances/details/account/{self.account.id}/')
        self.assertEqual(response.status_code, 401)

    def test_get_dropdowns_accounts_unauthorized(self):
        response = self.client.get(f'/api/finances/dropdowns/accounts/')
        self.assertEqual(response.status_code, 401)

    def test_update_account_exclude_from_total_balance_unauthorized(self):
        response = self.client.put('/api/finances/accounts/exclude-from-balance/', {}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_get_finance_account_unauthorized(self):
        response = self.client.get('/api/finances/accounts/', {}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_create_finance_account_unauthorized(self):
        response = self.client.post('/api/finances/accounts/', {}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_update_finance_account_unauthorized(self):
        response = self.client.put('/api/finances/accounts/', {}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_delete_finance_account_unauthorized(self):
        response = self.client.delete('/api/finances/accounts/', {}, format='json')
        self.assertEqual(response.status_code, 401)

class FinanceAccountCorrectAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create(username='test_user')
        refresh = RefreshToken.for_user(self.user)
        
        self.access_token = refresh.access_token
        self.auth_headers = {'Authorization': f'Bearer {self.access_token}'}
        
        self.account = FinanceAccount.objects.create(
            user=self.user,
            color='#000000',
            name='Test account',
            exclude_from_total_balance=False
        )

        UserPreferences.objects.create(
            user=self.user,
            preferences={
                "language": 'pl',
                "profile_image_path": 'assets/img/profile-imgs/avataaars_1.png'
            },
            user_profile_picture_path='assets/img/profile-imgs/avataaars_1.png'
        )

        category = FinanceCategory.objects.create(
            user=self.user,
            name='Test category',
            color='#000000'
        )

        FinanceExpense.objects.create(
            user=self.user,
            category=category,
            account=self.account,
            amount=200
        )

        FinanceIncome.objects.create(
            user=self.user,
            category=category,
            account=self.account,
            amount=300
        )

    def test_get_dropdowns_accounts(self):
        response = self.client.get(f'/api/finances/dropdowns/accounts/', headers=self.auth_headers)
        response_json = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNTS')
        self.assertEqual(response_json['data'], [
            {
                'id': str(self.account.id),
                'name': self.account.name,
                'exclude_from_total_balance': self.account.exclude_from_total_balance,
            }
        ])

    def test_get_accounts_states(self):
        response = self.client.get('/api/finances/accounts/get_total_state/', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNT')
        self.assertEqual(response_json['data'], 100.0)

    def test_update_account_exclude_from_total_balance(self):
        self.assertEqual(self.account.exclude_from_total_balance, False)
        response = self.client.put('/api/finances/accounts/exclude-from-balance/', {'accountsIds': [self.account.id]}, format='json', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['detail'], '__RESPONSES__.SUCCESS.UPDATED.ACCOUNT')
        self.assertEqual(FinanceAccount.objects.get(id=self.account.id).exclude_from_total_balance, True)

    def test_get_account_from_user_by_id(self):
        response = self.client.get(f'/api/finances/accounts/by-id/{self.account.id}/', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNT')
        self.assertEqual(response_json['data'], [
            {
                'name': self.account.name,
                'exclude_from_total_balance': self.account.exclude_from_total_balance,
                'color': self.account.color
            }
        ])

    def test_get_user_account_by_name(self):
        response = self.client.get(f'/api/finances/accounts/by-name/{self.account.name}/', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNT')
        self.assertEqual(response_json['data'], [{'id': str(self.account.id), 'name': self.account.name}])

    def test_get_user_account_details(self):
        response = self.client.get(f'/api/finances/details/account/{self.account.id}/', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)

        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNTS')
        
        self.assertEqual(response_json['data']['state'], 100)
        self.assertEqual(response_json['data']['expenses'], 200)
        self.assertEqual(response_json['data']['incomes'], 300)
        
        self.assertEqual(response_json['data']['percentage_expense'], 100)
        self.assertEqual(response_json['data']['percentage_income'], 100)
        self.assertEqual(response_json['data']['remaining_accounts_name'], 'Pozostałe konta')

    def test_get_finance_account(self):
        response = self.client.get('/api/finances/accounts/', headers=self.auth_headers)
        response_json = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['status'], 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.FETCHED.ACCOUNTS')
        self.assertEqual(response_json['pagination'], {
                    'current_page': 1,
                    'total_pages': 1,
                    'total_items': 1,
                    'items_per_page': 10,
                    'has_next': False,
                    'has_previous': False
                })
        self.assertEqual(response_json['data'], [
                    {
                        'id': str(self.account.id),
                        'name': self.account.name,
                        'exclude_from_total_balance': self.account.exclude_from_total_balance,
                        'color': self.account.color,
                        'state':  100.0
                    }
                ],)

    def test_create_finance_account(self):
        data = {'name': 'New account', 'color': '#FFFF00', 'exclude_from_total_balance': 'true'}
        response = self.client.post('/api/finances/accounts/', data, format='json', headers=self.auth_headers)
        response_json = response.json()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response_json['detail'], '__RESPONSES__.SUCCESS.CREATED.ACCOUNT')
        self.assertEqual(FinanceAccount.objects.count(), 2)

    def test_update_finance_account(self):
        data = {'id': self.account.id, 'name': 'Updated account', 'color': '#000000', 'exclude_from_total_balance': 'true'}
        
        self.assertEqual(FinanceAccount.objects.filter(name='Test account').count(), 1)
        response = self.client.put('/api/finances/accounts/', data, format='json', headers=self.auth_headers)
        response_json = response.json()
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['detail'], '__RESPONSES__.SUCCESS.UPDATED.ACCOUNT')
        self.assertEqual(FinanceAccount.objects.filter(name='Updated account').count(), 1)

    def test_delete_finance_account(self):
        response = self.client.delete(f'/api/finances/accounts/?account_id={self.account.id}', headers=self.auth_headers)

        response_json = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response_json['message'], '__RESPONSES__.SUCCESS.DELETED.ACCOUNT')
        self.assertEqual(FinanceAccount.objects.count(), 0)
