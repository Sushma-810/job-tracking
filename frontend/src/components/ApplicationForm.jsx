import { useState } from 'react';
import FormField from './FormField.jsx';
import { STATUSES, JOB_TYPES } from '../utils/constants.js';
import { label, todayISO } from '../utils/format.js';
import { validateApplication } from '../utils/validators.js';

const EMPTY = {
  company_name: '',
  job_title: '',
  location: '',
  job_type: 'FULL_TIME',
  job_url: '',
  application_date: todayISO(),
  salary_range: '',
  status: 'SAVED',
  notes: '',
};

export default function ApplicationForm({ initial, onSubmit, onCancel, submitting, submitLabel = 'Save application' }) {
  const [values, setValues] = useState({
    ...EMPTY,
    ...(initial
      ? { ...initial, application_date: (initial.application_date || '').slice(0, 10) }
      : {}),
  });
  const [errors, setErrors] = useState({});

  const handleChange = (e) => {
    const { name, value } = e.target;
    setValues((v) => ({ ...v, [name]: value }));
    if (errors[name]) setErrors((er) => ({ ...er, [name]: undefined }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const found = validateApplication(values);
    setErrors(found);
    if (Object.keys(found).length) return;
    onSubmit({
      company_name: values.company_name.trim(),
      job_title: values.job_title.trim(),
      location: values.location?.trim() || null,
      job_type: values.job_type || null,
      job_url: values.job_url?.trim() || null,
      application_date: values.application_date,
      salary_range: values.salary_range?.trim() || null,
      status: values.status,
      notes: values.notes?.trim() || null,
    });
  };

  return (
    <form onSubmit={handleSubmit} noValidate className="card form-grid">
      <FormField label="Company name" name="company_name" value={values.company_name} onChange={handleChange} error={errors.company_name} maxLength={150} />
      <FormField label="Job title" name="job_title" value={values.job_title} onChange={handleChange} error={errors.job_title} maxLength={150} />
      <FormField label="Location" name="location" value={values.location || ''} onChange={handleChange} maxLength={150} />
      <FormField label="Job type" name="job_type" as="select" value={values.job_type || ''} onChange={handleChange} error={errors.job_type}>
        {JOB_TYPES.map((t) => <option key={t} value={t}>{label(t)}</option>)}
      </FormField>
      <FormField label="Job URL" name="job_url" type="url" placeholder="https://" value={values.job_url || ''} onChange={handleChange} error={errors.job_url} />
      <FormField label="Application date" name="application_date" type="date" value={values.application_date} onChange={handleChange} error={errors.application_date} />
      <FormField label="Salary range" name="salary_range" placeholder="e.g. 8–12 LPA" value={values.salary_range || ''} onChange={handleChange} maxLength={80} />
      <FormField label="Status" name="status" as="select" value={values.status} onChange={handleChange} error={errors.status}>
        {STATUSES.map((s) => <option key={s} value={s}>{label(s)}</option>)}
      </FormField>
      <div className="full">
        <FormField label="Notes" name="notes" as="textarea" rows={4} value={values.notes || ''} onChange={handleChange} maxLength={2000} />
      </div>
      <div className="actions full">
        {onCancel && <button type="button" className="btn" onClick={onCancel} disabled={submitting}>Cancel</button>}
        <button type="submit" className="btn btn-primary" disabled={submitting}>
          {submitting ? 'Saving…' : submitLabel}
        </button>
      </div>
    </form>
  );
}
