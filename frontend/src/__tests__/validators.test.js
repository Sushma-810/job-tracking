import { describe, it, expect } from 'vitest';
import { validateLogin, validateRegister, validateResumeFile, validateApplication } from '../utils/validators.js';

const file = (name, size = 1000, type = '') => ({ name, size, type });

describe('validateLogin', () => {
  it('requires email and password', () => {
    expect(validateLogin({ email: '', password: '' })).toEqual({
      email: 'Email is required.',
      password: 'Password is required.',
    });
  });
  it('rejects a malformed email', () => {
    expect(validateLogin({ email: 'nope', password: 'x' }).email).toMatch(/valid email/);
  });
  it('accepts valid input', () => {
    expect(validateLogin({ email: 'a@b.com', password: 'x' })).toEqual({});
  });
});

describe('validateRegister', () => {
  const good = { full_name: 'Asha Rao', email: 'asha@example.com', password: 'abcdef12', confirm_password: 'abcdef12' };
  it('accepts valid input', () => expect(validateRegister(good)).toEqual({}));
  it('rejects mismatched passwords', () => {
    expect(validateRegister({ ...good, confirm_password: 'other123' }).confirm_password).toBe('Passwords do not match.');
  });
  it('rejects short and weak passwords', () => {
    expect(validateRegister({ ...good, password: 'a1', confirm_password: 'a1' }).password).toMatch(/at least 8/);
    expect(validateRegister({ ...good, password: 'abcdefgh', confirm_password: 'abcdefgh' }).password).toMatch(/letter and one number/);
  });
});

describe('validateApplication', () => {
  const good = { company_name: 'Acme', job_title: 'Dev', application_date: '2026-01-01', status: 'APPLIED', job_type: 'FULL_TIME' };
  it('accepts valid input', () => expect(validateApplication(good)).toEqual({}));
  it('requires company, title and date', () => {
    const e = validateApplication({ ...good, company_name: ' ', job_title: '', application_date: '' });
    expect(Object.keys(e)).toEqual(['company_name', 'job_title', 'application_date']);
  });
  it('rejects non-http job URLs', () => {
    expect(validateApplication({ ...good, job_url: 'javascript:alert(1)' }).job_url).toBeTruthy();
  });
});

describe('validateResumeFile', () => {
  it('accepts PDF and DOCX', () => {
    expect(validateResumeFile(file('cv.pdf', 1000, 'application/pdf'))).toBe('');
    expect(validateResumeFile(file('cv.DOCX', 1000))).toBe('');
  });
  it('rejects other types', () => {
    expect(validateResumeFile(file('cv.exe'))).toMatch(/PDF and DOCX/);
    expect(validateResumeFile(file('cv.pdf', 10, 'text/html'))).toMatch(/PDF and DOCX/);
  });
  it('rejects empty and oversized files', () => {
    expect(validateResumeFile(file('cv.pdf', 0))).toMatch(/empty/);
    expect(validateResumeFile(file('cv.pdf', 6 * 1024 * 1024))).toMatch(/too large/);
  });
  it('requires a file', () => expect(validateResumeFile(null)).toBeTruthy());
});
