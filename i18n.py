"""Bilingual (English / Burmese) string table for GSF ID Extractor & Play Register Helper."""

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "app_title": "GSF ID Extractor & Play Register Helper",
        "tab_tool": "Tool",
        "tab_guide": "Guide",
        "device_section": "1. Connected Device",
        "no_devices": "No devices detected",
        "refresh": "Refresh",
        "model": "Model",
        "android": "Android",
        "root_status": "Root",
        "rooted": "Rooted",
        "no_root": "No Root",
        "unauthorized": "Unauthorized",
        "extract_section": "2. Extract GSF ID (Android ID)",
        "extract_btn": "Extract GSF ID",
        "extracting": "Extracting...",
        "gsf_placeholder": "Click 'Extract GSF ID' to read ID...",
        "hex_label": "Hex",
        "copy_btn": "Copy ID",
        "copied": "Copied!",
        "open_reg_btn": "Open Register Page",
        "helpers_section": "3. Post-Register Helpers",
        "clear_cache_btn": "Clear Play Store Cache",
        "reboot_btn": "Reboot Device",
        "log_section": "Live Log",
        "confirm_title": "Confirm Action",
        "confirm_clear": "Clear Google Play Store data & Play Services cache on this device?",
        "confirm_reboot": "Reboot the selected Android device now?",
        "adb_missing": "adb.exe not found! Ensure ADB is installed or in ./bin/adb.exe.",
        "err_unauthorized": "Device is unauthorized. Tap 'Allow USB Debugging' on your phone screen, then click Refresh.",
        "err_no_root": "Root access not detected. Grant Root to Shell (com.android.shell) in KernelSU / Magisk / APatch, or use Temp Root.",
        "err_not_found": "GSF ID not found yet. Connect phone to Wi-Fi, open Play Store once, and try again.",
        "guide_title": "How to Use — Step-by-Step Guide",
        "guide_body": """[1] PREREQUISITES (BEFORE YOU START)
• Enable USB Debugging: Settings > About Phone > tap Build Number 7 times > Developer Options > enable USB Debugging.
• Connect your phone via USB and tap 'Allow' on the 'Allow USB debugging?' prompt on your phone screen.
• Root / Temp Root (Android 11+): Open KernelSU, Magisk, or APatch and grant Superuser permission to 'Shell' (com.android.shell).

[2] STEP-BY-STEP INSTRUCTIONS
Step 1: Click 'Refresh' and select your phone from the dropdown. Confirm Root shows 'Rooted'.
Step 2: Click 'Extract GSF ID'. The tool automatically checks Android 8-14 (gsf) and Android 15-16+ (gms) paths without needing sqlite3 on the phone.
Step 3: Click 'Copy ID', then click 'Open Register Page' to open google.com/android/uncertified/.
Step 4: Sign in with your Google account, paste the Decimal GSF ID, complete the 'I'm not a robot' captcha, and click 'Register'.
Step 5: Wait 5-15 minutes for Google servers to update, then click 'Clear Play Store Cache' and 'Reboot Device'.

[3] TROUBLESHOOTING FAQ
• 'Unauthorized' status: Unplug and replug USB cable, revoke USB debugging authorizations in Developer Options, and tap 'Allow' again.
• 'No Root' on KernelSU/Magisk: Check Superuser tab in your root manager and make sure 'Shell' is enabled.
• 'gservices.db not found': Connect the phone to Wi-Fi, open Google Play Store once so GSF initializes, then click 'Extract GSF ID' again.""",
    },
    "my": {
        "app_title": "GSF ID ထုတ်ယူရန်နှင့် Play Certified Register Tool",
        "tab_tool": "Tool (အသုံးပြုရန်)",
        "tab_guide": "Guide (အသုံးပြုနည်း)",
        "device_section": "၁။ ချိတ်ဆက်ထားသော ဖုန်း",
        "no_devices": "ဖုန်းချိတ်ဆက်ထားခြင်း မရှိပါ",
        "refresh": "ပြန်စစ်မည်",
        "model": "မော်ဒယ်",
        "android": "Android",
        "root_status": "Root",
        "rooted": "Root ရရှိသည်",
        "no_root": "Root မရှိပါ",
        "unauthorized": "ခွင့်ပြုချက်မရှိသေး",
        "extract_section": "၂။ GSF ID ထုတ်ယူရန်",
        "extract_btn": "GSF ID ထုတ်မည်",
        "extracting": "ထုတ်ယူနေသည်...",
        "gsf_placeholder": "GSF ID ထုတ်မည် ခလုတ်ကို နှိပ်ပါ...",
        "hex_label": "Hex",
        "copy_btn": "ID ကူးမည်",
        "copied": "ကူးပြီးပါပြီ!",
        "open_reg_btn": "Register စာမျက်နှာဖွင့်မည်",
        "helpers_section": "၃။ Register ပြီးနောက် လုပ်ဆောင်ရန်",
        "clear_cache_btn": "Play Store Cache ရှင်းမည်",
        "reboot_btn": "ဖုန်း Reboot ချမည်",
        "log_section": "လုပ်ဆောင်မှု မှတ်တမ်း (Log)",
        "confirm_title": "အတည်ပြုပါ",
        "confirm_clear": "Google Play Store Data နှင့် Play Services Cache ကို ရှင်းလင်းမှာ သေချာပါသလား?",
        "confirm_reboot": "ချိတ်ဆက်ထားသော ဖုန်းကို ယခု Reboot ချမှာ သေချာပါသလား?",
        "adb_missing": "adb.exe မတွေ့ပါ! ADB သွင်းထားရန် သို့မဟုတ် ./bin/adb.exe ရှိရန် လိုအပ်ပါသည်။",
        "err_unauthorized": "ဖုန်းမျက်နှာပြင်ပေါ်တွင် 'Allow USB Debugging' ကို နှိပ်ပြီး 'ပြန်စစ်မည်' ကို နှိပ်ပါ။",
        "err_no_root": "Root မတွေ့ပါ။ KernelSU / Magisk / APatch ထဲတွင် 'Shell (com.android.shell)' ကို Root ခွင့်ပြုပေးပါ (သို့) Temp Root သုံးပါ။",
        "err_not_found": "GSF ID မတွေ့သေးပါ။ ဖုန်းကို Wi-Fi ချိတ်ပြီး Play Store ကို တစ်ချက်ဖွင့်ပြီးမှ ပြန်စမ်းကြည့်ပါ။",
        "guide_title": "အသုံးပြုနည်း အသေးစိတ် (Step-by-Step)",
        "guide_body": """[၁] ကြိုတင်ပြင်ဆင်ရန် (Prerequisites)
• USB Debugging ဖွင့်ပါ - Settings > About Phone > Build Number ကို ၇ ချက်နှိပ် > Developer Options > USB Debugging ဖွင့်ပါ။
• ဖုန်းကို USB ကြိုးထိုးပြီး ဖုန်းမျက်နှာပြင်ပေါ်က 'Allow USB debugging?' မှာ 'Allow' နှိပ်ပေးပါ။
• Root / Temp Root - KernelSU, Magisk သို့မဟုတ် APatch App ထဲက Superuser မှာ 'Shell' (com.android.shell) ကို Root ခွင့်ပြုပေးထားပါ။

[၂] အဆင့်ဆင့် အသုံးပြုနည်း (Step 1 → 5)
အဆင့် ၁ - 'ပြန်စစ်မည်' (Refresh) ကို နှိပ်ပြီး မိမိဖုန်းကို ရွေးပါ။ Root နေရာမှာ 'Root ရရှိသည်' ပြနေရပါမယ်။
အဆင့် ၂ - 'GSF ID ထုတ်မည်' ကို နှိပ်ပါ။ Android 8-14 (gsf) ရော Android 15-16+ (gms) ပါ အလိုအလျောက် ရှာထုတ်ပေးပါမယ်။
အဆင့် ၃ - 'ID ကူးမည်' ကို နှိပ်ပြီး 'Register စာမျက်နှာဖွင့်မည်' (google.com/android/uncertified/) ကို နှိပ်ပါ။
အဆင့် ၄ - Google Account ဝင်ပြီး ID ကို Paste ချပါ၊ 'I'm not a robot' အမှန်ခြစ်ပြီး Register နှိပ်ပါ။
အဆင့် ၅ - ၅ မိနစ်မှ ၁၅ မိနစ်ခန့် စောင့်ပြီး 'Play Store Cache ရှင်းမည်' နှင့် 'ဖုန်း Reboot ချမည်' ကို နှိပ်ပါ။

[၃] အဖြစ်များသော Error ဖြေရှင်းနည်း
• 'Unauthorized' ပြနေရင် - USB ကြိုးပြန်ဖြုတ်တပ်ပါ၊ Developer Options ထဲက Revoke USB debugging authorizations နှိပ်ပြီး Allow ပြန်ပေးပါ။
• 'No Root' ပြနေရင် - KernelSU/Magisk ထဲမှာ Shell ကို Root ပေးထား/မထား ပြန်စစ်ပါ။
• 'gservices.db မတွေ့ပါ' ပြနေရင် - ဖုန်းကို Wi-Fi ချိတ်ပြီး Play Store ကို တစ်ချက်ဖွင့်လိုက်မှ GSF Database ထွက်လာပါမယ်။""",
    },
}
