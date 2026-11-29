
from flask import Flask, Response, render_template_string, request
from queue import Queue, Empty

app = Flask(__name__)

audio_queue = Queue(maxsize=5)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <title>TRASH_TALKER</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            background: #101010;
            color: white;
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 50px 20px;
        }

        h1 {
            font-size: 34px;
            letter-spacing: 2px;
        }

        button {
            padding: 17px 28px;
            border: none;
            border-radius: 12px;
            background: #ff5722;
            color: white;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
        }

        #status {
            margin-top: 28px;
            color: #aaa;
        }

        .indicator {
            margin: 35px auto;
            width: 90px;
            height: 90px;
            border-radius: 50%;
            background: #292929;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 38px;
        }

        .speaking {
            background: #ff5722;
            box-shadow: 0 0 30px #ff572288;
        }
    </style>
</head>

<body>

    <h1>TRASH_TALKER</h1>
    <p>Wireless Dustbin Speaker</p>

    <div id="indicator" class="indicator">🔊</div>

    <button id="enable">ENABLE AUDIO</button>

    <p id="status">Waiting for audio connection...</p>

    <script>
        const enableButton = document.getElementById("enable");
        const statusText = document.getElementById("status");
        const indicator = document.getElementById("indicator");

        let audioContext = null;
        let enabled = false;

        enableButton.addEventListener("click", async () => {

            try {
                const AudioContextClass =
                    window.AudioContext || window.webkitAudioContext;

                audioContext = new AudioContextClass();

                await audioContext.resume();

                enabled = true;

                enableButton.style.display = "none";

                statusText.textContent =
                    "Connected. Waiting for Trash_Talker...";

                listenForAudio();

            } catch (error) {

                statusText.textContent =
                    "Audio could not be enabled. Try again.";

                console.error(error);
            }
        });


        async function listenForAudio() {

            while (enabled) {

                try {

                    const response = await fetch("/next", {
                        cache: "no-store"
                    });

                    if (response.status === 204) {
                        continue;
                    }

                    if (!response.ok) {
                        throw new Error("Audio server error");
                    }

                    const audioData = await response.arrayBuffer();

                    const audioBuffer =
                        await audioContext.decodeAudioData(audioData);

                    const source = audioContext.createBufferSource();

                    source.buffer = audioBuffer;
                    source.connect(audioContext.destination);

                    indicator.classList.add("speaking");

                    statusText.textContent =
                        "TRASH_TALKER IS SPEAKING";

                    await new Promise(resolve => {

                        source.onended = resolve;

                        source.start(0);

                    });

                    indicator.classList.remove("speaking");

                    statusText.textContent =
                        "Connected. Waiting for next roast...";

                } catch (error) {

                    indicator.classList.remove("speaking");

                    statusText.textContent =
                        "Connection lost. Reconnecting...";

                    console.error(error);

                    await new Promise(resolve =>
                        setTimeout(resolve, 1500)
                    );
                }
            }
        }
    </script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/push", methods=["POST"])
def receive_audio():

    audio_data = request.get_data()

    if not audio_data:
        return {"error": "No audio received"}, 400

    if audio_queue.full():

        try:
            audio_queue.get_nowait()
        except Empty:
            pass

    audio_queue.put(audio_data)

    print("Audio received from PC and queued for Android.")

    return {"status": "received"}


@app.route("/next")
def next_audio():

    try:

        audio_data = audio_queue.get(timeout=20)

        return Response(
            audio_data,
            mimetype="audio/wav",
            headers={
                "Cache-Control": "no-store"
            }
        )

    except Empty:

        return "", 204


if __name__ == "__main__":

    print("=" * 45)
    print("       TRASH_TALKER PHONE SERVER")
    print("=" * 45)

    print("Website port: 5000")
    print("Open http://YOUR_PC_IP:5000 on Android")
    print("Waiting for phone connection...")

    app.run(
        host="0.0.0.0",
        port=5000,
        threaded=True,
        debug=False
    )
