import json
from datetime import date

try:
    import config
except ImportError:
    print("ERROR: config.py not found. Please copy config.py.example to config.py and fill it out.")
    exit(1)

from ads_aggregator.aggregator import AdsAggregator
from ads_aggregator.rotator import CreativeRotator
from ads_aggregator.clients.meta import MetaAdsClient
from ads_aggregator.clients.google import GoogleAdsClient
from ads_aggregator.clients.tiktok import TikTokAdsClient


def run():
    """Главная функция для запуска агрегации и демонстрации."""

    start_date = date(2025, 8, 1)
    end_date = date(2025, 8, 26)

    clients = [
        MetaAdsClient(config.META_CONFIG, config.MOCK_API_CALLS),
        GoogleAdsClient(config.GOOGLE_CONFIG, config.MOCK_API_CALLS),
        TikTokAdsClient(config.TIKTOK_CONFIG, config.MOCK_API_CALLS),  # Пример расширяемости
    ]

    aggregator = AdsAggregator(clients=clients)
    final_data = aggregator.get_aggregated_data(start_date, end_date)

    print("\n✅ --- UNIFIED JSON OUTPUT --- ✅")
    print(json.dumps(final_data, indent=2))

    if final_data and final_data[0].get("ads"):
        print("\n🔄 --- CREATIVE ROTATOR DEMO --- 🔄")
        sample_creatives = final_data[0]["ads"]
        print(f"Creatives for rotation from campaign: '{final_data[0]['name']}'")

        try:
            rotator = CreativeRotator(sample_creatives)

            # Round Robin
            print("\n--- Strategy: round_robin ---")
            print(f"1st choice: {rotator.choose_next('round_robin')['ad_name']}")
            print(f"2nd choice: {rotator.choose_next('round_robin')['ad_name']}")

            # Best CTR
            best_ctr_creative = rotator.choose_next('best_ctr')
            print("\n--- Strategy: best_ctr ---")
            print(f"Choice: {best_ctr_creative['ad_name']} (CTR: {best_ctr_creative['ctr']}%)")

            # Lowest CPC
            lowest_cpc_creative = rotator.choose_next('lowest_cpc')
            print("\n--- Strategy: lowest_cpc ---")
            print(f"Choice: {lowest_cpc_creative['ad_name']} (CPC: ${lowest_cpc_creative['cpc']})")

        except ValueError as e:
            print(f"Could not demonstrate rotator: {e}")
    else:
        print("\nCould not demonstrate rotator: No creatives found in the first campaign.")


if __name__ == "__main__":
    run()
