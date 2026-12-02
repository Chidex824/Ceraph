import json
import re
import uuid
from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from .rails import get_rail_statuses

COUNTRIES = re.compile(r'^[A-Z]{2}$')
CURRENCIES = re.compile(r'^[A-Z]{3}$')
TRANSFER_TYPES = {'individual_to_individual', 'country_to_country'}
REQUEST_FIELDS = {
	'transfer_type',
	'sender_country',
	'recipient_country',
	'sender_currency',
	'recipient_currency',
	'amount',
}


def _error(code, message, status):
	return JsonResponse({'error': code, 'message': message}, status=status)


def _require_authenticated_user(request):
	if not request.user.is_authenticated:
		return _error('authentication_required', 'Sign in before requesting a payment operation.', 401)
	return None


def _read_payload(request):
	if request.content_type != 'application/json':
		return None, _error('unsupported_media_type', 'Content-Type must be application/json.', 415)

	try:
		payload = json.loads(request.body)
	except (json.JSONDecodeError, UnicodeDecodeError):
		return None, _error('invalid_json', 'The request body must contain valid JSON.', 400)

	if not isinstance(payload, dict):
		return None, _error('invalid_payload', 'The request body must be a JSON object.', 400)
	return payload, None


def _validate_payment_request(payload):
	errors = {}
	unknown_fields = set(payload) - REQUEST_FIELDS
	if unknown_fields:
		errors['unknown_fields'] = sorted(unknown_fields)

	transfer_type = payload.get('transfer_type')
	if not isinstance(transfer_type, str) or transfer_type not in TRANSFER_TYPES:
		errors['transfer_type'] = 'Use individual_to_individual or country_to_country.'

	for field in ('sender_country', 'recipient_country'):
		value = payload.get(field)
		if not isinstance(value, str) or not COUNTRIES.fullmatch(value):
			errors[field] = 'Use an uppercase ISO 3166-1 alpha-2 country code.'

	for field in ('sender_currency', 'recipient_currency'):
		value = payload.get(field)
		if not isinstance(value, str) or not CURRENCIES.fullmatch(value):
			errors[field] = 'Use an uppercase ISO 4217 alpha-3 currency code.'

	amount = payload.get('amount')
	if not isinstance(amount, str):
		errors['amount'] = 'Send the amount as a decimal string.'
	else:
		try:
			parsed_amount = Decimal(amount)
		except InvalidOperation:
			parsed_amount = None

		if parsed_amount is None or not parsed_amount.is_finite() or parsed_amount <= 0:
			errors['amount'] = 'Amount must be a finite decimal greater than zero.'
		elif len(parsed_amount.as_tuple().digits) > 18 or parsed_amount.as_tuple().exponent < -8:
			errors['amount'] = 'Amount exceeds the supported precision.'

	return errors


def _rail_unavailable(operation):
	response = {
		'error': 'payment_rail_unavailable',
		'message': f'No connected payment rail can {operation}; nothing was created.',
		'payment_created': False,
		'rails': get_rail_statuses(),
	}
	if operation == 'issue a quote':
		response['quote_created'] = False
	return JsonResponse(response, status=503)


@require_GET
def rail_status(request):
	return JsonResponse({'rails': get_rail_statuses()})


@require_POST
def create_quote(request):
	authentication_error = _require_authenticated_user(request)
	if authentication_error:
		return authentication_error

	payload, payload_error = _read_payload(request)
	if payload_error:
		return payload_error

	validation_errors = _validate_payment_request(payload)
	if validation_errors:
		return JsonResponse({'error': 'invalid_payment_request', 'fields': validation_errors}, status=400)

	return _rail_unavailable('issue a quote')


@require_POST
def create_transfer(request):
	authentication_error = _require_authenticated_user(request)
	if authentication_error:
		return authentication_error

	payload, payload_error = _read_payload(request)
	if payload_error:
		return payload_error

	validation_errors = _validate_payment_request(payload)
	if validation_errors:
		return JsonResponse({'error': 'invalid_payment_request', 'fields': validation_errors}, status=400)

	try:
		uuid.UUID(request.headers.get('Idempotency-Key', ''))
	except (ValueError, AttributeError):
		return _error('invalid_idempotency_key', 'Provide a UUID in the Idempotency-Key header.', 400)

	return _rail_unavailable('submit a transfer')

# Create your views here.
