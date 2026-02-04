/**
 * CV Generator Pro - Main JavaScript
 * Handles form navigation, data collection, and API communication
 */

// Global State
let currentStep = 1;
const totalSteps = 5;
const skills = [];
let selectedTemplate = 1;
let userPhoto = null;

// API Configuration
const API_URL = 'http://localhost:8000';

// ========================================
// Navigation Functions
// ========================================

function scrollToForm() {
    document.getElementById('cv-form').scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

function showPreview() {
    // TODO: Implement preview modal
    alert('CV namunasi tez orada qo\'shiladi!');
}

// ========================================
// Template Selection
// ========================================

function selectTemplate(templateId) {
    selectedTemplate = templateId;

    // Update UI
    document.querySelectorAll('.template-card').forEach(card => {
        card.classList.remove('selected');
    });

    const selectedCard = document.querySelector(`.template-card[data-template="${templateId}"]`);
    if (selectedCard) {
        selectedCard.classList.add('selected');
    }

    showNotification(`Shablon ${templateId} tanlandi`, 'success');
}

// ========================================
// Photo Upload
// ========================================

function handlePhotoUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    // Validate file type
    if (!file.type.startsWith('image/')) {
        showNotification('Faqat rasm fayllari yuklanishi mumkin', 'error');
        return;
    }

    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
        showNotification('Rasm hajmi 5MB dan oshmasligi kerak', 'error');
        return;
    }

    const reader = new FileReader();
    reader.onload = function (e) {
        userPhoto = e.target.result;

        // Update preview
        const preview = document.getElementById('photoPreview');
        preview.innerHTML = `<img src="${userPhoto}" alt="User Photo">`;
        preview.classList.add('has-image');

        showNotification('Rasm muvaffaqiyatli yuklandi', 'success');
    };
    reader.readAsDataURL(file);
}

// ========================================
// Form Step Navigation
// ========================================

function nextStep() {
    if (currentStep < totalSteps) {
        // Validate current step before proceeding
        if (!validateStep(currentStep)) {
            return;
        }

        updateStep(currentStep, currentStep + 1);
        currentStep++;
    }
}

function prevStep() {
    if (currentStep > 1) {
        updateStep(currentStep, currentStep - 1);
        currentStep--;
    }
}

function goToStep(step) {
    if (step >= 1 && step <= totalSteps && step !== currentStep) {
        updateStep(currentStep, step);
        currentStep = step;
    }
}

function updateStep(from, to) {
    // Update form steps
    const fromStep = document.querySelector(`.form-step[data-step="${from}"]`);
    const toStep = document.querySelector(`.form-step[data-step="${to}"]`);

    if (fromStep) fromStep.classList.remove('active');
    if (toStep) toStep.classList.add('active');

    // Update progress indicators
    const progressSteps = document.querySelectorAll('.progress-step');
    progressSteps.forEach((step, index) => {
        const stepNum = index + 1;
        step.classList.remove('active', 'completed');

        if (stepNum < to) {
            step.classList.add('completed');
        } else if (stepNum === to) {
            step.classList.add('active');
        }
    });

    // Update progress lines
    const progressLines = document.querySelectorAll('.progress-line');
    progressLines.forEach((line, index) => {
        if (index < to - 1) {
            line.style.setProperty('--progress', '100%');
            const progressStep = document.querySelectorAll('.progress-step')[index];
            if (progressStep) progressStep.classList.add('completed');
        }
    });

    // Scroll to top of form
    document.querySelector('.form-container').scrollIntoView({
        behavior: 'smooth',
        block: 'start'
    });
}

function validateStep(step) {
    const stepElement = document.querySelector(`.form-step[data-step="${step}"]`);
    const requiredInputs = stepElement.querySelectorAll('input[required], textarea[required]');
    let isValid = true;

    requiredInputs.forEach(input => {
        if (!input.value.trim()) {
            isValid = false;
            input.style.borderColor = '#EF4444';
            input.addEventListener('input', function () {
                this.style.borderColor = '';
            }, { once: true });
        }
    });

    if (!isValid) {
        showNotification('Iltimos, barcha majburiy maydonlarni to\'ldiring', 'error');
    }

    return isValid;
}

// ========================================
// Education Section
// ========================================

let educationCount = 1;

function addEducation() {
    educationCount++;
    const container = document.getElementById('educationContainer');

    const newItem = document.createElement('div');
    newItem.className = 'education-item';
    newItem.innerHTML = `
        <div class="item-header">
            <span class="item-number">${educationCount}</span>
            <button type="button" class="btn-remove" onclick="removeEducation(this)">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <path d="M6 6L14 14M14 6L6 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
            </button>
        </div>
        <div class="form-grid">
            <div class="form-group">
                <label>O'quv Yurt Nomi</label>
                <input type="text" name="eduSchool[]" placeholder="Toshkent Axborot Texnologiyalari Universiteti">
            </div>
            <div class="form-group">
                <label>Daraja / Yo'nalish</label>
                <input type="text" name="eduDegree[]" placeholder="Bakalavr, Kompyuter Fanlari">
            </div>
            <div class="form-group">
                <label>Boshlanish Sanasi</label>
                <input type="month" name="eduStart[]">
            </div>
            <div class="form-group">
                <label>Tugash Sanasi</label>
                <input type="month" name="eduEnd[]">
            </div>
        </div>
    `;

    container.appendChild(newItem);
    updateRemoveButtons('education');

    // Animation
    newItem.style.opacity = '0';
    newItem.style.transform = 'translateY(-20px)';
    setTimeout(() => {
        newItem.style.transition = 'all 0.3s ease';
        newItem.style.opacity = '1';
        newItem.style.transform = 'translateY(0)';
    }, 10);
}

function removeEducation(button) {
    const item = button.closest('.education-item');
    item.style.transition = 'all 0.3s ease';
    item.style.opacity = '0';
    item.style.transform = 'translateX(-20px)';

    setTimeout(() => {
        item.remove();
        educationCount--;
        updateEducationNumbers();
        updateRemoveButtons('education');
    }, 300);
}

function updateEducationNumbers() {
    const items = document.querySelectorAll('.education-item');
    items.forEach((item, index) => {
        const number = item.querySelector('.item-number');
        if (number) number.textContent = index + 1;
    });
}

// ========================================
// Experience Section
// ========================================

let experienceCount = 1;

function addExperience() {
    experienceCount++;
    const container = document.getElementById('experienceContainer');

    const newItem = document.createElement('div');
    newItem.className = 'experience-item';
    newItem.innerHTML = `
        <div class="item-header">
            <span class="item-number">${experienceCount}</span>
            <button type="button" class="btn-remove" onclick="removeExperience(this)">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <path d="M6 6L14 14M14 6L6 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
            </button>
        </div>
        <div class="form-grid">
            <div class="form-group">
                <label>Kompaniya Nomi</label>
                <input type="text" name="expCompany[]" placeholder="Tech Solutions LLC">
            </div>
            <div class="form-group">
                <label>Lavozim</label>
                <input type="text" name="expPosition[]" placeholder="Senior Developer">
            </div>
            <div class="form-group">
                <label>Boshlanish Sanasi</label>
                <input type="month" name="expStart[]">
            </div>
            <div class="form-group">
                <label>Tugash Sanasi</label>
                <input type="month" name="expEnd[]">
                <label class="checkbox-label">
                    <input type="checkbox" name="expCurrent[]" onchange="toggleCurrentJob(this)">
                    <span>Hozir shu yerda ishlayapman</span>
                </label>
            </div>
            <div class="form-group full-width">
                <label>Vazifalar va Yutuqlar</label>
                <textarea name="expDescription[]" rows="4" placeholder="Asosiy vazifalaringiz va erishgan natijalaringizni yozing..."></textarea>
            </div>
        </div>
    `;

    container.appendChild(newItem);
    updateRemoveButtons('experience');

    // Animation
    newItem.style.opacity = '0';
    newItem.style.transform = 'translateY(-20px)';
    setTimeout(() => {
        newItem.style.transition = 'all 0.3s ease';
        newItem.style.opacity = '1';
        newItem.style.transform = 'translateY(0)';
    }, 10);
}

function removeExperience(button) {
    const item = button.closest('.experience-item');
    item.style.transition = 'all 0.3s ease';
    item.style.opacity = '0';
    item.style.transform = 'translateX(-20px)';

    setTimeout(() => {
        item.remove();
        experienceCount--;
        updateExperienceNumbers();
        updateRemoveButtons('experience');
    }, 300);
}

function updateExperienceNumbers() {
    const items = document.querySelectorAll('.experience-item');
    items.forEach((item, index) => {
        const number = item.querySelector('.item-number');
        if (number) number.textContent = index + 1;
    });
}

function toggleCurrentJob(checkbox) {
    const endDateInput = checkbox.closest('.form-group').querySelector('input[type="month"]');
    if (checkbox.checked) {
        endDateInput.disabled = true;
        endDateInput.value = '';
        endDateInput.style.opacity = '0.5';
    } else {
        endDateInput.disabled = false;
        endDateInput.style.opacity = '1';
    }
}

// ========================================
// Update Remove Buttons Visibility
// ========================================

function updateRemoveButtons(type) {
    const selector = type === 'education' ? '.education-item' : '.experience-item';
    const items = document.querySelectorAll(selector);

    items.forEach((item, index) => {
        const removeBtn = item.querySelector('.btn-remove');
        if (removeBtn) {
            removeBtn.style.display = items.length > 1 ? 'flex' : 'none';
        }
    });
}

// ========================================
// Skills Section
// ========================================

function handleSkillInput(event) {
    if (event.key === 'Enter') {
        event.preventDefault();
        addSkill();
    }
}

function addSkill() {
    const input = document.getElementById('skillInput');
    const skill = input.value.trim();

    if (skill && !skills.includes(skill)) {
        skills.push(skill);
        renderSkills();
        input.value = '';
    } else if (skills.includes(skill)) {
        showNotification('Bu ko\'nikma allaqachon qo\'shilgan', 'warning');
    }

    input.focus();
}

function removeSkill(skill) {
    const index = skills.indexOf(skill);
    if (index > -1) {
        skills.splice(index, 1);
        renderSkills();
    }
}

function renderSkills() {
    const container = document.getElementById('skillsContainer');
    container.innerHTML = skills.map(skill => `
        <div class="skill-tag">
            ${skill}
            <button type="button" onclick="removeSkill('${skill}')">×</button>
        </div>
    `).join('');
}

// ========================================
// Languages Section
// ========================================

function addLanguage() {
    const container = document.getElementById('languagesContainer');

    const newItem = document.createElement('div');
    newItem.className = 'language-item';
    newItem.innerHTML = `
        <input type="text" name="language[]" placeholder="Til nomi">
        <select name="languageLevel[]">
            <option value="">Daraja tanlang</option>
            <option value="native">Ona tili</option>
            <option value="fluent">Ravon</option>
            <option value="intermediate">O'rta</option>
            <option value="basic">Boshlang'ich</option>
        </select>
        <button type="button" class="btn-remove-lang" onclick="removeLanguage(this)">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <path d="M4 4L12 12M12 4L4 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
        </button>
    `;

    container.appendChild(newItem);

    // Animation
    newItem.style.opacity = '0';
    setTimeout(() => {
        newItem.style.transition = 'opacity 0.3s ease';
        newItem.style.opacity = '1';
    }, 10);
}

function removeLanguage(button) {
    const item = button.closest('.language-item');
    const container = document.getElementById('languagesContainer');

    if (container.children.length > 1) {
        item.style.transition = 'all 0.3s ease';
        item.style.opacity = '0';
        setTimeout(() => item.remove(), 300);
    } else {
        showNotification('Kamida bitta til bo\'lishi kerak', 'warning');
    }
}

// ========================================
// Form Submission
// ========================================

document.getElementById('cvForm').addEventListener('submit', async function (e) {
    e.preventDefault();

    // Validate final step
    if (!validateStep(currentStep)) {
        return;
    }

    // Collect all form data
    const formData = collectFormData();

    // Show loading
    showLoading(true);

    try {
        // Send to backend API
        const response = await fetch(`${API_URL}/generate-cv`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });

        if (!response.ok) {
            throw new Error('CV yaratishda xatolik yuz berdi');
        }

        // Download PDF
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${formData.fullName.replace(/\s+/g, '_')}_CV.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);

        showNotification('CV muvaffaqiyatli yaratildi!', 'success');

    } catch (error) {
        console.error('Error:', error);
        showNotification(error.message || 'Xatolik yuz berdi. Iltimos, qayta urinib ko\'ring.', 'error');
    } finally {
        showLoading(false);
    }
});

function collectFormData() {
    const form = document.getElementById('cvForm');

    // Personal Info
    const data = {
        templateId: selectedTemplate,
        photo: userPhoto,
        fullName: form.querySelector('#fullName').value,
        jobTitle: form.querySelector('#jobTitle').value,
        email: form.querySelector('#email').value,
        phone: form.querySelector('#phone').value,
        location: form.querySelector('#location').value,
        linkedin: form.querySelector('#linkedin').value,
        summary: form.querySelector('#summary').value,
        education: [],
        experience: [],
        skills: [...skills],
        languages: []
    };

    // Education
    const eduSchools = form.querySelectorAll('input[name="eduSchool[]"]');
    const eduDegrees = form.querySelectorAll('input[name="eduDegree[]"]');
    const eduStarts = form.querySelectorAll('input[name="eduStart[]"]');
    const eduEnds = form.querySelectorAll('input[name="eduEnd[]"]');

    eduSchools.forEach((school, index) => {
        if (school.value.trim()) {
            data.education.push({
                school: school.value,
                degree: eduDegrees[index]?.value || '',
                startDate: formatDate(eduStarts[index]?.value),
                endDate: formatDate(eduEnds[index]?.value)
            });
        }
    });

    // Experience
    const expCompanies = form.querySelectorAll('input[name="expCompany[]"]');
    const expPositions = form.querySelectorAll('input[name="expPosition[]"]');
    const expStarts = form.querySelectorAll('input[name="expStart[]"]');
    const expEnds = form.querySelectorAll('input[name="expEnd[]"]');
    const expCurrents = form.querySelectorAll('input[name="expCurrent[]"]');
    const expDescriptions = form.querySelectorAll('textarea[name="expDescription[]"]');

    expCompanies.forEach((company, index) => {
        if (company.value.trim()) {
            data.experience.push({
                company: company.value,
                position: expPositions[index]?.value || '',
                startDate: formatDate(expStarts[index]?.value),
                endDate: expCurrents[index]?.checked ? 'Hozirgi' : formatDate(expEnds[index]?.value),
                description: expDescriptions[index]?.value || ''
            });
        }
    });

    // Languages
    const languages = form.querySelectorAll('input[name="language[]"]');
    const languageLevels = form.querySelectorAll('select[name="languageLevel[]"]');

    languages.forEach((lang, index) => {
        if (lang.value.trim()) {
            data.languages.push({
                name: lang.value,
                level: languageLevels[index]?.value || ''
            });
        }
    });

    return data;
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    const months = [
        'Yanvar', 'Fevral', 'Mart', 'Aprel', 'May', 'Iyun',
        'Iyul', 'Avgust', 'Sentabr', 'Oktabr', 'Noyabr', 'Dekabr'
    ];
    return `${months[date.getMonth()]} ${date.getFullYear()}`;
}

// ========================================
// Loading State
// ========================================

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (show) {
        overlay.classList.add('active');
    } else {
        overlay.classList.remove('active');
    }
}

// ========================================
// Notifications
// ========================================

function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existing = document.querySelector('.notification');
    if (existing) existing.remove();

    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-icon">${getNotificationIcon(type)}</span>
            <span class="notification-message">${message}</span>
        </div>
    `;

    // Add styles if not exists
    if (!document.getElementById('notification-styles')) {
        const styles = document.createElement('style');
        styles.id = 'notification-styles';
        styles.textContent = `
            .notification {
                position: fixed;
                top: 90px;
                right: 24px;
                padding: 16px 24px;
                border-radius: 12px;
                background: white;
                box-shadow: 0 10px 40px rgba(0,0,0,0.15);
                z-index: 10000;
                animation: slideIn 0.4s ease;
                max-width: 400px;
            }
            .notification-content {
                display: flex;
                align-items: center;
                gap: 12px;
            }
            .notification-icon {
                font-size: 20px;
            }
            .notification-message {
                font-size: 14px;
                font-weight: 500;
                color: #374151;
            }
            .notification-success { border-left: 4px solid #10B981; }
            .notification-error { border-left: 4px solid #EF4444; }
            .notification-warning { border-left: 4px solid #F59E0B; }
            .notification-info { border-left: 4px solid #6366F1; }
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
            @keyframes slideOut {
                from { transform: translateX(0); opacity: 1; }
                to { transform: translateX(100%); opacity: 0; }
            }
        `;
        document.head.appendChild(styles);
    }

    document.body.appendChild(notification);

    // Auto remove
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.4s ease forwards';
        setTimeout(() => notification.remove(), 400);
    }, 4000);
}

function getNotificationIcon(type) {
    const icons = {
        success: '✓',
        error: '✕',
        warning: '⚠',
        info: 'ℹ'
    };
    return icons[type] || icons.info;
}

// ========================================
// Initialize
// ========================================

document.addEventListener('DOMContentLoaded', function () {
    // Initialize progress steps
    updateStep(1, 1);

    // Add smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Header scroll effect
    let lastScroll = 0;
    window.addEventListener('scroll', () => {
        const header = document.querySelector('.header');
        const currentScroll = window.pageYOffset;

        if (currentScroll > 100) {
            header.style.boxShadow = '0 4px 20px rgba(0,0,0,0.08)';
        } else {
            header.style.boxShadow = 'none';
        }

        lastScroll = currentScroll;
    });

    console.log('CV Generator Pro initialized successfully! 🚀');
});
