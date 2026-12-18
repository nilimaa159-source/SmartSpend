
# Merchant-based transaction categorization

CATEGORY_KEYWORDS = {

    "Food": [
        "cu",
        "gs25",
        "7-eleven",
        "restaurant",
        "cafe",
        "coffee",
        "starbucks",
        "mcdonald",
        "burger",
        "food",
        "bakery"
    ],

    "Shopping": [
        "coupang",
        "daiso",
        "shopping",
        "olive young",
        "emart",
        "lotte mart",
        "amazon",
        "clothing"
    ],

    "Transport": [
        "bus",
        "subway",
        "taxi",
        "kakao taxi",
        "train",
        "transport",
        "korail"
    ],

    "Rent": [
        "apartment",
        "rent",
        "housing",
        "landlord"
    ],

    "Entertainment": [
        "netflix",
        "cinema",
        "cgv",
        "spotify",
        "movie",
        "game",
        "concert"
    ],

    "Education": [
        "bookstore",
        "kyobo",
        "university",
        "tuition",
        "stationery",
        "education",
        "course"
    ],

    "Other": [
        "pharmacy",
        "hospital",
        "clinic",
        "medical"
    ]
}


def categorize_transaction(merchant):

    merchant = str(merchant).lower().strip()

    for category, keywords in CATEGORY_KEYWORDS.items():

        for keyword in keywords:

            # Match short merchant names exactly
            if len(keyword) <= 2:

                if merchant == keyword:
                    return category

            elif keyword in merchant:

                return category

    return "Other"


# Test automatic categorization
if __name__ == "__main__":

    merchants = [
        "CU",
        "Starbucks",
        "Coupang",
        "Daiso",
        "Bus",
        "Subway",
        "Apartment",
        "Netflix",
        "CGV Cinema",
        "Kyobo Bookstore",
        "Pharmacy",
        "Unknown Merchant"
    ]

    print("\nAUTOMATIC CATEGORIZATION TEST\n")

    for merchant in merchants:

        category = categorize_transaction(merchant)

        print(f"{merchant:20} -> {category}")
