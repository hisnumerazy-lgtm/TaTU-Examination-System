// TaTU Online Examination System - Main JS

document.addEventListener('DOMContentLoaded', function () {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
});

// Exam timer functionality (used in take_exam.html)
function startExamTimer(durationMinutes, submitCallback) {
    let totalSeconds = durationMinutes * 60;
    const timerEl = document.getElementById('exam-timer');
    
    if (!timerEl) return;

    const interval = setInterval(() => {
        const minutes = Math.floor(totalSeconds / 60);
        const seconds = totalSeconds % 60;
        
        timerEl.innerHTML = `<i class="bi bi-clock"></i> Time Remaining: 
            <span class="${totalSeconds < 300 ? 'text-danger' : ''}">${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}</span>`;
        
        if (totalSeconds <= 0) {
            clearInterval(interval);
            timerEl.innerHTML = '<i class="bi bi-exclamation-triangle"></i> Time is up! Submitting...';
            if (typeof submitCallback === 'function') {
                submitCallback();
            }
        }
        totalSeconds--;
    }, 1000);

    return interval;
}
