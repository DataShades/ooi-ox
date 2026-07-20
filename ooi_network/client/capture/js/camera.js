class CameraController {
    constructor() {
        this.videoElement = document.getElementById('video-preview');
        this.constraints = {
            video: {
                facingMode: 'environment',
                width: { ideal: 1280 },
                height: { ideal: 720 }
            },
            audio: false
        };
        this.stream = null;
        this.cameraActive = false;
    }

    async requestCameraAccess() {
        try {
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                throw new Error('Camera API not supported');
            }

            this.stream = await navigator.mediaDevices.getUserMedia(this.constraints);
            this.videoElement.srcObject = this.stream;
            this.cameraActive = true;

            return true;
        } catch (error) {
            console.error('Camera access error:', error);

            if (error.name === 'NotAllowedError') {
                throw new Error('Camera permission denied. Please allow camera access to use this feature.');
            } else if (error.name === 'NotFoundError' || error.name === 'OverconstrainedError') {
                throw new Error('No suitable camera found on this device.');
            } else if (error.name === 'NotReadableError') {
                throw new Error('Camera is being used by another application.');
            } else {
                throw new Error(`Camera access failed: ${error.message}`);
            }
        }
    }

    async stopCamera() {
        if (this.stream) {
            const tracks = this.stream.getTracks();
            tracks.forEach(track => track.stop());
            this.stream = null;
            this.cameraActive = false;
        }
    }

    captureFrame() {
        if (!this.cameraActive) {
            throw new Error('Camera is not active');
        }

        // Centre-crop to a square so the stored JPEG matches the square preview
        // (the preview uses object-fit:cover on a 1:1 frame — same centre crop).
        const vw = this.videoElement.videoWidth;
        const vh = this.videoElement.videoHeight;
        const side = Math.min(vw, vh);
        const sx = (vw - side) / 2;
        const sy = (vh - side) / 2;

        const canvas = document.createElement('canvas');
        canvas.width = side;
        canvas.height = side;

        const ctx = canvas.getContext('2d');
        ctx.drawImage(this.videoElement, sx, sy, side, side, 0, 0, side, side);

        return canvas;
    }

    canvasToBlob(canvas, quality = 0.8) {
        return new Promise((resolve) => {
            canvas.toBlob(resolve, 'image/jpeg', quality);
        });
    }

    async captureImage() {
        const canvas = this.captureFrame();
        const blob = await this.canvasToBlob(canvas);
        return blob;
    }
}
