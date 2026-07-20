// OOI Reconstructed Time — mobile capture (CR LDD-Alpha7-002)
// Retargeted from the standalone Flask app onto the Alpha 7 platform:
//   * identity is the platform's string `experiment_id` (was an integer cycle_id),
//   * /status and /submit are served by the public dashboard boundary, which
//     proxies to the localhost SoA (the [EXO] token never reaches the client).
class MobileCaptureApp {
    constructor() {
        this.cameraController = new CameraController();
        this.currentScreen = 'loading-screen';
        this.capturedImageBlob = null;
        this.experimentId = null;
        this.minuteIndex = null;

        this.extractParamsFromUrl().then(() => this.bindEvents());
    }

    /**
     * Extract experiment_id (and optional minute_index) from URL parameters,
     * falling back to the backend for the next free minute.
     */
    async extractParamsFromUrl() {
        const urlParams = new URLSearchParams(window.location.search);
        this.experimentId = urlParams.get('experiment_id') || null;
        this.minuteIndex = urlParams.has('minute_index')
            ? parseInt(urlParams.get('minute_index'))
            : null;

        if (!this.experimentId) {
            this.showError('No experiment specified. Please scan a valid experiment QR code.');
            return;
        }

        if (this.minuteIndex === null || Number.isNaN(this.minuteIndex)) {
            await this.fetchStatusFromBackend();
        }
    }

    /**
     * Fetch status from the backend to get the next free minute_index.
     */
    async fetchStatusFromBackend() {
        try {
            const response = await fetch(
                `/status?experiment_id=${encodeURIComponent(this.experimentId)}`);
            if (!response.ok) {
                throw new Error('Failed to fetch status from backend');
            }

            const data = await response.json();
            this.experimentId = data.experiment_id || this.experimentId;
            this.minuteIndex = data.minute_index;

            if (this.minuteIndex === null || this.minuteIndex === undefined) {
                this.showError('This experiment has no free minutes left — the day is complete.');
            }
        } catch (error) {
            console.error('Error fetching status:', error);
            this.showError('Could not connect to the backend. Please try again.');
        }
    }

    bindEvents() {
        document.getElementById('start-btn').addEventListener('click', () => {
            this.requestCameraAndShowPreview();
        });

        document.getElementById('capture-btn').addEventListener('click', () => {
            this.captureAndSubmit();
        });

        document.getElementById('retry-btn').addEventListener('click', () => {
            this.showScreen('loading-screen');
        });

        // Prevent any drag and drop or paste events that could allow gallery images
        document.addEventListener('dragover', (e) => {e.preventDefault();}, false);
        document.addEventListener('drop', (e) => {e.preventDefault();}, false);

        // Prevent context menu which might allow image insertion
        document.addEventListener('contextmenu', (e) => {
            if (this.currentScreen === 'camera-screen') {
                e.preventDefault();
            }
        });
    }

    showScreen(screenId) {
        document.querySelectorAll('.screen.active').forEach(screen => {
            screen.classList.remove('active');
        });

        document.getElementById(screenId).classList.add('active');
        this.currentScreen = screenId;
    }

    async requestCameraAndShowPreview() {
        try {
            if (!window.isSecureContext) {
                throw new Error('Camera access requires a secure context (HTTPS)');
            }

            this.showScreen('camera-screen');
            await this.cameraController.requestCameraAccess();
        } catch (error) {
            console.error('Camera error:', error);

            if (error.message.includes('Camera API not supported')) {
                this.showDeviceNotSupportedError();
            } else if (error.message.includes('permission denied')) {
                this.showPermissionDeniedError();
            } else if (error.message.includes('No suitable camera found')) {
                this.showNoCameraError();
            } else {
                this.showError(error.message);
            }
        }
    }

    showDeviceNotSupportedError() {
        document.getElementById('error-message').textContent =
            'Your device cannot capture real-time photos required for this experiment.';
        this.showScreen('error-screen');
    }

    showPermissionDeniedError() {
        document.getElementById('error-message').textContent =
            'Camera access was denied. Please allow camera permission to continue.';
        this.showScreen('error-screen');
    }

    showNoCameraError() {
        document.getElementById('error-message').textContent =
            'No suitable camera found on this device.';
        this.showScreen('error-screen');
    }

    async captureAndSubmit() {
        try {
            // Disable capture button to prevent double submission
            const captureBtn = document.getElementById('capture-btn');
            captureBtn.disabled = true;

            this.capturedImageBlob = await this.cameraController.captureImage();
            this.showScreen('upload-screen');

            const imageUrl = URL.createObjectURL(this.capturedImageBlob);
            document.getElementById('captured-image').src = imageUrl;

            await this.submitToBackend();
        } catch (error) {
            console.error('Capture error:', error);
            this.showError(error.message);
        } finally {
            const captureBtn = document.getElementById('capture-btn');
            captureBtn.disabled = false;
        }
    }

    async submitToBackend() {
        if (!this.capturedImageBlob) {
            throw new Error('No image captured');
        }

        const formData = new FormData();
        formData.append('image', this.capturedImageBlob, 'captured_image.jpg');
        formData.append('experiment_id', this.experimentId);
        formData.append('minute_index', this.minuteIndex);

        try {
            const response = await fetch('/submit', {
                method: 'POST',
                body: formData
            });

            const eid = encodeURIComponent(this.experimentId);
            if (response.status === 201) {
                const imageUrl = URL.createObjectURL(this.capturedImageBlob);
                document.getElementById('success-image').src = imageUrl;
                this.showScreen('success-screen');
                // Closed loop: hand the participant to the OaOooa completion screen.
                setTimeout(() => {
                    window.location.href =
                        `/o?experiment_id=${eid}&state=complete&minute=${this.minuteIndex}`;
                }, 1500);

            } else if (response.status === 409) {
                this.showScreen('already-filled-screen');
                setTimeout(() => {
                    window.location.href = `/o?experiment_id=${eid}&state=duplicate`;
                }, 1500);

            } else {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || errorData.detail || 'Submission failed');
            }

        } catch (error) {
            console.error('Submission error:', error);
            this.showError(error.message);
        }
    }

    showError(message) {
        document.getElementById('error-message').textContent = message;
        this.showScreen('error-screen');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new MobileCaptureApp();
});
