
from camera_roast import run_camera
from talk import speak


def handle_roast(roast):

    print("\n" + "=" * 40)
    print("DUSTBIN ROASTING")
    print("=" * 40)

    print("DUSTBIN:", roast)

    speak(roast)


if __name__ == "__main__":

    print("====================================")
    print("       TRASH_TALKER STARTING")
    print("====================================")

    run_camera(handle_roast)
