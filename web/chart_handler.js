// Chart.js configuration and data visualization
class ChartHandler {
    constructor() {
        this.chart = null;
        this.initializeChart();
        this.setupEventListeners();
    }

    initializeChart() {
        const ctx = document.getElementById('dataChart');
        if (!ctx) return;

        this.chart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Total Records', 'Processed', 'Errors', 'Pending'],
                datasets: [{
                    label: 'Processing Status',
                    data: [0, 0, 0, 0],
                    backgroundColor: [
                        'rgba(102, 126, 234, 0.8)',
                        'rgba(34, 197, 94, 0.8)',
                        'rgba(239, 68, 68, 0.8)',
                        'rgba(156, 163, 175, 0.8)'
                    ],
                    borderColor: [
                        'rgba(102, 126, 234, 1)',
                        'rgba(34, 197, 94, 1)',
                        'rgba(239, 68, 68, 1)',
                        'rgba(156, 163, 175, 1)'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    },
                    title: {
                        display: true,
                        text: 'SMS XML Processing Statistics'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                }
            }
        });
    }

    setupEventListeners() {
        const uploadBtn = document.getElementById('uploadBtn');
        const fileInput = document.getElementById('xmlFileInput');

        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => this.handleFileUpload());
        }

        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileSelection(e));
        }
    }

    handleFileSelection(event) {
        const files = event.target.files;
        console.log(`Selected ${files.length} file(s)`);
        
        // Update UI to show selected files
        if (files.length > 0) {
            const uploadBtn = document.getElementById('uploadBtn');
            if (uploadBtn) {
                uploadBtn.textContent = `Upload ${files.length} File(s)`;
                uploadBtn.disabled = false;
            }
        }
    }

    async handleFileUpload() {
        const fileInput = document.getElementById('xmlFileInput');
        const files = fileInput.files;

        if (files.length === 0) {
            alert('Please select at least one XML file');
            return;
        }

        const uploadBtn = document.getElementById('uploadBtn');
        if (uploadBtn) {
            uploadBtn.textContent = 'Uploading...';
            uploadBtn.disabled = true;
        }

        try {
            const formData = new FormData();
            for (let file of files) {
                formData.append('files', file);
            }

            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const result = await response.json();
                this.updateStatistics(result);
                alert('Files uploaded successfully!');
            } else {
                throw new Error('Upload failed');
            }
        } catch (error) {
            console.error('Upload error:', error);
            alert('Upload failed. Please try again.');
        } finally {
            if (uploadBtn) {
                uploadBtn.textContent = 'Upload Files';
                uploadBtn.disabled = false;
            }
            fileInput.value = '';
        }
    }

    updateStatistics(data) {
        // Update stat cards
        const totalRecords = document.getElementById('totalRecords');
        const processedRecords = document.getElementById('processedRecords');
        const errorRecords = document.getElementById('errorRecords');

        if (totalRecords) totalRecords.textContent = data.total || 0;
        if (processedRecords) processedRecords.textContent = data.processed || 0;
        if (errorRecords) errorRecords.textContent = data.errors || 0;

        // Update chart
        if (this.chart) {
            this.chart.data.datasets[0].data = [
                data.total || 0,
                data.processed || 0,
                data.errors || 0,
                (data.total || 0) - (data.processed || 0) - (data.errors || 0)
            ];
            this.chart.update();
        }
    }

    // Method to load data from API
    async loadData() {
        try {
            const response = await fetch('/api/stats');
            if (response.ok) {
                const data = await response.json();
                this.updateStatistics(data);
            }
        } catch (error) {
            console.error('Failed to load data:', error);
        }
    }
}

// Initialize the chart handler when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChartHandler();
});

// Load initial data
window.addEventListener('load', () => {
    const chartHandler = new ChartHandler();
    chartHandler.loadData();
});
