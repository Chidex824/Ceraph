import json
import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase


class PaymentApiTests(TestCase):
	payload = {
		'transfer_type': 'individual_to_individual',
		'sender_country': 'NG',
		'recipient_country': 'KE',
		'sender_currency': 'NGN',
		'recipient_currency': 'KES',
		'amount': '1250.00',
	}

	def setUp(self):
		self.user = get_user_model().objects.create_user(username='payer', password='test-password')

	def post_json(self, path, payload=None, **extra):
		return self.client.post(
			path,
			data=json.dumps(self.payload if payload is None else payload),
			content_type='application/json',
			**extra,
		)

	def test_rail_status_reports_both_integrations_disabled(self):
		response = self.client.get('/api/v1/payments/rails/')

		self.assertEqual(response.status_code, 200)
		rails = response.json()['rails']
		self.assertEqual({rail['id'] for rail in rails}, {'project_nexus', 'nexus_africa'})
		self.assertTrue(all(not rail['quote_enabled'] and not rail['transfer_enabled'] for rail in rails))

	def test_quote_requires_authentication(self):
		response = self.post_json('/api/v1/payments/quotes/')

		self.assertEqual(response.status_code, 401)
		self.assertEqual(response.json()['error'], 'authentication_required')

	def test_invalid_amount_is_rejected(self):
		self.client.force_login(self.user)

		response = self.post_json('/api/v1/payments/quotes/', {**self.payload, 'amount': '-1'})

		self.assertEqual(response.status_code, 400)
		self.assertIn('amount', response.json()['fields'])

	def test_non_string_transfer_type_is_rejected(self):
		self.client.force_login(self.user)

		response = self.post_json('/api/v1/payments/quotes/', {**self.payload, 'transfer_type': []})

		self.assertEqual(response.status_code, 400)
		self.assertIn('transfer_type', response.json()['fields'])

	def test_quote_fails_closed_while_rails_are_unavailable(self):
		self.client.force_login(self.user)

		response = self.post_json('/api/v1/payments/quotes/')

		self.assertEqual(response.status_code, 503)
		self.assertFalse(response.json()['quote_created'])
		self.assertFalse(response.json()['payment_created'])

	def test_transfer_requires_idempotency_key(self):
		self.client.force_login(self.user)

		response = self.post_json('/api/v1/payments/transfers/')

		self.assertEqual(response.status_code, 400)
		self.assertEqual(response.json()['error'], 'invalid_idempotency_key')

	def test_transfer_fails_closed_while_rails_are_unavailable(self):
		self.client.force_login(self.user)

		response = self.post_json(
			'/api/v1/payments/transfers/',
			HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()),
		)

		self.assertEqual(response.status_code, 503)
		self.assertFalse(response.json()['payment_created'])

# Create your tests here.
