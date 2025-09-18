# CryptoEnter Tron Indexer Python SDK

Лёгкий Python‑клиент для работы с Tron Indexer API (см. `api-docs.yml`). Без внешних зависимостей — используется только стандартная библиотека (`urllib`).

- Аутентификация: заголовок `X-API-Key`
- Базовый URL по умолчанию: `https://cryptoenter.io`
- Поддерживаемая версия Python: 3.10+

## Установка

Из исходников (локально):

```bash
pip install -e .
```

Или добавьте репозиторий в зависимости вашего проекта и установите пакет.

## Быстрый старт

```python
from cryptoenter_sdk import TronIndexerClient

# Можно передать API‑ключ явно или через переменную окружения CRYPTOENTER_API_KEY
client = TronIndexerClient(api_key="<ВАШ_API_KEY>")

# Проверка состояния сервиса
print(client.health())

# Информация о ноде
print(client.get_node_info())

# Последний блок
print(client.get_last_block())

# Транзакция по хэшу
print(client.get_transaction_by_hash("aa451147fe9bc4514ebc6adc58582eabd480c2869a649571a9262d2e95dae9cd"))
```

## Конфигурация

```python
TronIndexerClient(
    api_key: str | None = None,         # ключ для заголовка X-API-Key
    base_url: str = "https://cryptoenter.io",  # базовый URL сервиса
    timeout: float = 30.0,              # таймаут HTTP‑запросов (сек)
    user_agent: str = "cryptoenter-trx-sdk/0.1.0",
)
```

Также можно установить ключ в переменную окружения:

```bash
export CRYPTOENTER_API_KEY=<ВАШ_API_KEY>
```

## Поддерживаемые методы

Группы и соответствующие эндпоинты (возвращают словари Python с JSON‑ответами):

- Info
  - `health()` — GET `/api/v1/trx/health`
  - `get_node_info()` — GET `/api/v1/trx/info`

- Block
  - `get_last_block()` — GET `/api/v1/trx/block/last`
  - `get_block_by_number(block_number)` — GET `/api/v1/trx/block/{blockNumber}`
  - `get_block_by_hash(block_hash)` — GET `/api/v1/trx/block/hash/{blockHash}`
  - `get_latest_blocks(num)` — GET `/api/v1/trx/block/latest/{num}`

- Transactions
  - `get_transaction_by_hash(tx_hash)` — GET `/api/v1/trx/transactions/{hash}`

- Address
  - `get_transactions_by_address(address, page=1, per_page=20, currency="all")` — GET `/api/v1/trx/address/{address}/transactions`

- Account
  - `validate_address(address)` — GET `/api/v1/trx/account/{address}/validate`
  - `get_account(address)` — GET `/api/v1/trx/account/{address}`
  - `get_account_balance(address)` — GET `/api/v1/trx/account/{address}/balance`
  - `create_address(mnemonic=None)` — POST `/api/v1/trx/account/`
  - `generate_private_key(mnemonic)` — POST `/api/v1/trx/account/privatekey`
  - `send_trx(private_key, to_address, amount)` — POST `/api/v1/trx/account/send` (amount в SUN)
  - `send_usdt(private_key, to_address, amount, fee_limit=None)` — POST `/api/v1/trx/account/send/usdt` (amount в USDT, `fee_limit` в SUN)

- Webhooks
  - `list_webhooks()` — GET `/api/v1/trx/webhooks`
  - `create_webhook(coin, webhook_url, addresses, is_active=True)` — POST `/api/v1/trx/webhooks`
  - `get_webhook(webhook_id)` — GET `/api/v1/trx/webhooks/{webhook}`
  - `update_webhook(webhook_id, coin, webhook_url, addresses, is_active=None)` — PUT `/api/v1/trx/webhooks/{webhook}`
  - `delete_webhook(webhook_id)` — DELETE `/api/v1/trx/webhooks/{webhook}`

## Примеры

```python
# Пагинация по адресным транзакциям
resp = client.get_transactions_by_address(
    address="TLWKepDBC8RZjAhtWyNqASyzgyVyHUuS7o",
    page=1,
    per_page=20,
    currency="trx",  # или "usdt" / "all"
)
print(resp["pagination"])

# Отправка TRX (amount в SUN)
send_result = client.send_trx(
    private_key="<HEX_PRIVATE_KEY>",
    to_address="TFPn7vYQckxhKxhHX5CaAzWCnbYJCgG2DF",
    amount=1_000_000,  # 1 TRX
)
print(send_result)

# Отправка USDT (amount в десятичном формате)
send_usdt_result = client.send_usdt(
    private_key="<HEX_PRIVATE_KEY>",
    to_address="TFPn7vYQckxhKxhHX5CaAzWCnbYJCgG2DF",
    amount=5.75,
    fee_limit=30_000_000,  # по умолчанию на сервере 30M SUN
)
print(send_usdt_result)
```

## Обработка ошибок

SDK выбрасывает исключения:

- `ApiError(status_code, message, payload)` — базовая ошибка
- `ValidationError` — 400 Bad Request
- `UnauthorizedError` — 401/403
- `NotFoundError` — 404

Пример:

```python
from cryptoenter_sdk import TronIndexerClient, NotFoundError

client = TronIndexerClient(api_key="...")
try:
    tx = client.get_transaction_by_hash("deadbeef...")
except NotFoundError:
    print("Транзакция не найдена")
```

## Примечания

- Возвращаемые структуры повторяют JSON API. Типы не жёстко фиксированы — при необходимости вы можете оборачивать их в собственные модели.
- Таймаут по умолчанию 30 сек. Настраивается параметром `timeout` клиента.
