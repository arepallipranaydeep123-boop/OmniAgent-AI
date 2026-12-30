ANDROID_APPS = {
    "settings": "com.android.settings",
    "instagram": "com.instagram.android",
    "whatsapp": "com.whatsapp",
    "youtube": "com.google.android.youtube",
    "amazon": "in.amazon.mShop.android.shopping",
    "flipkart": "com.flipkart.android",
    "swiggy": "in.swiggy.android",
    "zomato": "com.application.zomato",
    "bookmyshow": "com.bt.bms",
    "gmail": "com.google.android.gm",
    "google_maps": "com.google.android.apps.maps"
}


def get_package(application):
    return ANDROID_APPS.get(
        application.lower().strip()
    )


def list_android_apps():
    return list(ANDROID_APPS.keys())