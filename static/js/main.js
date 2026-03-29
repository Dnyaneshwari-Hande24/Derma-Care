const translations = {
  en: {
    upload_image_title: 'Upload your skin image',
    analyze: 'Analyze',
    prediction_result: 'Prediction Result',
    risk_level: 'Risk level',
    suggestions: 'Smart Recommendation',
    find_doctor: 'Find Nearby Dermatologist',
    home: 'Home',
    features: 'Features',
    history: 'History',
    about: 'About'
  },
  hi: {
    upload_image_title: 'अपना त्वचा चित्र अपलोड करें',
    analyze: 'विश्लेषण करें',
    prediction_result: 'पूर्वानुमान परिणाम',
    risk_level: 'जोखिम स्तर',
    suggestions: 'सुझाव',
    find_doctor: 'निकटतम त्वचा विशेषज्ञ खोजें',
    home: 'होम',
    features: 'विशेषताएँ',
    history: 'इतिहास',
    about: 'के बारे में'
  },
  mr: {
    upload_image_title: 'आपल्या त्वचेचे चित्र अपलोड करा',
    analyze: 'विश्लेषण करा',
    prediction_result: 'भाकीत निकाल',
    risk_level: 'जोखिम पातळी',
    suggestions: 'सूचना',
    find_doctor: 'जवळचे त्वचारोग तज्ञ शोधा',
    home: 'मुख्यपृष्ठ',
    features: 'वैशिष्ट्ये',
    history: 'इतिहास',
    about: 'बद्दल'
  }
};

const diseaseMapping = {
  'Actinic keratosis': {
    risk: 'High', color: 'red',
    suggestion: 'Consult a dermatologist for early treatment and follow sun protection routines.',
    diet: 'Include antioxidant-rich fruits and omega-3 foods.',
    lifestyle: 'Avoid prolonged sun exposure and use SPF daily.',
    precaution: 'Wear protective clothing and avoid tanning beds.',
    routine: 'Keep skin nourished with gentle cleansing and hydration.'
  },
  'Actinic_Keratosis': { risk: 'High', color: 'red', suggestion: 'High risk of progression. Seek professional evaluation immediately.', diet: 'Antioxidant-rich foods.', lifestyle: 'Strict UV protection.', precaution: 'SPF 50+ daily.', routine: 'Gentle hydration.' },
  'Atopic Dermatitis': {
    risk: 'Low', color: 'green',
    suggestion: 'Use calming skincare and schedule follow-up care.',
    diet: 'Eat anti-inflammatory foods and hydrate well.',
    lifestyle: 'Avoid irritants, stress, and harsh soaps.',
    precaution: 'Choose fragrance-free skincare and moisturize often.',
    routine: 'Use mild cleanser and rich barrier cream daily.'
  },
  'Benign keratosis': {
    risk: 'Low', color: 'green',
    suggestion: 'Monitor the area and seek evaluation if changes appear.',
    diet: 'Balance your meals with vegetables and lean proteins.',
    lifestyle: 'Protect the skin from excessive sun exposure.',
    precaution: 'Use SPF and avoid scratching or picking lesions.',
    routine: 'Maintain gentle skin care with barrier support.'
  },
  'Benign_tumors': { risk: 'Low', color: 'green', suggestion: 'Usually harmless, but monitor for growth.', diet: 'Healthy balanced diet.', lifestyle: 'Monitor skin regularly.', precaution: 'Avoid irritation.', routine: 'Normal skincare.' },
  'Bullous': { risk: 'High', color: 'red', suggestion: 'Seek medical advice for blistering conditions.', diet: 'Hydrating fluids.', lifestyle: 'Prevent infection.', precaution: 'Do not pop blisters.', routine: 'Sterile dressing.' },
  'Candidiasis': { risk: 'Medium', color: 'yellow', suggestion: 'Keep the area dry and use antifungal care.', diet: 'Low sugar diet.', lifestyle: 'Wear breathable clothing.', precaution: 'Avoid moisture trap.', routine: 'Keep area ventialted.' },
  'Dermatofibroma': {
    risk: 'Low', color: 'green',
    suggestion: 'Most cases are benign, but check with a doctor if needed.',
    diet: 'Stay hydrated and include vitamin C rich produce.',
    lifestyle: 'Avoid trauma to the affected skin area.',
    precaution: 'Wear loose clothing to prevent friction.',
    routine: 'Keep the region clean and moisturized with gentle products.'
  },
  'DrugEruption': { risk: 'High', color: 'red', suggestion: 'Stop suspect medication and see a doctor.', diet: 'Stay hydrated.', lifestyle: 'Identify the trigger.', precaution: 'Note new medications.', routine: 'Minimal products.' },
  'Eczema': { risk: 'Medium', color: 'yellow', suggestion: 'Use moisturizers and avoid triggers.', diet: 'Omega-3 rich foods.', lifestyle: 'Avoid allergens.', precaution: 'Moisturize often.', routine: 'Fragrance-free routine.' },
  'Infestations_Bites': { risk: 'Medium', color: 'yellow', suggestion: 'Apply soothing lotions and avoid scratching.', diet: 'Antioxidant support.', lifestyle: 'Hygiene is key.', precaution: 'Check environment.', routine: 'Antiseptic cleansing.' },
  'Lichen': { risk: 'Medium', color: 'yellow', suggestion: 'Consult a specialist for chronic care.', diet: 'Balanced nutrition.', lifestyle: 'Stress management.', precaution: 'Avoid scratching.', routine: 'Soothing balms.' },
  'Lupus': { risk: 'High', color: 'red', suggestion: 'Seek rheumatological/dermatological consult.', diet: 'Anti-inflammatory diet.', lifestyle: 'Strict sun avoidance.', precaution: 'Monitor systemic health.', routine: 'SPF 100 or zinc oxide.' },
  'Melanocytic nevus': {
    risk: 'Medium', color: 'yellow',
    suggestion: 'Track any changes and consult your dermatologist regularly.',
    diet: 'Focus on skin-protective foods and hydration.',
    lifestyle: 'Practice sun safety and avoid tanning beds.',
    precaution: 'Monitor the spot and report any growth or color shifts.',
    routine: 'Use sunscreen and avoid aggressive treatments.'
  },
  'Melanoma': {
    risk: 'High', color: 'red',
    suggestion: 'Seek medical help immediately for confirmatory diagnosis.',
    diet: 'Eat antioxidant-rich foods and lean proteins.',
    lifestyle: 'Avoid direct sunlight and monitor skin changes closely.',
    precaution: 'Schedule a dermatologist visit as soon as possible.',
    routine: 'Use gentle skincare and minimize sun exposure.'
  },
  'Moles': { risk: 'Low', color: 'green', suggestion: 'Monitor for the ABCDE changes.', diet: 'Healthy hydration.', lifestyle: 'Annual skin checks.', precaution: 'Sun protection.', routine: 'Daily sunscreen.' },
  'Non-skin disease': { 
    risk: 'Inconclusive', color: 'blue', 
    suggestion: 'The AI could not identify a specific skin condition in this image.', 
    diet: 'Maintain a healthy, balanced diet.', 
    lifestyle: 'Ensure photos are taken in good lighting.', 
    precaution: 'Try uploading a high-resolution, focused image.', 
    routine: 'Standard hygiene practices.' 
  },
  'Uncertain': { 
    risk: 'Low Certainty', color: 'yellow', 
    suggestion: 'The AI is struggling to identify this condition. Results may be inaccurate.', 
    diet: 'Consult a professional for dietary guidance.', 
    lifestyle: 'Retake photo in natural daylight without flash.', 
    precaution: 'Do not rely solely on this result; consult a doctor.', 
    routine: 'Avoid harsh products until diagnosis is clear.' 
  },
  'Psoriasis': { risk: 'Medium', color: 'yellow', suggestion: 'Manage with specialized topicals/therapy.', diet: 'Anti-inflammatory foods.', lifestyle: 'Manage stress.', precaution: 'Moisturize heavily.', routine: 'Keratolytic agents if prescribed.' },
  'Rosacea': { risk: 'Medium', color: 'yellow', suggestion: 'Avoid triggers like spicy food/alcohol.', diet: 'Cooling foods.', lifestyle: 'Avoid extreme heat.', precaution: 'Very gentle products.', routine: 'Soothing daily care.' },
  'Seborrh_Keratoses': { risk: 'Low', color: 'green', suggestion: 'Benign lesions, monitor for irritation.', diet: 'Balanced nutrition.', lifestyle: 'Normal activity.', precaution: 'Avoid picking.', routine: 'Standard care.' },
  'SkinCancer': { risk: 'High', color: 'red', suggestion: 'Urgent medical consultation required.', diet: 'Recovery support diet.', lifestyle: 'Complete UV protection.', precaution: 'Do not delay diagnosis.', routine: 'Gentle cleansing only.' },
  'Squamous cell carcinoma': {
    risk: 'High', color: 'red',
    suggestion: 'Contact a healthcare professional promptly.',
    diet: 'Support recovery with vitamin-rich meals.',
    lifestyle: 'Avoid UV exposure and maintain healthy skin hygiene.',
    precaution: 'Protect your skin and avoid irritating products.',
    routine: 'Use mild barrier creams and avoid harsh exfoliants.'
  },
  'Sun_Sunlight_Damage': { risk: 'Medium', color: 'yellow', suggestion: 'Restore skin with antioxidants and SPF.', diet: 'Vitamin C & E.', lifestyle: 'Strict shade usage.', precaution: 'Apply SPF every 2 hours.', routine: 'Repairing serums.' },
  'Tinea': { risk: 'Medium', color: 'yellow', suggestion: 'Use antifungal creams and keep dry.', diet: 'Probiotic support.', lifestyle: 'Hygiene is critical.', precaution: 'Don\'t share towels.', routine: 'Keep area airy.' },
  'Tinea Ringworm Candidiasis': {
    risk: 'Medium', color: 'yellow',
    suggestion: 'Treat with antifungal care and keep the area dry.',
    diet: 'Reduce sugar and eat probiotic-rich foods.',
    lifestyle: 'Keep skin clean and change damp clothing often.',
    precaution: 'Avoid sharing towels and stay dry in humid areas.',
    routine: 'Use medicated cleansers and gentle moisturizers.'
  },
  'Unknown_Normal': { 
    risk: 'Normal', color: 'green', 
    suggestion: 'Normal skin detected or no disease found.', 
    diet: 'Stay hydrated.', 
    lifestyle: 'Continue sun safety.', 
    precaution: 'Re-scan if changes occur.', 
    routine: 'Gentle preventive care.' 
  },
  'Vascular lesion': {
    risk: 'Low', color: 'green',
    suggestion: 'Monitor the lesion and seek guidance if it changes.',
    diet: 'Stay hydrated and include vitamin K foods.',
    lifestyle: 'Avoid pressure on the affected area.',
    precaution: 'Protect fragile skin from injury.',
    routine: 'Use gentle cleansing and avoid hot water exposure.'
  },
  'Vascular_Tumors': { risk: 'Medium', color: 'yellow', suggestion: 'Consult for professional diagnosis.', diet: 'Hydrating diet.', lifestyle: 'Avoid trauma.', precaution: 'Monitor growth.', routine: 'Gentle handling.' },
  'Vasculitis': { risk: 'High', color: 'red', suggestion: 'Seek medical attention for systemic signs.', diet: 'Low sodium if advised.', lifestyle: 'Rest and elevation.', precaution: 'Monitor circulation.', routine: 'Minimal trauma.' },
  'Vitiligo': { risk: 'Low', color: 'green', suggestion: 'Protect depigmented areas from sun.', diet: 'Vitamin-rich foods.', lifestyle: 'Use sunscreen on white patches.', precaution: 'Sun avoidance at peak.', routine: 'Camouflage if desired.' },
  'Warts': { risk: 'Low', color: 'green', suggestion: 'Treat with salicylic acid or cryotherapy.', diet: 'Immune boosting foods.', lifestyle: 'Prevent spreading.', precaution: 'Don\'t pick warts.', routine: 'Keep hands clean.' },
  'acne': { risk: 'Low', color: 'green', suggestion: 'Use non-comedogenic cleansers.', diet: 'Reduce high-glycemic foods.', lifestyle: 'Don\'t pop pimples.', precaution: 'Clean pillowcases.', routine: 'Salicylic/Benzoyl peroxide.' },
  'bags': { risk: 'Low', color: 'green', suggestion: 'Cold compress and better sleep.', diet: 'Reduce salt intake.', lifestyle: 'Elevate head while sleeping.', precaution: 'Check for allergies.', routine: 'Eye creams with caffeine.' },
  'redness': { risk: 'Low', color: 'green', suggestion: 'Identify sensitive triggers.', diet: 'Calming antioxidants.', lifestyle: 'Avoid harsh scrubs.', precaution: 'Patch test products.', routine: 'Niacinamide/Aloe vera.' }
};

function getCurrentTheme() {
  return localStorage.getItem('dermacareTheme') || 'dark';
}

function applyTheme(theme) {
  const body = document.body;
  if (theme === 'light') {
    body.classList.add('light-mode');
  } else {
    body.classList.remove('light-mode');
  }
  localStorage.setItem('dermacareTheme', theme);
  const icon = document.querySelectorAll('.theme-toggle i');
  icon.forEach((el) => {
    el.className = theme === 'light' ? 'fas fa-sun' : 'fas fa-moon';
  });
}

function populateTranslations(lang) {
  const nodes = document.querySelectorAll('[data-i18n-key]');
  nodes.forEach((node) => {
    const key = node.dataset.i18nKey;
    if (translations[lang] && translations[lang][key]) {
      node.textContent = translations[lang][key];
    }
  });
  const navText = document.querySelectorAll('[data-i18n-nav]');
  navText.forEach((node) => {
    const key = node.dataset.i18nNav;
    if (translations[lang] && translations[lang][key]) {
      node.textContent = translations[lang][key];
    }
  });
}

function loadLanguage() {
  const stored = localStorage.getItem('dermacareLang') || 'en';
  const selector = document.getElementById('languageSelector');
  if (selector) {
    selector.value = stored;
  }
  populateTranslations(stored);
}

function setLanguage(event) {
  const lang = event.target.value;
  localStorage.setItem('dermacareLang', lang);
  populateTranslations(lang);
}

function showToast(message, type = 'danger') {
  const errorMessage = document.getElementById('errorMessage');
  if (!errorMessage) return;
  errorMessage.classList.remove('d-none', 'alert-success', 'alert-danger', 'alert-warning');
  errorMessage.classList.add(`alert-${type}`);
  errorMessage.textContent = message;
}

function hideToast() {
  const errorMessage = document.getElementById('errorMessage');
  if (errorMessage) {
    errorMessage.classList.add('d-none');
  }
}

function showQualityWarning(message) {
  const warning = document.getElementById('qualityWarning');
  const qualityText = document.getElementById('qualityText');
  if (!warning || !qualityText) return;
  qualityText.textContent = message;
  warning.classList.remove('d-none');
}

function hideQualityWarning() {
  const warning = document.getElementById('qualityWarning');
  if (warning) warning.classList.add('d-none');
}

function isValidImage(file) {
  const allowed = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
  if (!allowed.includes(file.type)) {
    return { valid: false, message: 'Supported formats: JPG, JPEG, PNG, WEBP only.' };
  }
  if (file.size > 5 * 1024 * 1024) {
    return { valid: false, message: 'File is too large. Please upload under 5MB.' };
  }
  return { valid: true };
}

function checkImageQuality(file, callback) {
  const reader = new FileReader();
  reader.onload = () => {
    const img = new Image();
    img.onload = () => {
      const warnings = [];
      if (img.width < 300 || img.height < 300) {
        warnings.push('Low Resolution');
      }
      callback(warnings);
    };
    img.src = reader.result;
  };
  reader.readAsDataURL(file);
}

function handleFile(file) {
  const validation = isValidImage(file);
  if (!validation.valid) {
    showToast(validation.message);
    return;
  }
  hideToast();
  const previewPanel = document.getElementById('previewPanel');
  const previewImage = document.getElementById('previewImage');
  const previewName = document.getElementById('previewName');
  const dropMessage = document.getElementById('dropMessage');
  const input = document.getElementById('skinInput');
  
  // Create FileList
  const dataTransfer = new DataTransfer();
  dataTransfer.items.add(file);
  input.files = dataTransfer.files;

  const reader = new FileReader();
  reader.onload = () => {
    previewImage.src = reader.result;
    previewName.textContent = file.name;
    dropMessage.textContent = 'Ready to analyze';
    previewPanel.classList.remove('d-none');
  };
  reader.readAsDataURL(file);
  
  checkImageQuality(file, (warnings) => {
    if (warnings.length) {
      showQualityWarning(`Quality Warning: ${warnings.join(', ')}. Results may be less accurate.`);
    } else {
      hideQualityWarning();
    }
  });
}

function initUploadInteraction() {
  const dropArea = document.getElementById('dropArea');
  const fileInput = document.getElementById('skinInput');
  const removeButton = document.getElementById('removeImage');
  const analyzeButton = document.getElementById('analyzeButton');
  const analyzeForm = document.getElementById('analyzeForm');

  if (!dropArea || !fileInput) return;

  ['dragenter', 'dragover'].forEach((eventName) => {
    dropArea.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropArea.classList.add('active');
    });
  });

  ['dragleave', 'drop'].forEach((eventName) => {
    dropArea.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropArea.classList.remove('active');
    });
  });

  dropArea.addEventListener('drop', (event) => {
    const file = event.dataTransfer.files[0];
    if (file) handleFile(file);
  });

  dropArea.addEventListener('click', () => fileInput.click());

  fileInput.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) handleFile(file);
  });

  if (removeButton) {
    removeButton.addEventListener('click', () => {
      const previewPanel = document.getElementById('previewPanel');
      fileInput.value = '';
      previewPanel.classList.add('d-none');
      hideQualityWarning();
      hideToast();
      document.getElementById('dropMessage').textContent = 'Drag & drop your image here or click to browse';
    });
  }

  if (analyzeForm) {
    analyzeForm.addEventListener('submit', (event) => {
      if (!fileInput.files[0]) {
        event.preventDefault();
        showToast('Please upload an image first.');
        return;
      }
      analyzeButton.disabled = true;
      analyzeButton.querySelector('.button-text').textContent = 'Analyzing...';
      analyzeButton.querySelector('.spinner-border').classList.remove('d-none');
    });
  }
}

function animateCounters() {
  const counters = document.querySelectorAll('.counter');
  counters.forEach((counter) => {
    const target = counter.textContent.replace(/[^0-9.]/g, '');
    const isFloat = target.includes('.');
    const isPercent = counter.textContent.includes('%');
    const isK = counter.textContent.includes('K');
    
    let current = 0;
    const final = parseFloat(target);
    const step = final / 20;
    
    const interval = setInterval(() => {
      current += step;
      if (current >= final) {
        counter.textContent = counter.textContent; // reset to original with symbols
        clearInterval(interval);
      } else {
        counter.textContent = (isFloat ? current.toFixed(1) : Math.floor(current)) + (isPercent ? '%' : '') + (isK ? 'K' : '');
      }
    }, 50);
  });
}

function setResultPage() {
  if (typeof pageData === 'undefined' || !pageData.disease) return;
  const title = document.getElementById('predictionTitle');
  const riskBadge = document.getElementById('riskBadge');
  const suggestionText = document.getElementById('suggestionText');
  const precautionText = document.getElementById('precautionText');
  const routineText = document.getElementById('routineText');
  const dietText = document.getElementById('dietText');
  const lifestyleText = document.getElementById('lifestyleText');
  const confidenceValue = document.getElementById('confidenceValue');
  const meterArc = document.getElementById('meterArc');
  const uncertainBadge = document.getElementById('uncertainBadge');

  if (pageData.isRejected) return; // UI already handled by Jinja2 template for rejections

  const diseaseName = pageData.disease;
  const confidence = parseFloat(pageData.confidence);
  
  // UI Display Overrides
  if (pageData.isUncertain) {
    if (title) title.textContent = diseaseName;
    if (uncertainBadge) uncertainBadge.classList.remove('d-none');
  } else {
    if (title) title.textContent = diseaseName;
    if (uncertainBadge) uncertainBadge.classList.add('d-none');
  }

  if (confidenceValue) confidenceValue.textContent = `${confidence.toFixed(1)}%`;


  const mapping = diseaseMapping[diseaseName] || diseaseMapping['Unknown_Normal'];

  riskBadge.textContent = `${mapping.risk} Risk`;
  riskBadge.style.background = mapping.color === 'red' ? 'rgba(239, 68, 68, 0.16)' : mapping.color === 'yellow' ? 'rgba(234, 179, 8, 0.16)' : mapping.color === 'blue' ? 'rgba(59, 130, 246, 0.16)' : 'rgba(34, 197, 94, 0.16)';
  riskBadge.style.color = mapping.color === 'red' ? '#ef4444' : mapping.color === 'yellow' ? '#f59e0b' : mapping.color === 'blue' ? '#3b82f6' : '#22c55e';

  suggestionText.textContent = mapping.suggestion;
  precautionText.textContent = mapping.precaution;
  routineText.textContent = mapping.routine;
  dietText.textContent = mapping.diet;
  lifestyleText.textContent = mapping.lifestyle;

  const circumference = 566;
  const offset = circumference - (confidence / 100) * circumference;
  if (meterArc) {
    setTimeout(() => {
      meterArc.style.strokeDashoffset = offset;
    }, 500);
  }

  // Render Top-3 Candidates if available
  if (pageData.top3 && pageData.top3.length > 1 && !pageData.isRejected) {
    const listContainer = document.querySelector('.result-panel');
    let candidatesHtml = `
      <div class="top-candidates mt-5">
        <h6 class="text-uppercase fw-bold small text-muted mb-3"><i class="fas fa-list-ol me-2"></i>Top 3 Candidates</h6>
        <div class="candidates-list d-flex flex-column gap-2">
    `;
    
    pageData.top3.forEach((item, index) => {
      const conf = (item.confidence * 100).toFixed(1);
      candidatesHtml += `
        <div class="candidate-row d-flex align-items-center justify-content-between p-2 rounded" style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05);">
          <div class="d-flex align-items-center gap-3">
             <span class="badge bg-secondary" style="width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; border-radius: 50%; font-size: 10px;">${index + 1}</span>
             <span class="fw-medium">${item.class}</span>
          </div>
          <span class="small fw-bold ${index === 0 ? 'text-primary' : 'text-muted'}">${conf}%</span>
        </div>
      `;
    });
    
    candidatesHtml += `</div></div>`;
    const actions = document.querySelector('.result-actions');
    if (actions) {
       actions.insertAdjacentHTML('beforebegin', candidatesHtml);
    }
  }
}


function buildHistoryFilters() {
  const searchInput = document.getElementById('historySearch');
  const diseaseSelect = document.getElementById('filterDisease');
  const riskSelect = document.getElementById('filterRisk');
  const sortSelect = document.getElementById('sortHistory');
  const tbody = document.getElementById('historyTableBody');
  if (!tbody) return;
  const rows = Array.from(tbody.querySelectorAll('tr'));

  function filterRows() {
    const search = searchInput.value.toLowerCase();
    const disease = diseaseSelect.value;
    const risk = riskSelect.value;
    const sort = sortSelect.value;

    const filtered = rows.filter(row => {
      const d = row.dataset.disease || '';
      const r = row.dataset.risk || '';
      const matchesSearch = row.innerText.toLowerCase().includes(search);
      const matchesDisease = disease === 'all' || d === disease;
      const matchesRisk = risk === 'all' || r === risk;
      return matchesSearch && matchesDisease && matchesRisk;
    });

    rows.forEach(r => r.style.display = 'none');
    filtered.forEach(r => r.style.display = '');

    // Sort
    const sorted = [...filtered].sort((a, b) => {
      if (sort === 'confidence-desc') return parseFloat(b.dataset.confidence) - parseFloat(a.dataset.confidence);
      if (sort === 'confidence-asc') return parseFloat(a.dataset.confidence) - parseFloat(b.dataset.confidence);
      // Date sort would need a proper date obj parsed from string
      return 0;
    });

    sorted.forEach(r => tbody.appendChild(r));
  }

  [searchInput, diseaseSelect, riskSelect, sortSelect].forEach(el => {
    if (el) el.addEventListener('change', filterRows);
    if (el) el.addEventListener('input', filterRows);
  });
}

window.addEventListener('DOMContentLoaded', () => {
  // 1. Initialize Animations Immediately
  if (typeof AOS !== 'undefined') {
    AOS.init({ once: true, duration: 800 });
  }
  
  applyTheme(getCurrentTheme());
  loadLanguage();
  
  // 2. Safe Result Page Sync
  try {
     setResultPage();
  } catch (err) {
     console.warn("UI synchronization delayed/partial:", err);
  }

  // 3. Interactions
  initUploadInteraction();
  animateCounters();
  buildHistoryFilters();
  
  document.querySelectorAll('#themeToggle').forEach(btn => {
    btn.addEventListener('click', () => applyTheme(getCurrentTheme() === 'dark' ? 'light' : 'dark'));
  });
  
  document.querySelectorAll('#languageSelector').forEach(sel => {
    sel.addEventListener('change', setLanguage);
  });
});


window.addEventListener('load', () => {
  const loader = document.getElementById('pageLoader');
  if (loader) {
    loader.style.opacity = '0';
    setTimeout(() => loader.style.display = 'none', 500);
  }
});