// AI Course Scheduling System - Frontend JavaScript

class ScheduleApp {
    constructor() {
        this.currentSchedule = null;
        this.systemData = null;
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        // Setup button
        document.getElementById('setupBtn').addEventListener('click', () => this.setupData());
        
        // Generate button
        document.getElementById('generateBtn').addEventListener('click', () => this.generateSchedule());
        
        // Analysis buttons
        document.getElementById('analyzeBtn').addEventListener('click', () => this.analyzeQuality());
        document.getElementById('validateBtn').addEventListener('click', () => this.validateSchedule());
        
        // Export and view buttons
        document.getElementById('exportBtn').addEventListener('click', () => this.exportSchedule());
        document.getElementById('viewDataBtn').addEventListener('click', () => this.viewDataOverview());
    }

    showLoading(elementId) {
        const loadingElement = document.querySelector(`#${elementId}`).parentElement.querySelector('.loading');
        if (loadingElement) {
            loadingElement.style.display = 'inline-block';
        }
    }

    hideLoading(elementId) {
        const loadingElement = document.querySelector(`#${elementId}`).parentElement.querySelector('.loading');
        if (loadingElement) {
            loadingElement.style.display = 'none';
        }
    }

    showAlert(message, type = 'info') {
        const alert = document.getElementById('statusAlert');
        alert.className = `alert alert-${type}`;
        alert.innerHTML = message;
        alert.style.display = 'block';
        
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    }

    async setupData() {
        this.showLoading('setupBtn');
        
        try {
            const response = await fetch('/api/setup_data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.systemData = result.data;
                this.updateDataCounts();
                this.enableButtons();
                this.showAlert('System initialized successfully!', 'success');
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        } finally {
            this.hideLoading('setupBtn');
        }
    }

    updateDataCounts() {
        if (this.systemData) {
            document.getElementById('courseCount').textContent = this.systemData.courses;
            document.getElementById('labCount').textContent = this.systemData.laboratories;
            document.getElementById('lecturerCount').textContent = this.systemData.lecturers;
            document.getElementById('timeSlotCount').textContent = this.systemData.time_slots;
        }
    }

    enableButtons() {
        document.getElementById('generateBtn').disabled = false;
        document.getElementById('analyzeBtn').disabled = false;
        document.getElementById('validateBtn').disabled = false;
        document.getElementById('exportBtn').disabled = false;
        document.getElementById('viewDataBtn').disabled = false;
    }

    async generateSchedule() {
        this.showLoading('generateBtn');
        
        try {
            const maxSolutions = document.getElementById('maxSolutions').value;
            
            const response = await fetch('/api/generate_schedule', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ max_solutions: parseInt(maxSolutions) })
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.currentSchedule = result.schedule;
                this.displaySchedule(result.schedule);
                this.displayQualityScores(result.schedule);
                this.showAlert(`Schedule generated! Found ${result.schedule.total_schedules_found} valid solutions.`, 'success');
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        } finally {
            this.hideLoading('generateBtn');
        }
    }

    displaySchedule(schedule) {
        const grid = document.getElementById('scheduleGrid');
        grid.innerHTML = '';
        
        // Create time slots for the grid (8 AM - 7 PM)
        const timeSlots = [
            '08:00-10:00', '10:00-12:00', '13:00-15:00', '15:00-17:00', '17:00-19:00'
        ];
        
        const days = ['Time', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
        
        // Create header row
        days.forEach((day, index) => {
            const cell = document.createElement('div');
            cell.className = index === 0 ? 'time-header' : 'schedule-header';
            cell.textContent = day;
            grid.appendChild(cell);
        });
        
        // Create schedule rows
        timeSlots.forEach((timeSlot, timeIndex) => {
            // Time header
            const timeCell = document.createElement('div');
            timeCell.className = 'time-header';
            timeCell.textContent = timeSlot;
            grid.appendChild(timeCell);
            
            // Day cells
            days.slice(1).forEach(day => {
                const dayCell = document.createElement('div');
                dayCell.className = 'schedule-cell';
                
                // Find classes for this day and time
                const classes = schedule.scheduled_classes.filter(cls => 
                    cls.day === day && cls.start_time === timeSlot.split('-')[0]
                );
                
                classes.forEach(cls => {
                    const classBlock = document.createElement('div');
                    classBlock.className = 'class-block';
                    classBlock.innerHTML = `
                        <strong>${cls.course_name}</strong><br>
                        <small>${cls.lecturer}</small><br>
                        <small>${cls.laboratory}</small>
                    `;
                    classBlock.title = `${cls.course_name} - ${cls.lecturer} - ${cls.laboratory}`;
                    dayCell.appendChild(classBlock);
                });
                
                grid.appendChild(dayCell);
            });
        });
        
        document.getElementById('scheduleDisplay').style.display = 'block';
    }

    displayQualityScores(schedule) {
        const metrics = document.getElementById('qualityMetrics');
        metrics.innerHTML = '';
        
        // Overall score
        const overallScore = document.createElement('div');
        overallScore.className = 'quality-metric';
        overallScore.innerHTML = `
            <span>Overall Quality Score</span>
            <div>
                <strong>${(schedule.quality_score * 100).toFixed(1)}%</strong>
            </div>
        `;
        metrics.appendChild(overallScore);
        
        // Individual scores
        if (schedule.individual_scores) {
            Object.entries(schedule.individual_scores).forEach(([metric, score]) => {
                const metricDiv = document.createElement('div');
                metricDiv.className = 'quality-metric';
                
                const formattedMetric = metric.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
                
                metricDiv.innerHTML = `
                    <span>${formattedMetric}</span>
                    <div style="flex: 1; margin: 0 10px;">
                        <div class="progress">
                            <div class="progress-bar bg-info" style="width: ${score * 100}%"></div>
                        </div>
                    </div>
                    <span>${(score * 100).toFixed(1)}%</span>
                `;
                metrics.appendChild(metricDiv);
            });
        }
    }

    async analyzeQuality() {
        this.showLoading('analyzeBtn');
        
        try {
            const response = await fetch('/api/analyze_quality', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.displayDetailedQualityAnalysis(result.analysis);
                this.showAlert('Quality analysis completed!', 'success');
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        } finally {
            this.hideLoading('analyzeBtn');
        }
    }

    displayDetailedQualityAnalysis(analysis) {
        const metrics = document.getElementById('qualityMetrics');
        
        // Add detailed analysis section
        const detailsDiv = document.createElement('div');
        detailsDiv.className = 'mt-3 p-3 bg-light rounded';
        detailsDiv.innerHTML = `
            <h6>Detailed Analysis</h6>
            <div class="row">
                <div class="col-md-6">
                    <small class="text-muted">
                        <strong>Lecturer Preference:</strong> How well the schedule matches lecturer preferred times<br>
                        <strong>Balanced Usage:</strong> Even distribution across laboratories<br>
                        <strong>Avoid Late Slots:</strong> Minimization of late afternoon/evening classes
                    </small>
                </div>
                <div class="col-md-6">
                    <small class="text-muted">
                        <strong>Practical Priority:</strong> Appropriate scheduling for practical courses<br>
                        <strong>Compactness:</strong> Minimization of idle time between sessions
                    </small>
                </div>
            </div>
        `;
        
        // Remove existing details if present
        const existingDetails = metrics.querySelector('.mt-3');
        if (existingDetails) {
            existingDetails.remove();
        }
        
        metrics.appendChild(detailsDiv);
    }

    async validateSchedule() {
        this.showLoading('validateBtn');
        
        try {
            const response = await fetch('/api/validate_schedule', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.displayValidationResults(result);
                this.showAlert('Constraint validation completed!', 'success');
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        } finally {
            this.hideLoading('validateBtn');
        }
    }

    displayValidationResults(result) {
        const validationDiv = document.getElementById('validationResults');
        
        if (result.is_valid) {
            validationDiv.innerHTML = `
                <div class="alert alert-success">
                    <i class="fas fa-check-circle me-2"></i>
                    <strong>All hard constraints satisfied!</strong><br>
                    <small>The schedule is valid and ready for implementation.</small>
                </div>
            `;
        } else {
            validationDiv.innerHTML = `
                <div class="alert alert-warning">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    <strong>Constraint violations found:</strong>
                    <ul class="mb-0 mt-2">
                        ${result.violations.map(v => `<li>${v}</li>`).join('')}
                    </ul>
                </div>
            `;
        }
    }

    async exportSchedule() {
        this.showLoading('exportBtn');
        
        try {
            const response = await fetch('/api/export_schedule', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showAlert(`Schedule exported to ${result.filename}`, 'success');
                
                // Trigger download
                const link = document.createElement('a');
                link.href = `/download/${result.filename}`;
                link.download = result.filename;
                link.click();
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        } finally {
            this.hideLoading('exportBtn');
        }
    }

    async viewDataOverview() {
        try {
            const response = await fetch('/api/get_data_overview');
            const result = await response.json();
            
            if (result.status === 'success') {
                this.displayDataOverview(result.overview);
                
                // Show modal
                const modal = new bootstrap.Modal(document.getElementById('dataModal'));
                modal.show();
            } else {
                this.showAlert(`Error: ${result.message}`, 'danger');
            }
        } catch (error) {
            this.showAlert(`Network error: ${error.message}`, 'danger');
        }
    }

    displayDataOverview(overview) {
        const overviewDiv = document.getElementById('dataOverview');
        
        overviewDiv.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h6>Courses</h6>
                    <div style="max-height: 200px; overflow-y: auto;">
                        ${overview.courses.map(course => `
                            <div class="border-bottom p-2">
                                <strong>${course.name}</strong><br>
                                <small class="text-muted">
                                    ${course.type} • ${course.credit_hours} credits • ${course.lecturer}
                                </small>
                            </div>
                        `).join('')}
                    </div>
                </div>
                <div class="col-md-6">
                    <h6>Laboratories</h6>
                    <div style="max-height: 200px; overflow-y: auto;">
                        ${overview.laboratories.map(lab => `
                            <div class="border-bottom p-2">
                                <strong>${lab.name}</strong><br>
                                <small class="text-muted">
                                    Capacity: ${lab.capacity} • Type: ${lab.type}
                                </small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
            <div class="row mt-3">
                <div class="col-md-6">
                    <h6>Lecturers</h6>
                    <div style="max-height: 200px; overflow-y: auto;">
                        ${overview.lecturers.map(lecturer => `
                            <div class="border-bottom p-2">
                                <strong>${lecturer.name}</strong><br>
                                <small class="text-muted">${lecturer.department}</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
                <div class="col-md-6">
                    <h6>Time Slots</h6>
                    <div style="max-height: 200px; overflow-y: auto;">
                        ${overview.time_slots.map(slot => `
                            <div class="border-bottom p-2">
                                <strong>${slot.day}</strong><br>
                                <small class="text-muted">${slot.start} - ${slot.end}</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        `;
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ScheduleApp();
});
