
from camera_roast import run_camera
from talk import speak


# ==========================================
# ROAST CALLBACK
# ==========================================

def handle_roast(roast):

    print("\n" + "=" * 40)
    print("DUSTBIN ROASTING")
    print("=" * 40)

    speak(roast)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("""
========================================
       AI ROASTING DUSTBIN
========================================

Camera  : Phone IP Camera
AI      : Gemini Vision
Speech  : gTTS
Servo   : ESP32 WiFi UDP

Press Q on camera window to quit.
""")

    run_camera(handle_roast)
