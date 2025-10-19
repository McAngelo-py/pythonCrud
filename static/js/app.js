// Sample data for dropdowns (must match server-side SAMPLE_DATA)
const SAMPLE_DATA = {
  "Province A": {
    "Municipality X": ["Barangay 1", "Barangay 2"],
    "Municipality Y": ["Barangay 3", "Barangay 4"]
  },
  "Province B": {
    "Municipality Z": ["Barangay 5", "Barangay 6"],
    "Municipality W": ["Barangay 7", "Barangay 8"]
  }
};

function setupPasswordToggle() {
  const pwd = document.querySelector('#password');
  const toggle = document.querySelector('#togglePassword');
  if (pwd && toggle) {
    toggle.addEventListener('change', () => {
      pwd.type = toggle.checked ? 'text' : 'password';
    });
  }
}

function populateSelectOptions(select, options, placeholder = '-- Select --') {
  select.innerHTML = '';
  const ph = document.createElement('option');
  ph.value = '';
  ph.textContent = placeholder;
  ph.disabled = true;
  ph.selected = true;
  select.appendChild(ph);
  (options || []).forEach(opt => {
    const o = document.createElement('option');
    o.value = opt;
    o.textContent = opt;
    select.appendChild(o);
  });
}

function setupDependentSelects() {
  const form = document.querySelector('form[data-validate="user"]');
  if (!form) return;

  const provinceSel = document.getElementById('province');
  const municipalitySel = document.getElementById('municipality');
  const barangaySel = document.getElementById('barangay');
  if (!provinceSel || !municipalitySel || !barangaySel) return;

  const currentProvince = form.dataset.currentProvince || '';
  const currentMunicipality = form.dataset.currentMunicipality || '';
  const currentBarangay = form.dataset.currentBarangay || '';

  // Populate provinces
  populateSelectOptions(provinceSel, Object.keys(SAMPLE_DATA), '-- Province --');
  if (currentProvince) provinceSel.value = currentProvince;

  const updateMunicipalities = () => {
    const prov = provinceSel.value;
    const municipalities = prov && SAMPLE_DATA[prov] ? Object.keys(SAMPLE_DATA[prov]) : [];
    populateSelectOptions(municipalitySel, municipalities, '-- Municipality --');
    populateSelectOptions(barangaySel, [], '-- Barangay --');
  };

  const updateBarangays = () => {
    const prov = provinceSel.value;
    const muni = municipalitySel.value;
    const barangays = (prov && muni && SAMPLE_DATA[prov] && SAMPLE_DATA[prov][muni]) ? SAMPLE_DATA[prov][muni] : [];
    populateSelectOptions(barangaySel, barangays, '-- Barangay --');
  };

  provinceSel.addEventListener('change', () => {
    updateMunicipalities();
    updateBarangays();
  });
  municipalitySel.addEventListener('change', () => {
    updateBarangays();
  });

  // Initial fill
  updateMunicipalities();
  if (currentMunicipality) municipalitySel.value = currentMunicipality;
  updateBarangays();
  if (currentBarangay) barangaySel.value = currentBarangay;
}

function setupUserFormValidation() {
  const form = document.querySelector('form[data-validate="user"]');
  if (!form) return;
  const mode = form.dataset.mode || 'create';
  form.addEventListener('submit', (e) => {
    const errors = [];
    const firstName = form.querySelector('input[name="first_name"]').value.trim();
    const lastName = form.querySelector('input[name="last_name"]').value.trim();
    const province = form.querySelector('select[name="province"]').value;
    const municipality = form.querySelector('select[name="municipality"]').value;
    const barangay = form.querySelector('select[name="barangay"]').value;
    const username = form.querySelector('input[name="username"]').value.trim();
    const password = form.querySelector('input[name="password"]').value;

    // Required checks (only in create mode)
    if (mode === 'create') {
      if (!firstName) errors.push('First name is required.');
      if (!lastName) errors.push('Last name is required.');
      if (!province) errors.push('Province is required.');
      if (!municipality) errors.push('Municipality is required.');
      if (!barangay) errors.push('Barangay is required.');
      if (!username) errors.push('Username is required.');
      if (!password) errors.push('Password is required.');
    }

    // Optional role check (admin-only forms render a role select)
    const roleSel = form.querySelector('select[name="role"]');
    if (roleSel) {
      const roleVal = roleSel.value;
      if (mode === 'create' && !roleVal) errors.push('Role is required.');
      if (roleVal && !['admin','user'].includes(roleVal)) errors.push('Role must be admin or user.');
    }

    // Lengths (validate only non-empty fields in edit mode)
    if (firstName && firstName.length > 30) errors.push('First name must be at most 30 characters.');
    if (lastName && lastName.length > 30) errors.push('Last name must be at most 30 characters.');
    if (username && username.length > 20) errors.push('Username must be at most 20 characters.');
    if (password && password.length > 15) errors.push('Password must be at most 15 characters.');

    // Capital letter checks (only if provided)
    const startsCapital = s => s && s[0] === s[0].toUpperCase() && /[A-Z]/.test(s[0]);
    if (firstName && !startsCapital(firstName)) errors.push('First name must start with a capital letter.');
    if (lastName && !startsCapital(lastName)) errors.push('Last name must start with a capital letter.');

    if (errors.length) {
      e.preventDefault();
      alert(errors.join('\n'));
    }
  });
}

function setupDeleteConfirm() {
  document.querySelectorAll('form.delete-form').forEach(form => {
    form.addEventListener('submit', (e) => {
      if (!confirm('Delete this user?')) {
        e.preventDefault();
      }
    });
  });
}

document.addEventListener('DOMContentLoaded', () => {
  setupPasswordToggle();
  setupDependentSelects();
  setupUserFormValidation();
  setupDeleteConfirm();
});