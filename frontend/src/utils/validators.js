import {
  STATUSES, JOB_TYPES, INTERVIEW_TYPES, INTERVIEW_RESULTS,
  MAX_RESUME_SIZE, ALLOWED_RESUME_EXTENSIONS, ALLOWED_RESUME_MIME_TYPES,
} from './constants.js';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const isValidEmail = (v) => EMAIL_RE.test((v || '').trim());

export function isValidHttpUrl(value) {
  try {
    const u = new URL(value);
    return u.protocol === 'http:' || u.protocol === 'https:';
  } catch {
    return false;
  }
}

export function validateLogin({ email, password }) {
  const errors = {};
  if (!email?.trim()) errors.email = 'Email is required.';
  else if (!isValidEmail(email)) errors.email = 'Enter a valid email address.';
  if (!password) errors.password = 'Password is required.';
  return errors;
}

export function validateRegister({ full_name, email, password, confirm_password }) {
  const errors = {};
  if (!full_name?.trim()) errors.full_name = 'Full name is required.';
  else if (full_name.trim().length < 2) errors.full_name = 'Full name must be at least 2 characters.';
  if (!email?.trim()) errors.email = 'Email is required.';
  else if (!isValidEmail(email)) errors.email = 'Enter a valid email address.';
  if (!password) errors.password = 'Password is required.';
  else if (password.length < 8) errors.password = 'Password must be at least 8 characters.';
  else if (!/[A-Za-z]/.test(password) || !/\d/.test(password))
    errors.password = 'Password must include at least one letter and one number.';
  if (!confirm_password) errors.confirm_password = 'Confirm your password.';
  else if (password !== confirm_password) errors.confirm_password = 'Passwords do not match.';
  return errors;
}

export function validateApplication(v) {
  const errors = {};
  if (!v.company_name?.trim()) errors.company_name = 'Company name is required.';
  if (!v.job_title?.trim()) errors.job_title = 'Job title is required.';
  if (!v.application_date) errors.application_date = 'Application date is required.';
  if (!STATUSES.includes(v.status)) errors.status = 'Choose a status.';
  if (v.job_type && !JOB_TYPES.includes(v.job_type)) errors.job_type = 'Choose a valid job type.';
  if (v.job_url?.trim() && !isValidHttpUrl(v.job_url.trim()))
    errors.job_url = 'Enter a valid URL starting with http:// or https://.';
  return errors;
}

export function validateInterview(v, { requireApplication = false } = {}) {
  const errors = {};
  if (requireApplication && !v.application_id) errors.application_id = 'Choose an application.';
  if (!v.interview_date) errors.interview_date = 'Interview date is required.';
  if (!INTERVIEW_TYPES.includes(v.interview_type)) errors.interview_type = 'Choose an interview type.';
  if (!INTERVIEW_RESULTS.includes(v.result)) errors.result = 'Choose a result.';
  if (v.meeting_link?.trim() && !isValidHttpUrl(v.meeting_link.trim()))
    errors.meeting_link = 'Enter a valid URL starting with http:// or https://.';
  return errors;
}

// Returns an error string, or '' when the file is acceptable.
export function validateResumeFile(file) {
  if (!file) return 'Choose a file to upload.';
  const ext = file.name.split('.').pop().toLowerCase();
  if (!ALLOWED_RESUME_EXTENSIONS.includes(ext)) return 'Only PDF and DOCX files are allowed.';
  if (file.type && !ALLOWED_RESUME_MIME_TYPES.includes(file.type)) return 'Only PDF and DOCX files are allowed.';
  if (file.size === 0) return 'The file is empty.';
  if (file.size > MAX_RESUME_SIZE) return 'File is too large. Maximum size is 5 MB.';
  return '';
}
