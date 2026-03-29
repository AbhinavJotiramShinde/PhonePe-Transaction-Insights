import os
import json
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "pulse", "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "output_csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def load_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def safe_get(dct, keys, default=None):
    current = dct
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default
    return current


def get_year_quarter_files(folder_path):
    records = []

    if not os.path.exists(folder_path):
        return records

    for year in os.listdir(folder_path):
        year_path = os.path.join(folder_path, year)

        if not os.path.isdir(year_path):
            continue

        if not year.isdigit():
            continue

        for file_name in os.listdir(year_path):
            if not file_name.endswith(".json"):
                continue

            quarter = file_name.replace(".json", "")
            if not quarter.isdigit():
                continue

            file_path = os.path.join(year_path, file_name)
            records.append((int(year), int(quarter), file_path))

    return records


def get_state_year_quarter_files(folder_path):
    records = []

    if not os.path.exists(folder_path):
        return records

    for state in os.listdir(folder_path):
        state_path = os.path.join(folder_path, state)

        if not os.path.isdir(state_path):
            continue

        for year in os.listdir(state_path):
            year_path = os.path.join(state_path, year)

            if not os.path.isdir(year_path):
                continue

            if not year.isdigit():
                continue

            for file_name in os.listdir(year_path):
                if not file_name.endswith(".json"):
                    continue

                quarter = file_name.replace(".json", "")
                if not quarter.isdigit():
                    continue

                file_path = os.path.join(year_path, file_name)
                records.append((state, int(year), int(quarter), file_path))

    return records


def extract_aggregated_transaction():
    rows = []
    folder = os.path.join(DATA_DIR, "aggregated", "transaction", "country", "india", "state")

    for state, year, quarter, file_path in get_state_year_quarter_files(folder):
        data = load_json(file_path)
        tx_list = safe_get(data, ["data", "transactionData"], [])

        if not tx_list:
            continue

        for item in tx_list:
            transaction_name = item.get("name")
            instruments = item.get("paymentInstruments", [])

            for instrument in instruments:
                rows.append({
                    "state": state,
                    "year": year,
                    "quarter": quarter,
                    "transaction_name": transaction_name,
                    "transaction_type": instrument.get("type"),
                    "transaction_count": instrument.get("count"),
                    "transaction_amount": instrument.get("amount")
                })

    return pd.DataFrame(rows)


def extract_aggregated_insurance():
    rows = []
    folder = os.path.join(DATA_DIR, "aggregated", "insurance", "country", "india", "state")

    for state, year, quarter, file_path in get_state_year_quarter_files(folder):
        data = load_json(file_path)
        insurance_list = safe_get(data, ["data", "transactionData"], [])

        if not insurance_list:
            continue

        for item in insurance_list:
            insurance_name = item.get("name")
            instruments = item.get("paymentInstruments", [])

            for instrument in instruments:
                rows.append({
                    "state": state,
                    "year": year,
                    "quarter": quarter,
                    "insurance_name": insurance_name,
                    "insurance_type": instrument.get("type"),
                    "insurance_count": instrument.get("count"),
                    "insurance_amount": instrument.get("amount")
                })

    return pd.DataFrame(rows)


def extract_aggregated_user():
    rows = []
    folder = os.path.join(DATA_DIR, "aggregated", "user", "country", "india", "state")

    for state, year, quarter, file_path in get_state_year_quarter_files(folder):
        data = load_json(file_path)

        aggregated = safe_get(data, ["data", "aggregated"], {})
        users_by_device = safe_get(data, ["data", "usersByDevice"], [])

        registered_users = aggregated.get("registeredUsers")
        app_opens = aggregated.get("appOpens")

        if users_by_device:
            for item in users_by_device:
                rows.append({
                    "state": state,
                    "year": year,
                    "quarter": quarter,
                    "registered_users": registered_users,
                    "app_opens": app_opens,
                    "brand": item.get("brand"),
                    "brand_count": item.get("count"),
                    "brand_percentage": item.get("percentage")
                })
        else:
            rows.append({
                "state": state,
                "year": year,
                "quarter": quarter,
                "registered_users": registered_users,
                "app_opens": app_opens,
                "brand": None,
                "brand_count": None,
                "brand_percentage": None
            })

    return pd.DataFrame(rows)


def extract_map_transaction_hover():
    rows = []
    folder = os.path.join(DATA_DIR, "map", "transaction", "hover", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        hover_list = safe_get(data, ["data", "hoverDataList"], [])

        for item in hover_list:
            state = item.get("name")
            metrics = item.get("metric", [])

            for metric in metrics:
                rows.append({
                    "year": year,
                    "quarter": quarter,
                    "state": state,
                    "transaction_type": metric.get("type"),
                    "transaction_count": metric.get("count"),
                    "transaction_amount": metric.get("amount")
                })

    return pd.DataFrame(rows)


def extract_map_insurance_hover():
    rows = []
    folder = os.path.join(DATA_DIR, "map", "insurance", "hover", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        hover_list = safe_get(data, ["data", "hoverDataList"], [])

        for item in hover_list:
            state = item.get("name")
            metrics = item.get("metric", [])

            for metric in metrics:
                rows.append({
                    "year": year,
                    "quarter": quarter,
                    "state": state,
                    "insurance_type": metric.get("type"),
                    "insurance_count": metric.get("count"),
                    "insurance_amount": metric.get("amount")
                })

    return pd.DataFrame(rows)


def extract_map_user_hover():
    rows = []
    folder = os.path.join(DATA_DIR, "map", "user", "hover", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        hover_data = safe_get(data, ["data", "hoverData"], {})

        if not isinstance(hover_data, dict):
            continue

        for state, metrics in hover_data.items():
            rows.append({
                "year": year,
                "quarter": quarter,
                "state": state,
                "registered_users": metrics.get("registeredUsers"),
                "app_opens": metrics.get("appOpens")
            })

    return pd.DataFrame(rows)


def extract_top_transaction():
    rows = []
    folder = os.path.join(DATA_DIR, "top", "transaction", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        top_data = safe_get(data, ["data"], {})

        for level in ["states", "districts", "pincodes"]:
            items = top_data.get(level, [])

            for item in items:
                metric = item.get("metric", {})
                rows.append({
                    "year": year,
                    "quarter": quarter,
                    "ranking_level": level[:-1] if level.endswith("s") else level,
                    "entity_name": item.get("entityName"),
                    "transaction_type": metric.get("type"),
                    "transaction_count": metric.get("count"),
                    "transaction_amount": metric.get("amount")
                })

    return pd.DataFrame(rows)


def extract_top_insurance():
    rows = []
    folder = os.path.join(DATA_DIR, "top", "insurance", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        top_data = safe_get(data, ["data"], {})

        for level in ["states", "districts", "pincodes"]:
            items = top_data.get(level, [])

            for item in items:
                metric = item.get("metric", {})
                rows.append({
                    "year": year,
                    "quarter": quarter,
                    "ranking_level": level[:-1] if level.endswith("s") else level,
                    "entity_name": item.get("entityName"),
                    "insurance_type": metric.get("type"),
                    "insurance_count": metric.get("count"),
                    "insurance_amount": metric.get("amount")
                })

    return pd.DataFrame(rows)


def extract_top_user():
    rows = []
    folder = os.path.join(DATA_DIR, "top", "user", "country", "india")

    for year, quarter, file_path in get_year_quarter_files(folder):
        data = load_json(file_path)
        top_data = safe_get(data, ["data"], {})

        for level in ["states", "districts", "pincodes"]:
            items = top_data.get(level, [])

            for item in items:
                rows.append({
                    "year": year,
                    "quarter": quarter,
                    "ranking_level": level[:-1] if level.endswith("s") else level,
                    "entity_name": item.get("name"),
                    "registered_users": item.get("registeredUsers")
                })

    return pd.DataFrame(rows)


def save_csv(df, file_name):
    output_path = os.path.join(OUTPUT_DIR, file_name)
    df.to_csv(output_path, index=False)
    print(f"Saved: {output_path} | Rows: {len(df)}")


def main():
    datasets = {
        "aggregated_transaction.csv": extract_aggregated_transaction(),
        "aggregated_insurance.csv": extract_aggregated_insurance(),
        "aggregated_user.csv": extract_aggregated_user(),
        "map_transaction_hover.csv": extract_map_transaction_hover(),
        "map_insurance_hover.csv": extract_map_insurance_hover(),
        "map_user_hover.csv": extract_map_user_hover(),
        "top_transaction.csv": extract_top_transaction(),
        "top_insurance.csv": extract_top_insurance(),
        "top_user.csv": extract_top_user(),
    }

    for file_name, df in datasets.items():
        save_csv(df, file_name)

    print("\nAll extraction completed successfully.")


if __name__ == "__main__":
    main()