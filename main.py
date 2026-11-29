
from camera_roast import run_camera
from talk import speak


def handle_roast(roast):

    print("\n" + "=" * 45)
    print("          DUSTBIN ROASTING")
    print("=" * 45)

    print("\nTRASH_TALKER:", roast)

    speak(roast)


if __name__ == "__main__":

    print("=" * 45)
    print("          TRASH_TALKER")
    print("=" * 45)

    print("Starting camera and roast system...")

    run_camera(handle_roast)
