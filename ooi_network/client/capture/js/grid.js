// OOI Reconstructed Time — Observatory Snapshot Grid (CR LDD-Alpha7-002)
// Public, READ-ONLY view of one experiment's 1440 minute slots. Retargeted from
// the standalone app: identity is the platform string `experiment_id`, data comes
// from the dashboard proxy `/api/cycle/{experiment_id}/minutes`, and the
// destructive remove-image path is intentionally omitted (moderation is an [EXO]
// admin action, never exposed on the public surface).
class SnapshotGrid {
    constructor() {
        this.leftColumn = document.querySelector('#left-column .hour-grid');
        this.rightColumn = document.querySelector('#right-column .hour-grid');
        this.modal = document.getElementById('modal');
        this.expandedImage = document.getElementById('expanded-image');
        this.experimentIdSpan = document.getElementById('experiment-id');
        this.hourIndexSpan = document.getElementById('hour-index');
        this.minuteIndexSpan = document.getElementById('minute-index');
        this.timestampSpan = document.getElementById('timestamp');
        this.statusSpan = document.getElementById('status');
        this.closeModalBtn = document.querySelector('.close');

        this.experimentId = new URLSearchParams(window.location.search).get('experiment_id');

        this.bindEvents();
        this.loadSnapshots();
    }

    bindEvents() {
        if (this.closeModalBtn) {
            this.closeModalBtn.addEventListener('click', () => this.closeModal());
        }

        this.modal.addEventListener('click', (e) => {
            if (e.target === this.modal) {
                this.closeModal();
            }
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeModal();
            }
        });
    }

    async loadSnapshots() {
        if (!this.experimentId) {
            this.showError('No experiment specified.');
            return;
        }
        try {
            const minutesResponse = await fetch(
                `/api/cycle/${encodeURIComponent(this.experimentId)}/minutes`);
            if (!minutesResponse.ok) {
                throw new Error('Failed to fetch minutes');
            }

            const minutesData = await minutesResponse.json();
            this.renderGrid(minutesData.minutes || []);
        } catch (error) {
            console.error('Error loading snapshots:', error);
            this.showError('Failed to load snapshots');
        }
    }

    renderGrid(minutes) {
        this.leftColumn.innerHTML = '';
        this.rightColumn.innerHTML = '';

        const hours = {};
        for (let i = 0; i < 24; i++) {
            hours[i] = [];
        }

        minutes.forEach(minute => {
            const hour = Math.floor(minute.minute_index / 60);
            if (hour < 24) {
                hours[hour].push(minute);
            }
        });

        for (let hour = 0; hour < 12; hour++) {
            this.renderCollapsibleHourBlock(this.leftColumn, hour, hours[hour]);
        }

        for (let hour = 12; hour < 24; hour++) {
            this.renderCollapsibleHourBlock(this.rightColumn, hour, hours[hour]);
        }
    }

    renderCollapsibleHourBlock(container, hour, minutes) {
        // Create hour header with toggle
        const hourHeader = document.createElement('div');
        hourHeader.className = 'hour-header';
        hourHeader.innerHTML = `
            <h3>${hour.toString().padStart(2, '0')}:00 - ${hour.toString().padStart(2, '0')}:59</h3>
            <span class="toggle-icon">▼</span>
        `;

        // Create hour content container
        const hourContent = document.createElement('div');
        hourContent.className = 'hour-content expanded'; // Start expanded by default

        // Create 6 rows (each row represents 10 minutes)
        for (let rowIndex = 0; rowIndex < 6; rowIndex++) {
            const hourRow = document.createElement('div');
            hourRow.className = 'hour-row';

            const minuteGroup = document.createElement('div');
            minuteGroup.className = 'minute-group';

            for (let minIdx = 0; minIdx < 10; minIdx++) {
                const minuteIndex = hour * 60 + (rowIndex * 10) + minIdx;
                const minute = minutes.find(m => m.minute_index === minuteIndex);

                const cell = this.createCell(minute, minuteIndex);
                minuteGroup.appendChild(cell);
            }

            hourRow.appendChild(minuteGroup);
            hourContent.appendChild(hourRow);
        }

        // Add to container
        container.appendChild(hourHeader);
        container.appendChild(hourContent);

        // Add click event to toggle visibility
        hourHeader.addEventListener('click', () => {
            const isExpanded = hourContent.classList.contains('expanded');

            if (isExpanded) {
                hourContent.classList.remove('expanded');
                hourContent.classList.add('collapsed');
                hourHeader.querySelector('.toggle-icon').textContent = '▶';
            } else {
                hourContent.classList.remove('collapsed');
                hourContent.classList.add('expanded');
                hourHeader.querySelector('.toggle-icon').textContent = '▼';
            }
        });
    }

    createCell(minute, minuteIndex) {
        const cell = document.createElement('div');
        cell.className = 'snapshot-cell';

        if (minute && minute.state === 'filled') {
            cell.classList.add('filled');

            if (minute.image_url) {
                const img = document.createElement('img');
                img.src = minute.image_url;
                img.alt = `Minute ${minuteIndex}`;
                cell.appendChild(img);
            } else {
                cell.innerHTML = '<div class="placeholder">Filled</div>';
            }
        } else {
            cell.classList.add('empty');
            cell.innerHTML = '<div class="placeholder">Empty</div>';
        }

        cell.dataset.minuteIndex = minuteIndex;
        if (minute) {
            cell.dataset.state = minute.state;
            cell.dataset.imageUrl = minute.image_url || '';
            cell.dataset.timestamp = minute.timestamp || '';
        }

        cell.addEventListener('click', () => {
            this.expandCell(cell);
        });

        return cell;
    }

    expandCell(cell) {
        const minuteIndex = cell.dataset.minuteIndex;
        const state = cell.dataset.state || 'empty';
        const imageUrl = cell.dataset.imageUrl;
        const timestamp = cell.dataset.timestamp;

        if (imageUrl) {
            this.expandedImage.src = imageUrl;
            this.expandedImage.style.display = 'block';
        } else {
            this.expandedImage.style.display = 'none';
        }

        if (this.experimentIdSpan) this.experimentIdSpan.textContent = this.experimentId || 'N/A';
        this.hourIndexSpan.textContent = Math.floor(minuteIndex / 60).toString().padStart(2, '0');
        this.minuteIndexSpan.textContent = (minuteIndex % 60).toString().padStart(2, '0');
        this.timestampSpan.textContent = timestamp || 'N/A';
        this.statusSpan.textContent = state || 'N/A';

        this.modal.style.display = 'block';
    }

    closeModal() {
        this.modal.style.display = 'none';
    }

    showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.style.color = 'red';
        errorDiv.style.textAlign = 'center';
        errorDiv.style.padding = '20px';
        errorDiv.textContent = message;

        document.getElementById('grid-container').appendChild(errorDiv);
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new SnapshotGrid();
});
