# Симуляция ответов от API

# --- META MOCK DATA ---
MOCK_META_CAMPAIGNS = [
    {
        "campaign_id": "meta_12345",
        "name": "Meta Summer Sale Campaign",
        "impressions": 15000,
        "clicks": 350,
        "spend": 450.75,
    },
    {
        "campaign_id": "meta_67890",
        "name": "Meta Brand Awareness Q3",
        "impressions": 50000,
        "clicks": 400,
        "spend": 300.00,
    }
]

MOCK_META_ADS = {
    "meta_12345": [
        {"ad_id": "meta_ad_1", "ad_name": "Video Creative - Beach", "impressions": 10000, "clicks": 250, "spend": 300.50},
        {"ad_id": "meta_ad_2", "ad_name": "Image Creative - Sunglasses", "impressions": 5000, "clicks": 100, "spend": 150.25},
    ],
    "meta_67890": [
        {"ad_id": "meta_ad_3", "ad_name": "Carousel - New Collection", "impressions": 50000, "clicks": 400, "spend": 300.00},
    ]
}

# --- GOOGLE MOCK DATA ---
MOCK_GOOGLE_CAMPAIGNS = [
    {
        "campaign_id": "google_98765",
        "name": "Google Search - Keywords",
        "impressions": 25000,
        "clicks": 1200,
        "spend": 850.20,
    }
]

MOCK_GOOGLE_ADS = {
    "google_98765": [
        {"ad_id": "google_ad_1", "ad_name": "Ad for 'cheap flights'", "impressions": 15000, "clicks": 900, "spend": 600.00},
        {"ad_id": "google_ad_2", "ad_name": "Ad for 'book hotel'", "impressions": 10000, "clicks": 300, "spend": 250.20},
    ]
}

# --- TIKTOK MOCK DATA ---
MOCK_TIKTOK_CAMPAIGNS = [
    {
        "campaign_id": "tiktok_alpha",
        "name": "TikTok #SummerVibes Challenge",
        "impressions": 150000,
        "clicks": 1800,
        "spend": 1100.00,
    }
]

MOCK_TIKTOK_ADS = {
    "tiktok_alpha": [
        {"ad_id": "tiktok_ad_x", "ad_name": "Influencer Dance Video", "impressions": 100000, "clicks": 1500, "spend": 950.00},
        {"ad_id": "tiktok_ad_y", "ad_name": "Brand Filter Ad", "impressions": 50000, "clicks": 300, "spend": 150.00},
    ]
}
