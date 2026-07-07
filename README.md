# python

## IBKR account summary

`ibkr_account_summary.py` prints your Interactive Brokers account summary
(net liquidation value, buying power, cash balance, etc.) using the TWS/IB
Gateway API.

### Setup

1. Start Trader Workstation (TWS) or IB Gateway and log in.
2. Enable the API: File > Global Configuration > API > Settings, check
   "Enable ActiveX and Socket Clients".
3. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

### Usage

```
python3 ibkr_account_summary.py
```

By default it connects to `127.0.0.1:7497` (TWS paper trading port). Override
with flags or environment variables:

```
python3 ibkr_account_summary.py --host 127.0.0.1 --port 7496 --client-id 2 --account U1234567
```

| Env var          | Default     | Purpose                              |
| ---------------- | ----------- | ------------------------------------- |
| `IBKR_HOST`       | `127.0.0.1` | TWS/Gateway host                      |
| `IBKR_PORT`       | `7497`      | API port (7496 live, 7497 paper, 4001/4002 for Gateway) |
| `IBKR_CLIENT_ID`  | `1`         | API client id                         |
| `IBKR_ACCOUNT`    | `All`       | Account id, or `All` for every linked account |
