let mediaRecorder;
let audioChunks = [];

const recordBtn = document.getElementById("recordBtn");
const stopBtn = document.getElementById("stopBtn");
const audioPlayback = document.getElementById("audioPlayback");

recordBtn.addEventListener("click", async () => {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            audio: true
        });

        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };

        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, {
                type: "audio/webm"
            });

            audioPlayback.src = URL.createObjectURL(audioBlob);

            stream.getTracks().forEach(track => track.stop());
        };

        mediaRecorder.start();

        recordBtn.disabled = true;
        stopBtn.disabled = false;

    } catch (error) {
        alert("Microphone access denied or unavailable.");
    }
});

stopBtn.addEventListener("click", () => {
    mediaRecorder.stop();

    recordBtn.disabled = false;
    stopBtn.disabled = true;
});